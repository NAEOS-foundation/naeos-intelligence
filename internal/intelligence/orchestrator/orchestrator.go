package orchestrator

import (
	"context"
	"errors"
	"fmt"
	"strings"
	"time"

	"github.com/NAEOS-foundation/naeos-intelligence/internal/evidence"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/governance"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/intelligence/classifier"
	intctx "github.com/NAEOS-foundation/naeos-intelligence/internal/intelligence/context"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/intelligence/planner"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/model"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/policy"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/runtime"
	"github.com/NAEOS-foundation/naeos-intelligence/internal/verification"
)

// PipelineResult is the full orchestration output for a read-only intelligence request.
type PipelineResult struct {
	RequestID      string            `json:"request_id"`
	Intent         classifier.Intent `json:"intent"`
	Plan           planner.Plan      `json:"plan"`
	RuntimeResult  runtime.Result    `json:"runtime_result"`
	PolicyDecision policy.Decision   `json:"policy_decision"`
	Provenance     string            `json:"provenance"`
	CreatedAt      time.Time         `json:"created_at"`
}

// EvidenceRecorder is the durable evidence boundary required by the orchestrator.
type EvidenceRecorder interface {
	RecordEvents(ctx context.Context, clientID, requestID string, events []evidence.Event) error
}

// Orchestrator coordinates classifier, context builder, planner, and runtime.
type Orchestrator struct {
	Classifier         classifier.Classifier
	Context            intctx.Builder
	Planner            planner.Planner
	Processor          *runtime.Processor
	Approval           *governance.ApprovalWorkflow
	Audit              *governance.AuditLogger
	EvidenceStore      EvidenceRecorder
	VerificationEngine *verification.Engine
}

// NewOrchestrator creates an orchestrator wiring intelligence components together.
func NewOrchestrator(cl classifier.Classifier, cb intctx.Builder, pl planner.Planner, rp *runtime.Processor) *Orchestrator {
	return &Orchestrator{
		Classifier: cl,
		Context:    cb,
		Planner:    pl,
		Processor:  rp,
	}
}

// NewOrchestratorWithEvidence creates an orchestrator with evidence and verification wired in.
func NewOrchestratorWithEvidence(cl classifier.Classifier, cb intctx.Builder, pl planner.Planner, rp *runtime.Processor, es EvidenceRecorder, ve *verification.Engine) *Orchestrator {
	return &Orchestrator{
		Classifier:         cl,
		Context:            cb,
		Planner:            pl,
		Processor:          rp,
		EvidenceStore:      es,
		VerificationEngine: ve,
	}
}

