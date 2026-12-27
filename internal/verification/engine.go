// Package verification compares declared values. A matching comparison does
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

// Engine compares declared values only. It does not verify execution receipts,
// establish observation provenance, or prove that an external action occurred.
type Engine struct{}

// Consistency is the outcome of comparing two declared values. It is not an
// execution-verification status.
type Consistency string

const (
	ConsistencyMatched      Consistency = "matched"
	ConsistencyMismatched   Consistency = "mismatched"
	ConsistencyInconclusive Consistency = "inconclusive"
)

// ComparisonRecord describes a value comparison correlated to a request. It
// intentionally has no execution identifier or execution-verification result.
type ComparisonRecord struct {
	ComparisonID    string      `json:"comparison_id"`
	CorrelationID   string      `json:"correlation_id"`
	Method          string      `json:"method"`
	ExpectedOutcome string      `json:"expected_outcome"`
	ObservedOutcome string      `json:"observed_outcome"`
	Consistency     Consistency `json:"consistency"`
	ComparedAt      time.Time   `json:"compared_at"`
}

// New creates the comparison engine.
func New() *Engine { return &Engine{} }

func newComparisonID(correlationID, expectedOutcome, observedOutcome string) string {
	sum := sha256.Sum256([]byte(strings.TrimSpace(correlationID) + "\x00" +
		strings.TrimSpace(expectedOutcome) + "\x00" + strings.TrimSpace(observedOutcome)))
	id := sum[:16]
	id[6] = (id[6] & 0x0f) | 0x80
	id[8] = (id[8] & 0x3f) | 0x80
	h := hex.EncodeToString(id)
	return h[:8] + "-" + h[8:12] + "-" + h[12:16] + "-" + h[16:20] + "-" + h[20:]
}

// Compare compares two declared values. Equal non-empty values produce
// ConsistencyMatched only; they do not establish that an execution occurred
// or that an observation is authentic, independent, or trustworthy.
func (e *Engine) Compare(ctx context.Context, correlationID, expectedOutcome, observedOutcome string) (ComparisonRecord, error) {
	if err := ctx.Err(); err != nil {
		return ComparisonRecord{}, err
	}
	if strings.TrimSpace(correlationID) == "" {
		return ComparisonRecord{}, errors.New("correlation ID is required")
	}

	correlationID = strings.TrimSpace(correlationID)
	expectedOutcome = strings.TrimSpace(expectedOutcome)
	observedOutcome = strings.TrimSpace(observedOutcome)

	var consistency Consistency
	switch {
	case expectedOutcome == "" || observedOutcome == "":
		consistency = ConsistencyInconclusive
	case expectedOutcome == observedOutcome:
		consistency = ConsistencyMatched
	default:
		consistency = ConsistencyMismatched
	}

	return ComparisonRecord{
		ComparisonID:    newComparisonID(correlationID, expectedOutcome, observedOutcome),
		CorrelationID:   correlationID,
		Method:          "declared_value_comparison",
		ExpectedOutcome: expectedOutcome,
		ObservedOutcome: observedOutcome,
		Consistency:     consistency,
		ComparedAt:      time.Now().UTC(),
	}, nil
}
