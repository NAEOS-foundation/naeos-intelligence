# NEVD v0.3 Prediction-Time Boundary and Feature Partition Proposal

**Status:** Proposal for owner ratification. Non-normative.  
**Applies to:** NEVD benchmark whose conditionally ratified target is `label.validity` with classes `VALID`, `INVALID`, and `INDETERMINATE`.  
**Source preservation:** No source records, labels, archive bytes, or split assignments are modified by this proposal.

## 1. Decision requested

Ratify the following operational prediction-time boundary:

> A prediction is made after the evidence package and relevant pre-decision context have been assembled, but before the benchmark's reference validity label is assigned, adjudicated, or revealed, and before any post-decision or post-execution outcome that is not part of the declared evidence package becomes available.

The benchmark must specify, per task version, exactly which evidence artifacts are available at that boundary, their timestamps/provenance, and whether they are observed facts, claims, policy decisions, execution results, or post-hoc outcomes. A field name alone does not establish temporal availability.

## 2. Target and prohibited inputs

Target: `label.validity`.

Never include these as model inputs in the initial benchmark:
- every field under `label.*`;
- `claim.expected` (observed distribution aligns directly with the three classes);
- `change_event.changed` (observed distribution strongly tracks VALID/INVALID);
- record identifiers, scenario identifiers, split assignments, source line numbers, annotation/review fields, adjudication outputs, and evaluation-only metadata;
- any derived feature computed from the target, reference label, adjudication, or post-label workflow.

These exclusions are mandatory leakage controls, not claims that the fields are semantically meaningless.

## 3. Proposed top-level field-role partition

This is a conservative starting partition. It is not a feature allowlist; no field becomes an approved input merely because it is classified as a candidate.

| Top-level field | Proposed role | Initial input treatment | Reason / condition |
|---|---|---|---|
| `dataset_id`, `dataset_version`, `schema_version` | Dataset/protocol metadata | Exclude | May encode collection or version artifacts; retain for lineage outside model features. |
| `record_id` | Identifier | Exclude | No predictive identity feature. |
| `scenario` | Scenario/context | Hold out pending review | Inspect nested fields for scenario identity, templates, split proxies, and target-correlated construction. |
| `evidence` | Evidence package | Candidate, field-by-field | Include only artifacts available by the boundary with verified provenance and no label/post-outcome derivation. |
| `execution` | Execution observations | Candidate, field-by-field | Include only execution facts available by the boundary; exclude post-decision outcomes and evaluator annotations. |
| `environment` | Context | Candidate, field-by-field | Verify temporal availability and remove environment/scenario identifiers or synthetic construction proxies. |
| `dependency` | Dependency state | Candidate, field-by-field | Verify state is captured by the boundary and is not a post-hoc verification result derived from the label. |
| `authorization` | Policy/authorization evidence | Candidate, field-by-field | Distinguish pre-decision policy inputs and authorization decisions from later audit/evaluation conclusions. |
| `observation` | Observed result | Hold out pending temporal audit | Some observations may be the very outcome being judged; only explicitly pre-boundary evidence can be considered. |
| `claim` | Claim under evaluation | Hold out pending semantic audit | `claim.expected` is prohibited. Other claim fields require predicate-level review for target encoding and availability. |
| `change_event` | Change/outcome information | Exclude initially | `change_event.changed` is prohibited; other members may encode post-event outcomes. |
| `label` | Reference target and label-side data | Exclude | Target, reason codes, evidence debt, and any derived label-side fields are evaluation-only. |
| `metadata` | Provenance/evaluation metadata | Exclude initially | Permit only non-feature lineage use; review every nested member before any exception. |

## 4. Field-level approval protocol

For every observed JSON path, record:
1. semantic definition and owner;
2. source of truth and provenance;
3. event timestamp and whether available at prediction time;
4. whether it is directly or indirectly derived from `label.validity`, `claim.expected`, `change_event.changed`, adjudication, or post-outcome state;
5. null-versus-absent semantics;
6. type, cardinality, allowed vocabulary, and invariants;
7. role: approved input, target/label-side, metadata/evaluation-only, prohibited leakage, or unresolved;
8. rationale, reviewer, and ratification date.

Default is **unresolved/excluded**. An input requires affirmative approval; absence of a detected correlation is not proof of no leakage.

## 5. Split and evaluation safeguards

- Keep source split assignments immutable during this audit.
- Verify no scenario, template, source artifact, or near-duplicate lineage crosses train/validation/test in a way that permits memorization.
- Do not expose split names, scenario IDs, record IDs, source line numbers, or review queue positions to the model.
- Fit preprocessing, vocabulary, imputation, feature selection, and calibration only on training data; tune on validation; reserve test for final evaluation.
- Report macro-F1, per-class precision/recall, confusion matrix, class support, and calibration metrics only where probabilities are produced and calibration protocol is defined.
- Report results for each class, particularly INDETERMINATE; do not collapse it into INVALID.
- A random record-level split is insufficient evidence of generalization if scenario or source lineage can leak across splits.

## 6. Required audits before any feature allowlist

1. Inspect all 55 normalized observed paths and their nested definitions.
2. Resolve the 11 under-specified nested objects in the proposed schema, without inferring normative semantics from observed values alone.
3. Establish event-time provenance for each candidate input.
4. Test direct leakage and proxy leakage, including exact-value, null/absent, identifier, scenario-template, and split leakage.
5. Ratify predicate semantics and reason-code vocabulary.
6. Obtain independent human adjudication for the 500-record review queue under the approved protocol.
7. Version the final feature allowlist and prediction-time contract; bind benchmark results to both versions and the source archive digest.

## 7. Open owner decisions

- Ratify or amend the operational prediction-time boundary in Section 1.
- Approve or amend the conservative top-level partition in Section 3.
- Name the authoritative event timestamp and evidence cut-off rule.
- Decide whether any nested fields under `observation`, `execution`, `authorization`, or `dependency` are available at the declared boundary.
- Approve field-level exceptions only with provenance and leakage evidence.

## 8. Current gate status

This proposal does not close semantic, human-review, or benchmark-suitability gates. No feature allowlist is approved yet. The dataset remains unsuitable for a benchmark release until the open decisions and required audits above are completed.