// Run executes the read-only intelligence pipeline: classify → context → plan → runtime gate.
func (o *Orchestrator) Run(ctx context.Context, clientID, requestID, purpose, executionMode string, inputs []intctx.SourceInput, desiredOutputs []string, req model.Request, requiredCapabilities []string) (PipelineResult, error) {
	if err := ctx.Err(); err != nil {
		return PipelineResult{}, err
	}
	if strings.TrimSpace(clientID) == "" {
		return PipelineResult{}, errors.New("client ID is required")
	}
	if strings.TrimSpace(requestID) == "" {
		return PipelineResult{}, errors.New("request_id is required")
	}
	if strings.TrimSpace(purpose) == "" {
		return PipelineResult{}, errors.New("purpose is required")
	}
	if o.Classifier == nil {
		return PipelineResult{}, errors.New("classifier is required")
	}
	if o.Context == nil {
		return PipelineResult{}, errors.New("context builder is required")
	}
	if o.Planner == nil {
		return PipelineResult{}, errors.New("planner is required")
	}

	now := time.Now().UTC()

	// 1. Classify intent
	classSources := make([]classifier.ContextSource, 0, len(inputs))
	for _, in := range inputs {
		classSources = append(classSources, classifier.ContextSource{Type: in.Type, Reference: in.Reference})
	}
	classResult, err := o.Classifier.Classify(ctx, purpose, classSources)
	if err != nil {
		return PipelineResult{}, fmt.Errorf("classify: %w", err)
	}

	// 2. Build context
	builtCtx, err := o.Context.Build(ctx, requestID, inputs)
	if err != nil {
		return PipelineResult{}, fmt.Errorf("build context: %w", err)
	}

	// 3. Plan
	plan, err := o.Planner.Plan(ctx, requestID, classResult.Intent, &builtCtx, desiredOutputs)
	if err != nil {
		return PipelineResult{}, fmt.Errorf("plan: %w", err)
	}

	// 4. Runtime gate (read-only policy + provider selection)
	var rtResult runtime.Result
	if o.Processor != nil {
		rtResult, err = o.Processor.Process(requestID, purpose, executionMode, requiredCapabilities)
		if err != nil {
			rtResult = runtime.Result{RequestID: requestID, Allowed: false, Reason: err.Error()}
		}
	} else {
		decision, polErr := policy.EvaluateRequest(policy.RequestInput{Purpose: purpose, ExecutionMode: executionMode})
		rtResult = runtime.Result{RequestID: requestID, Allowed: decision.Allowed, ApprovalRequired: decision.ApprovalRequired, Reason: decision.Reason}
		if polErr != nil {
			return PipelineResult{}, fmt.Errorf("policy: %w", polErr)
		}
	}

	// 5. Durable evidence is a required completion boundary. Never return a
	// successful result when the recorder is missing or misconfigured.
	if o.EvidenceStore == nil {
		return PipelineResult{}, errors.New("durable evidence recorder is required")
	}

	// Build the complete evidence batch. The store commits all events
	// atomically so a failed write cannot leave a partial batch to duplicate
	// on a later retry.
	{
		events := []evidence.Event{
			{
				EventType: "orchestration.classified",
				ActorType: "system",
				ActorID:   "orchestrator",
				Message:   fmt.Sprintf("intent=%s", classResult.Intent),
			},
			{
				EventType: "orchestration.planned",
				ActorType: "system",
				ActorID:   "orchestrator",
				Message:   fmt.Sprintf("tasks=%d", len(plan.Tasks)),
			},
		}

		var verificationErr error
		if o.VerificationEngine != nil {
			comparison, compareErr := o.VerificationEngine.Compare(ctx, requestID, string(classResult.Intent), string(plan.Intent))
			if compareErr != nil {
				verificationErr = fmt.Errorf("compare orchestration intent consistency: %w", compareErr)
				events = append(events, evidence.Event{
					EventType: "orchestration.intent_consistency_check_error",
					ActorType: "system",
					ActorID:   "verification",
					Message:   fmt.Sprintf("error=%s", compareErr),
				})
			} else {
				events = append(events, evidence.Event{
					EventType:     "orchestration.intent_consistency_checked",
					ActorType:     "system",
					ActorID:       "verification",
					Message:       fmt.Sprintf("scope=intent_consistency consistency=%s expected=%s observed=%s execution_verified=false", comparison.Consistency, comparison.ExpectedOutcome, comparison.ObservedOutcome),
					CorrelationID: comparison.ComparisonID,
				})
				if comparison.Consistency != verification.ConsistencyMatched {
					verificationErr = fmt.Errorf("intent consistency %s: expected %q, observed %q", comparison.Consistency, comparison.ExpectedOutcome, comparison.ObservedOutcome)
				}
			}
		}

		// A failed or inconclusive intent-consistency check is durably recorded, but it
		// must never be represented as a completed orchestration.
		if verificationErr == nil {
			events = append(events, evidence.Event{
				EventType: "orchestration.completed",
				ActorType: "system",
				ActorID:   "orchestrator",
				Message:   fmt.Sprintf("scope=read_only_orchestration intent=%s allowed=%v execution_performed=false", classResult.Intent, rtResult.Allowed),
			})
		}
		if err := o.EvidenceStore.RecordEvents(ctx, clientID, requestID, events); err != nil {
			return PipelineResult{}, fmt.Errorf("record orchestration evidence batch: %w", err)
		}
		if verificationErr != nil {
			return PipelineResult{}, verificationErr
		}
	}

	// The in-memory completion marker must never precede durable evidence.
	if o.Audit != nil {
		_ = o.Audit.Record(requestID, "orchestration.completed", fmt.Sprintf("scope=read_only_orchestration intent=%s allowed=%v execution_performed=false", classResult.Intent, rtResult.Allowed))
	}

	return PipelineResult{
		RequestID:      requestID,
		Intent:         classResult.Intent,
		Plan:           plan,
		RuntimeResult:  rtResult,
		PolicyDecision: policy.Decision{Allowed: rtResult.Allowed, ApprovalRequired: rtResult.ApprovalRequired, Reason: rtResult.Reason},
		Provenance:     "orchestrator pipeline; classifier=rule-based; context=rule-based; planner=rule-based",
		CreatedAt:      now,
	}, nil
}
