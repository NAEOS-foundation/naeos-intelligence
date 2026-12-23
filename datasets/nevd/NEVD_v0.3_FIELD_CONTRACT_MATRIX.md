# NEVD v0.3 Field Contract Matrix — Working Draft

**Status:** WORKING DRAFT — NOT RATIFIED  
**Baseline:** NEVD v0.2 immutable archive  
**Source archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Deep inventory evidence:** [Run #50834166211](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50834166211) — job log includes exhaustive field-path output  
**Schema design notes:** [NEVD_v0.3_SCHEMA_PROPOSAL_NOTES.md](./NEVD_v0.3_SCHEMA_PROPOSAL_NOTES.md)  
**Non-normative schema shape proposal:** [NEVD_v0.3_record.schema.proposal.json](./NEVD_v0.3_record.schema.proposal.json)

## 1. Decision rules

This matrix separates observations from contract decisions. Observed presence, type, null frequency, or categorical values are evidence about the sample; none independently establishes requiredness, semantic meaning, or a normative constraint.

- **Observed:** must be populated from the CI inventory output.
- **Contract owner decision:** requiredness, nullability, cardinality, vocabulary, and semantic invariants.
- **Schema encoding:** JSON Schema keyword(s) selected only after the owner decision.
- **Validation evidence:** positive and negative fixtures plus a non-mutating run against all 1,500 v0.2 records.

## 2. Top-level record envelope

The packaged v0.2 schema declares these 15 top-level fields required: `dataset_id`, `dataset_version`, `record_id`, `schema_version`, `scenario`, `evidence`, `execution`, `environment`, `dependency`, `authorization`, `observation`, `claim`, `change_event`, `label`, and `metadata`.

| Field | Observed evidence | Contract decision still required | Candidate schema treatment |
|---|---|---|---|
| `dataset_id` | Present in top-level required list | Stable identifier semantics and allowed pattern | String constraint only after identifier contract |
| `dataset_version` | Present in top-level required list | Version grammar and compatibility meaning | String/pattern after version policy |
| `record_id` | Present in top-level required list | Uniqueness scope and identifier grammar | String; uniqueness checked outside JSON Schema |
| `schema_version` | Present in top-level required list | Supported schema-version policy | String/const/enum only after version policy |
| `scenario` | Object; nested schema was underspecified | Property contract, lineage semantics, requiredness | Explicit properties and reviewed nested requirements |
| `evidence` | Object; nested schema was underspecified | Evidence kinds, provenance, digest/witness semantics | Explicit properties and array item schemas |
| `execution` | Object; nested schema was underspecified | Execution identity, result and event semantics | Explicit properties and reviewed nullability |
| `environment` | Object; nested schema was underspecified | Environment identity and drift semantics | Explicit properties; avoid inferred closed vocabulary |
| `dependency` | Object; nested schema was underspecified | Dependency identity and version resolution | Explicit properties and version semantics |
| `authorization` | Object; nested schema was underspecified | Principal, policy, decision, scope and evidence | Explicit properties; decision vocabulary requires ratification |
| `observation` | Object; nested schema was underspecified | Observation source, completeness and timing | Explicit properties and timestamp policy |
| `claim` | Object; nested schema was underspecified | Expected predicate, scope and witness relationship | Explicit properties; preserve expected as intended truth condition |
| `change_event` | Object; nested schema was underspecified | Change identity, impact and ordering | Explicit properties and event-order policy |
| `label` | Object; nested schema was underspecified | Class assignment, reason codes, evidence-debt semantics | Explicit properties; class/reason vocabulary requires ratification |
| `metadata` | Object; nested schema was underspecified | Producer, generation, provenance and extension policy | Explicit properties; define extension handling deliberately |

## 3. Nested object contract worksheet

The successful deep inventory on the current PR head enumerated direct child paths for all 11 object containers. Every listed child property was present in 1,500/1,500 records; observed type distributions are shown below. For array-valued fields, the separate array worksheet records item-level observations. These observations do not ratify requiredness, nullability, vocabulary, or semantic invariants.

| Parent object | Observed direct child paths (observed JSON type counts) | Required? | Nullable? | Type/cardinality contract | Vocabulary/format | Semantic invariant | Owner decision |
|---|---|---|---|---|---|---|---|
| `scenario` | `description` ("string": 1500; 1500/1,500)<br>`lineage_id` ("string": 1500; 1500/1,500)<br>`scenario_family` ("string": 1500; 1500/1,500)<br>`scenario_id` ("string": 1500; 1500/1,500)<br>`split` ("string": 1500; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `evidence` | `artifact_digest` ("string": 1500; 1500/1,500)<br>`artifact_id` ("string": 1500; 1500/1,500)<br>`evidence_id` ("string": 1500; 1500/1,500)<br>`provenance` ("string": 1500; 1500/1,500)<br>`provenance_status` ("string": 1500; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `execution` | `build_attestation` ("string": 1450, "null": 50; 1500/1,500)<br>`build_identity` ("string": 1500; 1500/1,500)<br>`execution_id` ("string": 1500; 1500/1,500)<br>`test_build_identity` ("string": 1500; 1500/1,500)<br>`test_identity` ("string": 1500; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `environment` | `configuration_digest` ("string": 1450, "null": 50; 1500/1,500)<br>`runtime` ("string": 1500; 1500/1,500)<br>`runtime_version` ("string": 1500; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `dependency` | `contract_id` ("string": 1500; 1500/1,500)<br>`declared_version` ("string": 1500; 1500/1,500)<br>`resolved_version` ("string": 1450, "null": 50; 1500/1,500)<br>`verified` ("boolean": 1450, "null": 50; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `authorization` | `authorization_evidence` ("boolean": 1450, "null": 50; 1500/1,500)<br>`decision` ("string": 1450, "null": 50; 1500/1,500)<br>`policy_id` ("string": 1500; 1500/1,500)<br>`policy_version` ("string": 1450, "null": 50; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `observation` | `boundary` ("string": 1500; 1500/1,500)<br>`observation_complete` ("boolean": 1450, "null": 50; 1500/1,500)<br>`witness_result` ("boolean": 1450, "null": 50; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `claim` | `expected` ("boolean": 1000, "null": 500; 1500/1,500)<br>`predicate` ("string": 1500; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `change_event` | `change_type` ("null": 950, "string": 550; 1500/1,500)<br>`changed` ("boolean": 1500; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `label` | `evidence_debt` ("array": 1500; 1500/1,500)<br>`reason_codes` ("array": 1500; 1500/1,500)<br>`validity` ("string": 1500; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |
| `metadata` | `annotation_status` ("string": 1500; 1500/1,500)<br>`generator_version` ("string": 1500; 1500/1,500)<br>`human_review_status` ("string": 1500; 1500/1,500)<br>`origin` ("string": 1500; 1500/1,500) | TBD | TBD | Observed types only | TBD | TBD | Open |

The exact field paths are derived from the workflow log for run #50834166211, commit `cfc793e4ae0ba0627d136f29970ad096379660f2`. No child path was inferred from naming conventions.
## 4. Array contract worksheet

For each array path identified by deep inventory, record:

- normalized JSON path (using `[]` for each array boundary)
- observed array-length distribution (min, max, and frequency histogram)
- observed item JSON types
- observed object-key shapes, including heterogeneous shapes
- whether empty arrays are valid, required, or context-dependent
- whether order is semantically meaningful
- uniqueness constraints and duplicate-item policy
- item-level requiredness, nullability, and additional-property policy

Observed array findings from run #50834166211: `$.label.evidence_debt` and `$.label.reason_codes` each occur as arrays in 1,500/1,500 records; each has length 0 in 500 records and length 1 in 1,000 records. Each array contains strings only in the observed sample (1,000 items per path). These two paths are the only array-valued record fields reported by the deep inventory. Empty-array meaning, item vocabulary, uniqueness, and ordering remain owner decisions. No array `items` schema is approved by this document.

## 5. Nullability and missingness

These are distinct states and must remain distinct:

1. Property absent.
2. Property present with JSON `null`.
3. Property present with a concrete value.

The inventory observed `$.claim.expected` as boolean in 1,000 records and null in 500. This is evidence that the sample contains both states, not proof that null is semantically valid. Owner decision required: whether null means unknown, not applicable, unavailable, or invalid; and whether omission differs from null.

For every nullable field, document the meaning of null and add positive/negative fixtures for absent, null, and concrete values.

## 6. Label and reason-code governance

Observed reason-code vocabulary in the v0.2 audit report:

**INVALID:** `ARTIFACT_DIGEST_MISMATCH`, `BUILD_IDENTITY_MISMATCH`, `AUTHORIZATION_POLICY_VIOLATION`, `ENVIRONMENT_DRIFT`, `DEPENDENCY_CONTRACT_MISMATCH`, `OBSERVATION_CONTRADICTION`, `POLICY_VERSION_MISMATCH`, `PROVENANCE_CHAIN_MISMATCH`, `CLAIM_WITNESS_CONFLICT`, `STALE_EVIDENCE_REUSE`.

**INDETERMINATE:** `PROVENANCE_MISSING`, `BUILD_ATTESTATION_MISSING`, `AUTHORIZATION_RECORD_MISSING`, `ENVIRONMENT_EVIDENCE_MISSING`, `DEPENDENCY_IDENTITY_UNKNOWN`, `OBSERVATION_INCOMPLETE`, `POLICY_APPLICABILITY_UNKNOWN`, `PROVENANCE_ORDER_UNKNOWN`, `CLAIM_SCOPE_AMBIGUOUS`, `CHANGE_IMPACT_UNKNOWN`.

These are observed candidate values, not yet ratified normative enums. The owner must approve definitions, class compatibility, whether multiple reasons are permitted, whether order matters, and whether evidence-debt is a subset/equivalent/independent concept from reason_codes.

Classification precedence to preserve:
1. INVALID — affirmative contradiction or proven policy/contract violation.
2. INDETERMINATE — no affirmative contradiction, but required evidence is missing, ambiguous, incomplete, or unverifiable.
3. VALID — all required evidence is present, attributable, internally consistent, and matches expected values.

### Potential target-leakage review

The aggregate profile observed `claim.expected` as true for all VALID records, false for all INVALID records, and null/absent for all INDETERMINATE records. It also observed `change_event.changed=false` for all VALID records and `true` for all INVALID records (INDETERMINATE: 450 false, 50 true).

Before v0.3 ratification, the owner must classify every field as one of: **model input**, **target/label**, or **metadata/evaluation-only**. These two fields are potential direct label proxies and must not enter model inputs unless the benchmark task explicitly defines that use and documents the resulting leakage implications. This decision belongs in the feature/target partition and benchmark protocol, not merely in JSON Schema.

Evidence: [NEVD semantic profile report](./NEVD_v0.2_semantic_profile_report.md), based on [workflow #50835944796](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50835944796).

## 7. Non-mutating proposal compatibility run

**Workflow evidence:** [NEVD Dataset Validation #50835247799](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50835247799) at commit `6ea0aa419431856b8fec429e27ffab90bdb880d0`.

| Measure | Result |
|---|---:|
| Source records examined | 1,500 |
| JSON parse errors | 0 |
| Invalid JSON-path groups | 0 |
| Total violations | 0 |
| Proposal SHA-256 | `5a833163978db7ec6239efd750370538d8712c3d1abaacad007e5e3b8eae7879` |
| Source JSONL SHA-256 | `a6b3f1b406c0dc7b18b46ad0662ef3e4554e3bb4d0bfbfb8705ae8c1c5b63454` |

The bounded checker evaluates only the proposal's `type`, `required`, `properties`, and `items` keywords. It is not a general JSON Schema implementation. A zero-violation result proves compatibility with those encoded constraints only. It does not validate enums, formats, additional properties, cardinality, cross-field rules, evidence sufficiency, or semantic label correctness. The proposal remains non-normative.

## 8. Ratification checklist



- [x] Review deep-inventory job log and populate all 11 nested-object child paths and observed field types. Array distributions recorded; normative rules remain open.
- [ ] Approve identifier and version policies.
- [ ] Approve requiredness for each nested property.
- [ ] Approve null semantics separately from missingness.
- [ ] Approve array cardinality, item schemas, ordering and uniqueness.
- [ ] Approve enum vocabulary and definitions.
- [ ] Approve additional-property policy at each object boundary.
- [ ] Approve cross-field invariants and classification semantics.
- [ ] Ratify input/target/metadata partition and exclude potential target-leakage fields from model inputs.
- [x] Generate a non-normative observed-shape JSON Schema proposal; nested requiredness and semantic rules remain unratified.
- [x] Run non-mutating bounded compatibility check over all 1,500 source records; zero violations. This is not full JSON Schema or semantic validation.
- [ ] Add negative fixtures and schema/validator/source digests.

**Decision:** no nested schema constraints are ratified by this matrix. The linked v0.3 JSON Schema is an observed-shape proposal only; it must not be treated as normative or used to claim semantic validity. v0.2 remains unchanged and immutable.
