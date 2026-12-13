// Package verification compares declared outcomes. A matching comparison does
// not establish independent evidence or prove that an execution occurred.
package verification

import (
	"context"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"strings"
	"time"
)

// Result is the outcome of a verification.
type Result string

const (
	// ResultVerified means the observed outcome matches the expected outcome.
	ResultVerified Result = "verified"
	// ResultFailed means the observed outcome does not match the expected outcome.
	ResultFailed Result = "failed"
	// ResultInconclusive means there is insufficient evidence to determine the outcome.
	ResultInconclusive Result = "inconclusive"
)

// VerificationRecord is the output of a verification.
type VerificationRecord struct {
	VerificationID  string    `json:"verification_id"`
	ExecutionID     string    `json:"execution_id"`
	Method          string    `json:"method"`
	ExpectedOutcome string    `json:"expected_outcome"`
	ObservedOutcome string    `json:"observed_outcome"`
	Result          Result    `json:"result"`
	VerifiedAt      time.Time `json:"verified_at"`
}

// Engine compares expected and observed outcome strings. Callers must establish
// the provenance and independence of observations before treating them as evidence.
type Engine struct{}

// New creates a verification engine.
func New() *Engine { return &Engine{} }

func newUUID(executionID, expectedOutcome, observedOutcome string) string {
	sum := sha256.Sum256([]byte(strings.TrimSpace(executionID) + "\x00" +
		strings.TrimSpace(expectedOutcome) + "\x00" + strings.TrimSpace(observedOutcome)))
	id := sum[:16]
	id[6] = (id[6] & 0x0f) | 0x80
	id[8] = (id[8] & 0x3f) | 0x80
	h := hex.EncodeToString(id)
	return h[:8] + "-" + h[8:12] + "-" + h[12:16] + "-" + h[16:20] + "-" + h[20:]
}

// Verify compares the observed outcome with the expected outcome and produces
// a verification record. The result is verified when they match, failed when
// they differ and observed is non-empty, and inconclusive when observed is empty.
func (e *Engine) Verify(ctx context.Context, executionID, expectedOutcome, observedOutcome string) (VerificationRecord, error) {
	if err := ctx.Err(); err != nil {
		return VerificationRecord{}, err
	}
	if strings.TrimSpace(executionID) == "" {
		return VerificationRecord{}, errors.New("execution ID is required")
	}

	executionID = strings.TrimSpace(executionID)
	expectedOutcome = strings.TrimSpace(expectedOutcome)
	observedOutcome = strings.TrimSpace(observedOutcome)
	id := newUUID(executionID, expectedOutcome, observedOutcome)

	now := time.Now().UTC()
	var result Result
	switch {
	case expectedOutcome == "" || observedOutcome == "":
		result = ResultInconclusive
	case expectedOutcome == observedOutcome:
		result = ResultVerified
	default:
		result = ResultFailed
	}

	return VerificationRecord{
		VerificationID:  id,
		ExecutionID:     executionID,
		Method:          "outcome_comparison",
		ExpectedOutcome: strings.TrimSpace(expectedOutcome),
		ObservedOutcome: strings.TrimSpace(observedOutcome),
		Result:          result,
		VerifiedAt:      now,
	}, nil
}
