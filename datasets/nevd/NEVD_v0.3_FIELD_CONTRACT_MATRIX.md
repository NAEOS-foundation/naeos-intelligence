# NEVD v0.3 Field Contract Matrix — Working Draft

**Status:** WORKING DRAFT — NOT RATIFIED  
**Baseline:** NEVD v0.2 immutable archive  
**Source archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Deep inventory evidence:** [Run #50833369929](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50833369929)  
**Schema design notes:** [NEVD_v0.3_SCHEMA_PROPOSAL_NOTES.md](./NEVD_v0.3_SCHEMA_PROPOSAL_NOTES.md)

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

The recursive audit identified 11 nested object containers with no nested `properties` in the packaged v0.2 schema. Complete the following for every observed child path before writing its schema:

| Parent object | Inventory-derived child paths | Required? | Nullable? | Type/cardinality | Vocabulary/format | Semantic invariant | Owner decision |
|---|---|---|---|---|---|---|---|
| `scenario` | Pending artifact review | TBD | TBD | TBD | TBD | Scenario identity and split lineage | Open |
| `evidence` | Pending artifact review | TBD | TBD | TBD | TBD | Witness supports or contradicts claim | Open |
| `execution` | Pending artifact review | TBD | TBD | TBD | TBD | Execution result must be attributable | Open |
| `environment` | Pending artifact review | TBD | TBD | TBD | TBD | Expected/observed environment comparison | Open |
| `dependency` | Pending artifact review | TBD | TBD | TBD | TBD | Dependency identity and contract match | Open |
| `authorization` | Pending artifact review | TBD | TBD | TBD | TBD | Policy decision is distinct from agent intent | Open |
| `observation` | Pending artifact review | TBD | TBD | TBD | TBD | Observation must represent what actually happened | Open |
| `claim` | Pending artifact review | TBD | TBD | TBD | TBD | `expected` is intended truth condition, not assigned label | Open |
| `change_event` | Pending artifact review | TBD | TBD | TBD | TBD | Change impact and provenance ordering | Open |
| `label` | Pending artifact review | TBD | TBD | TBD | TBD | Classification precedence and reason-code consistency | Open |
| `metadata` | Pending artifact review | TBD | TBD | TBD | TBD | Dataset provenance and generator metadata | Open |

**Important:** "Pending artifact review" is deliberate. The CI artifact is the authoritative detailed source; this working matrix does not fabricate child paths or frequencies.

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

No array `items` schema is approved by this document.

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

## 7. Ratification checklist

- [ ] Review detailed deep-inventory artifact and populate all child paths and distributions.
- [ ] Approve identifier and version policies.
- [ ] Approve requiredness for each nested property.
- [ ] Approve null semantics separately from missingness.
- [ ] Approve array cardinality, item schemas, ordering and uniqueness.
- [ ] Approve enum vocabulary and definitions.
- [ ] Approve additional-property policy at each object boundary.
- [ ] Approve cross-field invariants and classification semantics.
- [ ] Generate candidate JSON Schema with explicit proposal status.
- [ ] Validate all 1,500 source records without mutation and publish failures by JSON path.
- [ ] Add negative fixtures and schema/validator/source digests.

**Decision:** no schema constraints are ratified by this matrix. v0.2 remains unchanged and immutable.
