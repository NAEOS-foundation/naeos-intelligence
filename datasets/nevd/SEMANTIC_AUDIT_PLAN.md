# NEVD v0.2 semantic and methodological audit plan

Status: **PARTIALLY EXECUTED — structural profile complete; semantic adjudication pending**

This document defines the evidence required before NEVD may be described as a research-validated benchmark. Archive validation and repository CI are necessary engineering checks, not semantic or methodological approval.

## 1. Audit objectives

Evaluate whether each record's label is entailed by its evidence, whether the classification can be reproduced, whether data leakage is controlled across splits, and whether human review supports the proposed ground truth.

## 2. Classification contract

Apply this precedence rule to each record:

1. **INVALID** — affirmative evidence contradicts a required claim or demonstrates a policy/contract violation.
2. **INDETERMINATE** — no affirmative contradiction is established, but required evidence is missing, ambiguous, incomplete, or unverifiable.
3. **VALID** — all required evidence is present, attributable, internally consistent, and matches the expected values.

A missing field alone must not be treated as affirmative evidence of invalidity. A contradictory witness must not be downgraded to indeterminate merely because other evidence is missing.

The field `claim.expected` represents the intended truth condition of the claim. It must not be overloaded to mean the record's assigned classification label. The exact nested schema mapping for expected/observed comparisons must be confirmed before implementing label adjudication.

## 3. Per-record evidence audit

For every record, capture:

- `record_id` and scenario/lineage identifier;
- assigned label and independently derived audit label;
- claim and expected condition;
- evidence required by the claim;
- expected and observed values where comparison is meaningful;
- evidence provenance, source identity, and integrity/digest where applicable;
- policy, schema, dependency-contract, and build identity versions where applicable;
- authorization decision and execution observation where applicable;
- missing, ambiguous, contradictory, or not-applicable evidence;
- deterministic reason codes and concise rationale.

Do not invent expected values where the source package does not define them. Mark the evidence gap and classify the record under the classification contract.

## 4. Observed reason-code baseline

The executable inventory of the packaged JSONL found 20 observed codes, each appearing in 50 records. The same 20 values were present in both `label.evidence_debt` and `label.reason_codes` in the inventory.

**Observed INVALID codes**
- `ARTIFACT_DIGEST_MISMATCH`
- `BUILD_IDENTITY_MISMATCH`
- `AUTHORIZATION_POLICY_VIOLATION`
- `ENVIRONMENT_DRIFT`
- `DEPENDENCY_CONTRACT_MISMATCH`
- `OBSERVATION_CONTRADICTION`
- `POLICY_VERSION_MISMATCH`
- `PROVENANCE_CHAIN_MISMATCH`
- `CLAIM_WITNESS_CONFLICT`
- `STALE_EVIDENCE_REUSE`

**Observed INDETERMINATE codes**
- `PROVENANCE_MISSING`
- `BUILD_ATTESTATION_MISSING`
- `AUTHORIZATION_RECORD_MISSING`
- `ENVIRONMENT_EVIDENCE_MISSING`
- `DEPENDENCY_IDENTITY_UNKNOWN`
- `OBSERVATION_INCOMPLETE`
- `POLICY_APPLICABILITY_UNKNOWN`
- `PROVENANCE_ORDER_UNKNOWN`
- `CLAIM_SCOPE_AMBIGUOUS`
- `CHANGE_IMPACT_UNKNOWN`

The inventory found no reason codes or evidence-debt entries on the 500 VALID records. This is a descriptive observation, not proof that all required evidence is present. The taxonomy above is the actual package vocabulary and supersedes the earlier illustrative list. Its semantic appropriateness and one-to-one relationship to evidence must still be adjudicated.

## 5. Split and leakage audit

Verify split assignment by lineage, not merely by record:

- no lineage identifier may appear in more than one of train, validation, and test;
- duplicate or near-duplicate records must not cross split boundaries;
- shared templates, generated seeds, scenario families, and correlated metadata must be examined for leakage;
- report per-split and per-label counts from the actual archive;
- preserve a reproducible manifest of record IDs and lineage-to-split assignments.

