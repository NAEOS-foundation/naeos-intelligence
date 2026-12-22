# NEVD v0.3 — P0 Feature Eligibility Audit

**Status:** EXECUTED — PRELIMINARY, FAIL-CLOSED
**Task:** Predict `label.validity` (VALID / INVALID / INDETERMINATE)
**Source baseline:** NEVD v0.2 archive SHA-256 `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`
**Audit register:** [NEVD_v0.3_FIELD_LEVEL_PREDICTION_TIME_AUDIT.md](./NEVD_v0.3_FIELD_LEVEL_PREDICTION_TIME_AUDIT.md)
**Decision authority:** owner approval required for any promotion to model input.

## 1. Result

All 55 observed normalized paths were reviewed against the ratified temporary prediction-time boundary and current semantic/leakage evidence.

| Disposition | Count | Meaning |
|---|---:|---|
| EXCLUDE — target, proxy, identifier, metadata, evaluation, or label-side | 22 | Not eligible as model predictors for this benchmark task |
| HOLD — containers or unresolved candidate/high-risk fields | 33 | Blocked pending field-level semantic, temporal, provenance, and leakage evidence |
| APPROVED model inputs | 0 | No field currently meets the approval standard |
| **Total reviewed** | **55** | Complete observed-path coverage |

The 33 HOLD paths comprise 9 parent containers and 24 nested candidate/high-risk leaf paths. Parent containers must never be passed wholesale to the model; review applies to their individual child fields.

## 2. Hard exclusions

The following remain prohibited for the `label.validity` prediction task:

- `claim.expected`: observed as an exact class-aligned proxy in the source sample.
- `change_event.changed`: observed as a strong proxy, perfectly separating VALID and INVALID in this sample.
- All `label.*` fields, including `label.validity`, `label.reason_codes`, and `label.evidence_debt`.
- Record, scenario, lineage, evidence, and execution identifiers.
- Split assignment and annotation/review/evaluation metadata.

These decisions are task-specific leakage controls. They do not claim that every excluded field is intrinsically useless for every possible task.

## 3. HOLD fields: promotion requirements

A HOLD field may be reconsidered only when its review record contains all of the following:

1. Normative semantic definition and accountable source owner.
2. Source-of-truth and provenance chain for the exact field value.
3. Evidence that the value was available before the prediction cutoff, using the ratified timestamp and uncertainty policy.
4. Evidence that the value is not derived from the target, label assignment, adjudication, or post-outcome state.
5. Explicit semantics for absent, JSON null, empty, and concrete values.
6. Type, vocabulary, cardinality, normalization, and cross-field constraints.
7. Leakage checks covering target proxies, null/absence patterns, identifiers, scenario/template lineage, source lineage, and split membership.
8. Written owner approval tied to a versioned feature contract.

A candidate label in an earlier proposal is not approval. Correlation, predictive performance, or a passing structural schema check cannot substitute for temporal and semantic evidence.

## 4. Required next work

1. Resolve the 9 container paths by reviewing child fields only; no container flattening.
2. Prioritize 24 nested HOLD paths by temporal and semantic risk.
3. Build a feature contract for each candidate that survives review.
4. Implement a projection builder only after an explicit allowlist is ratified.
5. Add automated denylist/leakage tests before generating any model-input projection.
6. Keep target labels in a separate evaluation/training-target channel, never in feature payloads.

## 5. Non-mutation and release controls

- NEVD v0.2 source archive, records, labels, and split assignments remain unchanged.
- No model-input JSONL projection has been generated.
- No training or benchmark score is authorized by this audit.
- No field is approved for model input (0/55).
- This audit does not close human adjudication, temporal provenance, semantic label validity, independent review, or benchmark-readiness gates.
- PR #93 remains draft/open; no merge or release approval is implied.

## 6. Evidence and reproducibility

This report consolidates the existing 55-path register and the previously recorded structural/semantic audit findings. It is a governance disposition, not a new claim that source timestamps or provenance were independently verified. The source inventory and field-level register remain the detailed evidence records.

**P0 decision:** field coverage is complete for the observed 55 paths; feature eligibility is not. Fail closed with 0 approved inputs until the promotion requirements above are met.
