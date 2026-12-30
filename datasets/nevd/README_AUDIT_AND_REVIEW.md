# NEVD v0.2 Audit and Human Review Pack

**Status:** PRE-RELEASE / NOT BENCHMARK-READY  
**Implementation PR:** [#93](https://github.com/NAEOS-foundation/naeos-intelligence/pull/93) — merged on 2026-12-27. This merge delivered the read-only validation workflow; it did **not** approve the dataset, labels, model inputs, benchmark, or public release.  
**Immutable source archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`

## Evidence baseline

- 1,500 JSONL records; zero JSON parse errors in successful CI validation.
- 500 VALID, 500 INVALID, 500 INDETERMINATE in the observed sample.
- Deep inventory: 55 normalized observed field paths, including 11 object containers.
- The packaged v0.2 schema leaves 11 nested object containers without nested `properties`.
- The non-normative v0.3 observed-shape proposal passed its bounded compatibility check; this is not full JSON Schema validation or semantic approval.
- Semantic profile flags 500 records for review. This is not a finding that those records are mislabeled.
- Potential direct target proxies include `claim.expected` and `change_event.changed` for a task predicting `label.validity`; owner must ratify the feature/target boundary.

## Working documents

| Document | Purpose |
|---|---|
| [v0.2 structural audit report](./NEVD_v0.2_audit_report.md) | Dataset inventory and structural findings. |
| [v0.2 semantic profile report](./NEVD_v0.2_semantic_profile_report.md) | Aggregate cross-field findings and review signals. |
| [v0.3 field contract matrix](./NEVD_v0.3_FIELD_CONTRACT_MATRIX.md) | Observed field shapes and unresolved contract decisions. |
| [v0.3 schema proposal notes](./NEVD_v0.3_SCHEMA_PROPOSAL_NOTES.md) | Non-normative schema design. |
| [v0.2 field-role inventory proposal](./NEVD_v0.2_FIELD_ROLE_INVENTORY_PROPOSAL.md) | Proposal for all 55 field paths and leakage controls. |
| [P0.4.3 AI generation and label lineage reconstruction](./NEVD_v0.3_P0_4_3_AI_GENERATION_AND_LABEL_LINEAGE_RECONSTRUCTION.md) | Separates owner assertions from recoverable generation and label-lineage evidence. |
| [P0.4.4 owner verification evidence intake](./NEVD_v0.3_P0_4_4_OWNER_VERIFICATION_EVIDENCE_INTAKE.md) | Captures present-day owner recollection and inventories historical artifacts without fabricating review records. |
| [P0.5 label leakage and owner verification audit](./NEVD_v0.3_P0_5_LABEL_LEAKAGE_AND_OWNER_VERIFICATION_AUDIT.md) | Records target-proxy risks and limits of current label-verification evidence. |
| [human adjudication protocol proposal](./NEVD_v0.2_HUMAN_ADJUDICATION_PROTOCOL_PROPOSAL.md) | Independent review and adjudication workflow. |
| [annotation guideline draft](./NEVD_v0.2_ANNOTATION_GUIDELINE_DRAFT.md) | Reviewer-facing draft; requires owner ratification. |
| [annotation template](./NEVD_v0.2_annotation_template.csv) | Empty append-only annotation record template. |
| [human review readiness checklist](./NEVD_v0.2_HUMAN_REVIEW_READINESS.md) | Preconditions and post-review evidence checklist. |

## Release gate status

| Gate | Status | Evidence needed to close |
|---|---|---|
| A — Structural | PARTIAL | Normative nested schema, full JSON Schema validation, negative fixtures, explicit null/absent and array contracts. |
| B — Semantic | OPEN | Predicate/evidence semantics, independent source-evidence review, adjudication outcomes. |
| C — Reproducibility | PARTIAL | Repeatable CI is present; add immutable run manifest and verify end-to-end reproducibility across clean runs. |
| D — Human review | OPEN | Two independent qualified annotators, approved guideline, agreement report, adjudication. |
| E — Benchmark suitability | OPEN | Ratified feature/target/metadata partition, leakage tests, lineage-aware split validation, human-review acceptance. |

## Non-negotiable controls

1. Do not modify the v0.2 source archive or labels during audit/review.
2. Do not treat proposal schema constraints as normative until owner ratification.
3. Do not start live annotation until the owner approves the guideline and supplies predicate/reason-code definitions.
4. Exclude target-side labels and potential target proxies from model inputs unless a task-specific protocol explicitly justifies otherwise.
5. Do not claim benchmark readiness or release while any required gate remains open.
6. PR #93 is already merged. Any future semantic, dataset, or benchmark release change requires its own review and explicit owner approval; do not treat the implementation merge as release authorization.

## Immediate owner decisions

1. Approve or revise the benchmark task and prediction-time boundary.
2. Ratify the 55-path role partition, especially `claim.expected`, `change_event.changed`, `authorization.decision`, and observation fields.
3. Approve predicate semantics, null/absent meanings, reason-code definitions, and reviewer guideline.
4. Assign two independent reviewers and an adjudicator.
5. Approve acceptance thresholds for inter-annotator agreement and unresolved cases.
6. Complete the P0.4.4 owner verification evidence intake where recollection or retained artifacts permit; unknown historical facts must remain `NOT_KNOWN` or `NOT_RETAINED`.

**Current conclusion:** CI proves automated checks pass on the tested commits. It does not prove semantic correctness, human adjudication, or benchmark suitability. The dataset remains pre-release.
