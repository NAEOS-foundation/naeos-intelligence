# NEVD v0.2 — Executed Structural Audit Report

**Status:** Preliminary structural profile passed; semantic and human-review gates remain open.  
**Dataset archive:** `NEVD_v0.2_foundation.zip`  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Audit workflow:** [NEVD Dataset Validation #50830783203](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50830783203)  
**Profile implementation commit:** `399bc712848c9961071f614970259aa988acf390`  
**Profile scope:** read-only JSONL inventory, label/split distribution, scenario-ID split isolation, exact duplicate check, and top-level schema inventory.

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

## 8. Inventory tooling note

The workflow also generates a machine-readable inventory artifact. The first schema-outline enhancement attempt exposed a Python syntax error in the inventory script; the error was corrected in commit `8224c989aefc5b5b5ff84188bb8f0aa226f36512`. The corrected script has not yet completed a new NEVD workflow run. Therefore the structural figures above remain grounded in the earlier successful inventory run, and the expanded nested-schema output is pending CI confirmation.

The schema-outline helper was added in commit `ecb691ff7a3f799767818299c103815a7de28124` after the previous run showed a missing helper definition. The corrected implementation still requires a successful workflow run before its output is accepted.

## 9. Schema-depth finding

The successful nested schema-outline output shows that the packaged JSON Schema declares the following top-level fields as objects without nested `properties` constraints: `authorization`, `change_event`, `claim`, `dependency`, `environment`, `evidence`, `execution`, `label`, `metadata`, `observation`, and `scenario`. This means the schema currently enforces the presence/type of these containers at most, but does not define their internal field structure, required nested fields, value types, or enums. This is a material Gate A limitation and blocks reliable schema-driven semantic adjudication until a versioned nested schema is specified and validated against all records.

The inventory script now includes a recursive detector for object schema nodes lacking nested `properties`. Its output must be confirmed by the next successful run. Do not patch the existing v0.2 archive in place; schema and dataset corrections must be released as a new version with new digests and a change log.

The inventory tool now prints its recursive schema-gap findings directly into the Actions log, in addition to the downloadable JSON artifact, so the nested schema audit can be reviewed without relying on artifact extraction. This enhancement is awaiting workflow confirmation.
