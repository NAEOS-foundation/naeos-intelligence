# NEVD v0.3 — Prediction Cutoff Equality Policy

**Status:** Owner-ratified baseline  
**Ratification:** Owner approval in project conversation on 2026-12-22  
**Scope:** Timestamps exactly equal to the prediction cutoff  
**Compatibility:** This policy supplements, and does not amend, the previously ratified trusted-clock and uncertainty-interval baseline.

## 1. Normative decision

A timestamp estimate exactly equal to the prediction cutoff MUST be classified as `CUTOFF_EQUALITY_UNRESOLVED`. It MUST NOT be admitted as pre-cutoff evidence.

No exception is permitted based on sequence IDs, transaction/log positions, source-native ordering claims, or an inclusive source contract. Such evidence may be retained for audit and diagnosis, but it does not change this classification under this baseline.

## 2. Distinguish point-estimate equality from upper-bound equality

The implementation MUST distinguish:

1. **Point-estimate equality:** `t == c`, where `t` is the timestamp estimate and `c` is the prediction cutoff.
2. **Upper-bound equality:** `t + u == c`, where `u` is the documented uncertainty bound.

Point-estimate equality takes precedence: whenever `t == c`, classify as `CUTOFF_EQUALITY_UNRESOLVED`, including the zero-uncertainty case.

Upper-bound equality remains governed by the previously ratified interval rule. If `t < c`, `t + u == c`, and all trusted-clock, provenance, and uncertainty checks pass, classify as `PRE_CUTOFF`.

## 3. Classification behavior

| Condition | Classification | Eligible as model-time evidence? |
|---|---|---|
| `t < c`, `t + u < c`, all baseline checks pass | `PRE_CUTOFF` | Yes |
| `t < c`, `t + u == c`, all baseline checks pass | `PRE_CUTOFF` | Yes |
| `t == c`, regardless of `u` or additional ordering claims | `CUTOFF_EQUALITY_UNRESOLVED` | No |
| Uncertainty interval crosses the cutoff | `CUTOFF_OVERLAP` | No |
| Clock, provenance, or uncertainty is missing or indefensible | `UNVERIFIED` | No |
| `t - u > c`, all baseline checks pass | `POST_CUTOFF` | No |

The interval rules continue to apply as previously ratified, subject to the explicit precedence for `t == c` above.

## 4. Fail-closed requirements

The equality classification MUST NOT be overridden when:

- timestamps are rounded, truncated, or display-formatted;
- timestamp precision is insufficient to establish a strict pre-cutoff value;
- clock domains or time bases cannot be compared defensibly;
- source ordering evidence is missing, contradictory, or unverifiable;
- clock rollback, unsynchronized state, or uncertainty invalidates the baseline classification.

Sequence IDs, transaction IDs, log offsets, and source-native ordering evidence MAY be preserved as audit metadata, but MUST NOT promote a `t == c` event to `PRE_CUTOFF` under this policy.

## 5. Unchanged controls and non-goals

This policy does not:

- change the ratified RFC 3339 UTC serialization format;
- change the trusted-clock hierarchy or uncertainty interval formula;
- establish numeric uncertainty maxima or universal tolerances;
- approve any of the 55 observed fields as model inputs;
- generate operational timestamps or provenance manifest entries;
- modify the v0.2 archive, records, labels, or splits;
- ratify benchmark release or authorize merging PR #93.

## 6. Audit requirements

For every equality case encountered, retain the exact timestamp estimate, cutoff, uncertainty value and unit, source/clock references, baseline trust evidence, resulting classification, and verifier/version. Preserve source-native ordering evidence as supplemental audit material when available, without treating it as an override.

