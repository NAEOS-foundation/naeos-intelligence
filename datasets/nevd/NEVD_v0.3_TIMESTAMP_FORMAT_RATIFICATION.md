# NEVD v0.3 Timestamp Format Ratification

Status: OWNER-RATIFIED  
Date: 2026-12-21  
Scope: Timestamp serialization format only.

## Decision

The owner approves the following canonical timestamp representation for the NEVD v0.3 temporal provenance contract:

- RFC 3339 timestamp syntax, normalized to UTC.
- A literal `Z` suffix; numeric UTC offsets are not accepted in canonical manifest values.
- Exactly six fractional-second digits (microsecond precision).
- Example: `2026-12-21T12:34:56.123456Z`.

## Validation requirements

A conforming parser/validator must reject:
- timezone-naive timestamps;
- timestamps without the literal `Z` suffix;
- timestamps with non-six-digit fractional precision;
- malformed or impossible calendar/time values;
- values that require rounding or truncation to fit the canonical precision.

Validation must not silently normalize a non-conforming value into an accepted value. If source evidence has greater precision, preserve the original source representation in the evidence record and require an explicit, auditable conversion policy before producing a canonical value.

## Separate temporal dimensions

The manifest continues to distinguish:
- `event_time_utc`: when the event occurred;
- `available_at_utc`: when the information became available to the system making the prediction;
- `captured_at_utc`: when the provenance assertion was captured.

These timestamps are not interchangeable. Serialization conformance does not prove that any timestamp is factually correct or that availability is supported by evidence.

## Decisions still open

This ratification does not decide:
- trusted clock source or clock synchronization policy;
- maximum clock uncertainty or uncertainty representation;
- how clock uncertainty is measured and evidenced;
- signer identity, key custody, rotation, revocation, or digital-signature policy.

Until those policies are ratified, provenance claims whose timing cannot be verified remain indeterminate/fail-closed for prediction-time eligibility.

## Non-effects

This decision does not:
- modify the NEVD v0.2 source archive, records, labels, or splits;
- create or populate provenance manifest entries;
- approve any of the 55 observed v0.2 field paths as model inputs;
- approve benchmark release, PR merge, or production use.