The first automated profile used `scenario.scenario_id` as the lineage proxy because it is the explicit scenario identifier in the package. Confirm that this is the intended leakage-control unit and inspect any other shared scenario/template dependencies. Any lineage overlap is a release-blocking failure until corrected and revalidated.

## 6. Schema and reproducibility audit

- Validate every record against the packaged schema, including nested objects and required/optional fields.
- Check enum values, types, nullability, timestamp formats, digest formats, and unknown-field policy.
- Ensure validator behavior is deterministic and reports actionable record-level failures.
- Record archive SHA-256, schema version/digest, validator version/digest, toolchain version, and exact command.
- Test malformed, missing, contradictory, and boundary-case records; include negative tests for path traversal and malformed archives in the packaging workflow.

The schema inventory identifies the required top-level fields as: `dataset_id`, `dataset_version`, `record_id`, `schema_version`, `scenario`, `evidence`, `execution`, `environment`, `dependency`, `authorization`, `observation`, `claim`, `change_event`, `label`, and `metadata`. Nested constraints still require a dedicated schema conformance report.

## 7. Human annotation and adjudication

Use independent annotators who did not author the original labels where feasible. Keep original labels hidden during the first-pass review.

Minimum annotation fields:

- `record_id`
- `annotator_id`
- `guideline_version`
- `label`
- `reason_codes`
- `confidence` (1–5)
- `rationale`
- `adjudication_status`
- `adjudicated_label`
- `review_timestamp`

Measure agreement before adjudication and report the metric, sample size, class distribution, disagreements, adjudication procedure, and unresolved cases. Do not present an agreement statistic without defining the sampling and calculation method.

## 8. Release gates

| Gate | Required evidence | Blocking condition |
|---|---|---|
| A — Structural | ZIP integrity, schema conformance, record counts, required fields | Any structural/schema failure |
| B — Semantic | Per-record label/evidence audit and reason-code consistency | Unsupported or contradictory labels |
| C — Reproducibility | Versioned validator, deterministic rerun, digests and manifest | Non-reproducible result |
| D — Human review | Independent annotation, agreement report, adjudication | No independent review or unresolved critical disagreement |
| E — Benchmark suitability | Split/lineage isolation, leakage review, documented limitations | Leakage or unsupported benchmark claims |

## 9. Current evidence and limitations

- Archive validator and executable inventory: [NEVD validation run #50830783203](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50830783203): success.
- Latest profile commit at execution: `399bc712848c9961071f614970259aa988acf390`.
- The profile reports 1,500 parseable records, zero exact duplicate records, balanced labels (500 each), split sizes 900/300/300, 30 scenario IDs of 50 records each, and zero scenario-ID overlap across splits.
- Per split, each label has 300/100/100 records in train/validation/test respectively.
- All seven implemented structural checks passed. These checks are not a full JSON Schema implementation and do not prove semantic label correctness.
- The inventory reports a 20-code reason/evidence-debt vocabulary, with 50 occurrences per code; VALID records have empty reason/evidence-debt arrays.
- These results do **not** establish that labels are semantically correct, that evidence values support each claim, that human adjudication occurred, or that the dataset is a validated benchmark.
- Gate A is partially evidenced; Gate C is partially evidenced. Gate B, D, and E remain open.

## 10. Audit output required

Before approval, publish a versioned audit report containing:

1. dataset/archive and schema digests;
2. validator version and reproducibility command;
3. record-level findings with stable IDs;
4. label confusion/disagreement summary against adjudicated labels;
5. per-split class and lineage counts;
6. leakage and duplicate analysis;
7. schema failure and reason-code statistics;
8. limitations, unresolved issues, remediation commits, and gate-by-gate decisions.

Do not relabel, delete, or rewrite source records silently. Corrections must produce a versioned dataset release with a change log and new digest.
