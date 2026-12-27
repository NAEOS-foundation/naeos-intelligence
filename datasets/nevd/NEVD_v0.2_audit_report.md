# NEVD v0.2 — Executed Structural Audit Report

**Status:** Preliminary structural profile passed; semantic and human-review gates remain open.  
**Dataset archive:** `NEVD_v0.2_foundation.zip`  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Latest audit workflow:** [NEVD Dataset Validation #50832295784](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50832295784) — success at inventory commit `c9bc5b1ac056f169c536fa2ab6eb7ea00d922d17`  
**Profile implementation commit:** `399bc712848c9961071f614970259aa988acf390`  
**Profile scope:** read-only JSONL inventory, observed record-field paths/types, label/split distribution, scenario-ID split isolation, exact duplicate check, and recursive schema-gap detection.

## 1. Structural profile

| Check | Observed | Result |
|---|---:|---|
| JSONL records | 1,500 | Pass |
| JSON parse errors | 0 | Pass |
| Exact duplicate record groups | 0 | Pass |
| VALID | 500 | Pass |
| INVALID | 500 | Pass |
| INDETERMINATE | 500 | Pass |
| Train | 900 | Pass |
| Validation | 300 | Pass |
| Test | 300 | Pass |
| Scenario IDs | 30 | Pass |
| Records per scenario ID | 50 each | Pass |
| Scenario IDs crossing splits | 0 | Pass |

## 2. Label distribution by split

| Split | VALID | INVALID | INDETERMINATE | Total |
|---|---:|---:|---:|---:|
| Train | 300 | 300 | 300 | 900 |
| Validation | 100 | 100 | 100 | 300 |
| Test | 100 | 100 | 100 | 300 |
| **Total** | **500** | **500** | **500** | **1,500** |

Scenario-ID distribution by split: train 18, validation 6, test 6. The executed check found no scenario ID assigned to more than one split.

**Limitation:** `scenario.scenario_id` was used as the lineage proxy. This establishes isolation at that identifier only. It does not establish absence of near-duplicate content, shared template leakage, shared generation seeds, or other cross-scenario dependencies.

## 3. Observed reason-code and evidence-debt vocabulary

The profile found 20 distinct values, each appearing 50 times in both `label.reason_codes` and `label.evidence_debt`.

**INVALID**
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

**INDETERMINATE**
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

All 500 VALID records had empty reason-code and evidence-debt arrays. This is a distribution finding only; it is not evidence that every VALID record contains complete and matching evidence.

## 4. Schema inventory

The packaged schema is `NEVD_v0.2/record.schema.json`, titled `NEVD v0.2 Record`, using JSON Schema draft 2020-12.

The schema declares these required top-level fields:

`dataset_id`, `dataset_version`, `record_id`, `schema_version`, `scenario`, `evidence`, `execution`, `environment`, `dependency`, `authorization`, `observation`, `claim`, `change_event`, `label`, and `metadata`.

This inventory did not independently implement full JSON Schema validation. The packaged validator completed successfully, but its precise schema coverage must be verified before Gate A is fully closed.

## 5. Findings and unresolved questions

1. **Distribution is balanced.** This is useful for controlled evaluation but does not establish realistic class prevalence.
2. **Scenario-ID split isolation passes.** A deeper near-duplicate and shared-template leakage analysis is still required.
3. **Reason-code vocabulary is consistent in frequency.** Semantic entailment between each code, its evidence, and the assigned label has not been tested.
4. **VALID records have no reason/evidence-debt entries.** Required evidence completeness and expected-versus-observed matches still need record-level evaluation.
5. **No human adjudication evidence is present in this profile.** Original labels must not be treated as independent ground truth.
6. **Synthetic-data and benchmark limitations remain.** No claim of production representativeness or research-validated benchmark status is approved.

## 6. Gate decision

| Gate | Decision | Basis |
|---|---|---|
| A — Structural | **Partial** | ZIP/JSONL profile and top-level schema inventory pass; full nested schema coverage still to verify |
| B — Semantic | **Open** | No independent expected-versus-observed adjudication |
| C — Reproducibility | **Partial** | CI workflow and inventory rerun pass; validator/schema digests and full reproducibility manifest still needed |
| D — Human review | **Open** | No independent annotation/adjudication report |
| E — Benchmark suitability | **Open** | Scenario-ID isolation passes; near-duplicate/template leakage and external validity remain unassessed |

## 7. Next executable audit

The next implementation step is a record-level semantic evaluator that maps the actual schema paths for claim expectations, evidence witnesses, execution, environment, dependency, authorization, observation, and change events. It must produce per-record findings without silently changing labels. Any classification disagreement must be written to a separate adjudication output, not patched into the source JSONL.

## 8. Confirmed recursive schema and record-field inventory

The latest successful workflow (#50832295784, commit `c9bc5b1ac056f169c536fa2ab6eb7ea00d922d17`) confirms the recursive schema detector and record-field inventory execute successfully.

- The JSONL inventory reports **55 observed field paths** across 1,500 records.
- The schema detector reports **11 object nodes without nested `properties`**: `$.authorization`, `$.change_event`, `$.claim`, `$.dependency`, `$.environment`, `$.evidence`, `$.execution`, `$.label`, `$.metadata`, `$.observation`, and `$.scenario`.
- The field inventory records path presence and observed JSON types, including nullable values. For example, `$.claim.expected` is boolean in 1,000 records and null in 500; several evidence/authorization/execution/observation witness fields also contain null values.
- The inventory does not infer enum domains, semantic meaning, requiredness policy, or cross-field invariants. Array inspection is limited to a representative first element for nested path walking; array item schemas still require explicit review.

This confirms the schema-depth finding and supplies a field map for drafting a versioned schema. It does **not** close Gate A: full nested constraints and validation against all records remain outstanding.

## 9. Gate decision

| Gate | Decision | Basis |
|---|---|---|
| A — Structural | **Partial** | ZIP/JSONL profile and recursive inventory pass; 11 nested object schemas remain underspecified |
| B — Semantic | **Open** | No independent expected-versus-observed adjudication |
| C — Reproducibility | **Partial** | Workflow and inventory rerun pass; a complete reproducibility manifest and validator/schema digests remain needed |
| D — Human review | **Open** | No independent annotation/adjudication report |
| E — Benchmark suitability | **Open** | Scenario-ID isolation passes; near-duplicate/template leakage and external validity remain unassessed |

## 10. Next executable audit

Use the 55 observed paths to prepare a **draft nested schema** in a new versioned proposal, not by editing the v0.2 archive. Derive observed types and nullability from inventory; do not infer enums, requiredness, or business semantics without owner-approved rules. Then run full JSON Schema validation against all 1,500 records and produce a separate semantic review queue. No source labels or records may be silently changed.


## 11. v0.3 observed-shape proposal compatibility check

The v0.3 non-normative observed-shape proposal was checked against the immutable v0.2 JSONL source in GitHub Actions:

- Workflow: [NEVD Dataset Validation #50835247799](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50835247799)
- Commit: `6ea0aa419431856b8fec429e27ffab90bdb880d0`
- Records examined: 1,500
- JSON parse errors: 0
- Invalid JSON-path groups: 0
- Total violations: 0
- Source JSONL SHA-256: `a6b3f1b406c0dc7b18b46ad0662ef3e4554e3bb4d0bfbfb8705ae8c1c5b63454`
- Proposal SHA-256: `5a833163978db7ec6239efd750370538d8712c3d1abaacad007e5e3b8eae7879`

The checker is a bounded implementation of only `type`, `required`, `properties`, and `items`, matching the keywords used by this proposal. It is not a general JSON Schema validator. It does not check enums, formats, additional properties, array cardinality, cross-field invariants, evidence sufficiency, or semantic labels. The result therefore establishes only that all 1,500 source records are compatible with the limited observed-shape constraints encoded in the non-ratified proposal.

Gate A gains evidence for the candidate's observed structural shape, but remains **partial** pending full schema validation, normative contract decisions, and negative fixtures. Gates B, D, and E remain open; Gate C remains partial.


## 12. Read-only semantic consistency profile

The first aggregate cross-field semantic profile completed successfully in [NEVD Dataset Validation #50835811691](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50835811691), at commit `5b294741f5ad471cb1a5903fbac173859ea0125f`.

The profile examined all 1,500 records, found zero JSON parse errors and zero unrecognized labels, and generated a separate review queue of 500 records. No labels or source records were changed.

Priority findings are documented in [NEVD_v0.2_semantic_profile_report.md](./NEVD_v0.2_semantic_profile_report.md):

- 400 INVALID records have `claim.expected=false` and `observation.witness_result=true`; predicate-specific semantics and witness evidence must be reviewed before interpreting this as contradiction.
- 450 INVALID records have `authorization_evidence=true` and `decision=ALLOW`; an ALLOW at this boundary does not necessarily establish overall record validity.
- 450 INDETERMINATE records have positive witness and authorization signals; other evidence dimensions may still be incomplete or unknown.
- The sets of `reason_codes` and `evidence_debt` are identical in all 1,500 records. Whether they are intentionally synonymous or should have distinct semantics requires owner ratification.
- All 500 INDETERMINATE records have `claim.expected` null/absent in the observed profile. Null semantics remain unratified.

These are review signals, not proven mislabels. Gate B remains **OPEN** pending source-evidence review and independent human adjudication.


### 12.1 Potential target leakage — priority finding

The semantic profile shows that `claim.expected` maps exactly to the three classes in the sample: VALID=true, INVALID=false, INDETERMINATE=null/absent. It also shows `change_event.changed` is false for all 500 VALID records and true for all 500 INVALID records (INDETERMINATE is mixed: 450 false, 50 true).

These fields are therefore **potential target-leakage features** if included in model inputs. This is not yet proof of leakage in a particular benchmark task because their intended role (input, target-side annotation, or metadata) has not been ratified. Before benchmark use, the dataset needs an explicit feature/target/metadata partition and a leakage rerun with target-side fields excluded from model inputs.

See the expanded [semantic profile report](./NEVD_v0.2_semantic_profile_report.md). Gate E remains **OPEN**.
