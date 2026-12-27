package verification

import (
	"context"
	"testing"
)

func TestNewReturnsNonNil(t *testing.T) {
	if New() == nil {
		t.Fatal("New() returned nil engine")
	}
}

func TestCompare_MatchingValuesAreOnlyConsistency(t *testing.T) {
	rec, err := New().Compare(context.Background(), "req-1", "completed", "completed")
	if err != nil {
		t.Fatalf("Compare() error = %v", err)
	}
	if rec.Consistency != ConsistencyMatched {
		t.Fatalf("consistency = %q, want %q", rec.Consistency, ConsistencyMatched)
	}
	if rec.CorrelationID != "req-1" || rec.ComparisonID == "" {
		t.Fatalf("comparison identifiers = %+v", rec)
	}
	if rec.Method != "declared_value_comparison" || rec.ComparedAt.IsZero() {
		t.Fatalf("comparison metadata = %+v", rec)
	}
	if rec.ExpectedOutcome != "completed" || rec.ObservedOutcome != "completed" {
		t.Fatalf("comparison values = %+v", rec)
	}
}

func TestCompare_MismatchIsNotVerified(t *testing.T) {
	rec, err := New().Compare(context.Background(), "req-1", "completed", "failed")
	if err != nil {
		t.Fatalf("Compare() error = %v", err)
	}
	if rec.Consistency != ConsistencyMismatched {
		t.Fatalf("consistency = %q, want %q", rec.Consistency, ConsistencyMismatched)
	}
}

func TestCompare_EmptyValuesAreInconclusive(t *testing.T) {
	rec, err := New().Compare(context.Background(), "req-1", "   ", "completed")
	if err != nil {
		t.Fatalf("Compare() error = %v", err)
	}
	if rec.Consistency != ConsistencyInconclusive || rec.ExpectedOutcome != "" {
		t.Fatalf("comparison = %+v, want inconclusive normalized values", rec)
	}
}

func TestCompare_RequiresCorrelationID(t *testing.T) {
	if _, err := New().Compare(context.Background(), "  ", "a", "a"); err == nil {
		t.Fatal("Compare() error = nil, want missing correlation ID error")
	}
}

func TestCompare_ContextCancelled(t *testing.T) {
	ctx, cancel := context.WithCancel(context.Background())
	cancel()
	if _, err := New().Compare(ctx, "req-1", "a", "a"); err == nil {
		t.Fatal("Compare() error = nil, want context cancelled error")
	}
}

func TestCompare_IDsAreStablePerCorrelationAndValues(t *testing.T) {
	e := New()
	first, err := e.Compare(context.Background(), "req-1", "completed", "completed")
	if err != nil {
		t.Fatalf("Compare() error = %v", err)
	}
	replay, err := e.Compare(context.Background(), "req-1", "completed", "completed")
	if err != nil {
		t.Fatalf("Compare() replay error = %v", err)
	}
	if first.ComparisonID != replay.ComparisonID {
		t.Fatalf("replay comparison ID = %q, want %q", replay.ComparisonID, first.ComparisonID)
	}
	otherRequest, err := e.Compare(context.Background(), "req-2", "completed", "completed")
	if err != nil {
		t.Fatalf("Compare() second request error = %v", err)
	}
	if first.ComparisonID == otherRequest.ComparisonID {
		t.Fatal("different correlations produced the same comparison ID")
	}
	otherValues, err := e.Compare(context.Background(), "req-1", "completed", "failed")
	if err != nil {
		t.Fatalf("Compare() different values error = %v", err)
	}
	if first.ComparisonID == otherValues.ComparisonID {
		t.Fatal("different values produced the same comparison ID")
	}
}
