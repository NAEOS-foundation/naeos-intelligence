# NEVD v0.3 Temporal Provenance — Timestamp Contract Ratification Proposal

**Status:** PROPOSAL — AWAITING OWNER DECISION  
**Scope:** Timestamp representation and semantic separation for the separate provenance manifest  
**Source archive:** NEVD v0.2, immutable

## 1. Recommended decision

Adopt the following timestamp representation for manifest v1:

- RFC 3339 UTC timestamp strings.
- UTC is represented with the literal `Z` suffix.
- Exactly six fractional-second digits (microsecond precision).
- Example: `2026-12-21T12:34:56.123456Z`.
- Reject timezone-naive values, local offsets, malformed calendar values, and unsupported precision. Do not round values to make them pass a cutoff.

This is a serialization rule. It does not establish that a timestamp is true, trustworthy, or sufficient to prove field availability.

## 2. Keep three timestamp meanings distinct

| Field | Meaning | Must not be interpreted as |
|---|---|---|
| `event_time_utc` | When the underlying event occurred | Proof that the value was available to the prediction system |
| `available_at_utc` | Earliest evidenced time the exact field value was available to the prediction system | Time when the manifest was written |
| `captured_at_utc` | Time the provenance assertion was captured into the manifest | Original event time or availability time |

A field remains HOLD unless its `available_at_utc` is supported by accessible evidence and is at or before the task prediction cutoff.

## 3. Clock trust is a separate decision

This proposal does not yet ratify a clock source or uncertainty threshold. Before operational collection, the owner must approve:
- the clock authority/source used by each producer;
- synchronization and monitoring evidence;
- how clock uncertainty is recorded;
- the maximum acceptable uncertainty relative to the prediction cutoff;
- treatment of clock drift, unavailable synchronization, and conflicting clocks.

If uncertainty could cross the prediction cutoff, the assertion must fail closed as UNVERIFIED or CONFLICTING.

## 4. Non-mutation and implementation boundary

- No timestamps are inferred from file modification times, commit times, line order, or current time.
- No source archive, records, labels, or split assignments are modified.
- No operational manifest entries are created.
- This proposal does not approve model inputs, benchmark release, PR merge, or validator implementation.

## 5. Owner decision requested

Approve or amend the timestamp serialization rule in section 1 only. Clock trust and uncertainty policy remain separate pending decisions.
