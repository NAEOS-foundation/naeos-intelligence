# NEVD v0.2 semantic and methodological audit plan

Status: **PLANNED — NOT YET EXECUTED**

This document defines the evidence required before NEVD may be described as a research-validated benchmark. The successful archive-validation and repository CI workflows are necessary engineering checks, not semantic or methodological approval.

## 1. Audit objectives

Evaluate whether each record's label is entailed by its evidence, whether the classification can be reproduced, whether data leakage is controlled across splits, and whether human review supports the proposed ground truth.

## 2. Classification contract

Apply this precedence rule to each record:

1. **INVALID** — affirmative evidence contradicts a required claim or demonstrates a policy/contract violation.
2. **INDETERMINATE** — no affirmative contradiction is established, but required evidence is missing, ambiguous, incomplete, or unverifiable.
3. **VALID** — all required evidence is present, attributable, internally consistent, and matches the expected values.

A missing field alone must not be treated as affirmative evidence of invalidity. A contradictory witness must not be downgraded to indeterminate merely because other evidence is missing.

The field `claim.expected` represents the intended truth condition of the claim. It must not be overloaded to mean the record's assigned classification label.

## 3. Per-record evidence audit

For every record, capture:

- record identifier and lineage identifier;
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

## 4. Reason-code baseline

Suggested codes; finalize against the actual schema before annotation.

**INVALID**
- `ARTIFACT_DIGEST_MISMATCH`
- `CONFIGURATION_MISMATCH`
- `DEPENDENCY_CONTRACT_VIOLATION`
- `POLICY_VERSION_MISMATCH`
- `AUTHORIZATION_DENIED`
- `WITNESS_CONTRADICTION`
- `BUILD_IDENTITY_MISMATCH`

**INDETERMINATE**
- `MISSING_PROVENANCE`
- `MISSING_OBSERVATION`
- `AMBIGUOUS_IDENTITY`
- `INCOMPLETE_ENVIRONMENT`
- `UNVERIFIABLE_DEPENDENCY`

**VALID**
- `ALL_REQUIRED_EVIDENCE_MATCHED`

Codes must be mutually understandable, consistently applied, and validated against the final schema. A code is not a substitute for the evidence it describes.

## 5. Split and leakage audit

Verify split assignment by lineage, not merely by record:

- no lineage identifier may appear in more than one of train, validation, and test;
- duplicate or near-duplicate records must not cross split boundaries;
- shared templates, generated seeds, scenario families, and correlated metadata must be examined for leakage;
- report per-split and per-label counts from the actual archive;
- preserve a reproducible manifest of record IDs and lineage-to-split assignments.

Any lineage overlap is a release-blocking failure until corrected and revalidated.

## 6. Schema and reproducibility audit

- Validate every record against the packaged schema, including nested objects and required/optional fields.
- Check enum values, types, nullability, timestamp formats, digest formats, and unknown-field policy.
- Ensure validator behavior is deterministic and reports actionable record-level failures.
- Record archive SHA-256, schema version/digest, validator version/digest, toolchain version, and exact command.
- Test malformed, missing, contradictory, and boundary-case records; include negative tests for path traversal and malformed archives in the packaging workflow.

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

- Archive-validation workflow run [#50829201973](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50829201973): success.
- Repository CI run [#50829739280](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50829739280): success.
- These runs establish that the packaged validator and repository CI completed successfully at their respective commits.
- They do **not** establish that labels are semantically correct, that all evidence is sufficient, that human adjudication occurred, or that the dataset is a validated benchmark.
- Semantic and methodological audit remains **not executed**. No gate B, D, or E approval is claimed by this plan.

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
