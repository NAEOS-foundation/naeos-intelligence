# NEVD v0.2 Field-Role Inventory — Proposal

**Status:** PROPOSAL — NOT RATIFIED  
**Baseline:** immutable NEVD v0.2 archive  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Evidence:** deep inventory and semantic profile recorded in [field contract matrix](./NEVD_v0.3_FIELD_CONTRACT_MATRIX.md) and [semantic profile](./NEVD_v0.2_semantic_profile_report.md).

## 1. Purpose and decision boundary

This inventory proposes a review classification for every one of the 55 observed normalized field paths. It does **not** authorize a model-input feature set, redefine labels, or ratify the v0.3 contract.

Role vocabulary:

- **Candidate input:** factual evidence that may be available before a prediction; still requires task-specific availability, provenance, and leakage review.
- **Target/label:** the outcome or annotation being predicted/evaluated; must not be supplied as a predictor for that same task.
- **Metadata/evaluation-only:** split, provenance, annotation, or bookkeeping information that is not a predictor by default.
- **Unresolved:** owner must decide after defining the benchmark task and prediction-time information boundary.

Default fail-closed rule: unresolved fields are excluded from model inputs until approved. This is a conservative benchmark-design proposal, not a claim that those fields are inherently unusable.

## 2. Field-by-field proposal

| Normalized path | Proposed role | Risk / decision required |
|---|---|---|
| `$.dataset_id` | Metadata/evaluation-only | Dataset identity; assess memorization and cross-dataset generalization. |
| `$.dataset_version` | Metadata/evaluation-only | Version metadata; never use as an accidental class proxy. |
| `$.record_id` | Metadata/evaluation-only | Identifier; exclude from predictors. |
| `$.schema_version` | Metadata/evaluation-only | Schema compatibility metadata; exclude by default. |
| `$.scenario` | Unresolved | Container; role derives from reviewed child fields, not as a flattened feature. |
| `$.evidence` | Unresolved | Container; role derives from reviewed child fields, not as a flattened feature. |
| `$.execution` | Unresolved | Container; role derives from reviewed child fields, not as a flattened feature. |
| `$.environment` | Unresolved | Container; role derives from reviewed child fields, not as a flattened feature. |
| `$.dependency` | Unresolved | Container; role derives from reviewed child fields, not as a flattened feature. |
| `$.authorization` | Unresolved | Container; role derives from reviewed child fields, not as a flattened feature. |
| `$.observation` | Unresolved | Container; role derives from reviewed child fields, not as a flattened feature. |
| `$.claim` | Unresolved | Container includes target-side expected predicate; never pass wholesale to model. |
| `$.change_event` | Unresolved | Container includes high-risk changed flag; never pass wholesale to model. |
| `$.label` | Target/label | Entire label container is target-side annotation; exclude from predictors. |
| `$.metadata` | Metadata/evaluation-only | Entire metadata container is bookkeeping/provenance; exclude by default. |
| `$.scenario.description` | Unresolved | Free text may reveal scenario/label; inspect and redact or exclude pending leakage review. |
| `$.scenario.lineage_id` | Metadata/evaluation-only | Grouping key; use for split isolation, not prediction. |
| `$.scenario.scenario_family` | Unresolved | May be a legitimate task input or encode scenario/label; owner decision. |
| `$.scenario.scenario_id` | Metadata/evaluation-only | Scenario identity; use for grouping and leakage-safe splitting, not prediction. |
| `$.scenario.split` | Metadata/evaluation-only | Evaluation partition; never a model input. |
| `$.evidence.artifact_digest` | Candidate input | Evidence attribute; confirm prediction-time availability and whether digest memorization is possible. |
| `$.evidence.artifact_id` | Metadata/evaluation-only | Identifier; exclude by default. |
| `$.evidence.evidence_id` | Metadata/evaluation-only | Identifier; exclude by default. |
| `$.evidence.provenance` | Candidate input | Provenance evidence; validate semantics, source trust, and availability. |
| `$.evidence.provenance_status` | Candidate input | High-value evidence status; define whether computed before prediction or after adjudication. |
| `$.execution.build_attestation` | Candidate input | Nullable attestation; define null and prediction-time availability. |
| `$.execution.build_identity` | Candidate input | Build evidence; check for target-derived encoding. |
| `$.execution.execution_id` | Metadata/evaluation-only | Execution identifier; exclude by default. |
| `$.execution.test_build_identity` | Candidate input | Test/build evidence; establish independence from label generation. |
| `$.execution.test_identity` | Candidate input | Test identity; check for scenario or target leakage. |
| `$.environment.configuration_digest` | Candidate input | Nullable environment evidence; verify when generated and whether stable across splits. |
| `$.environment.runtime` | Candidate input | Runtime context; validate controlled vocabulary and availability. |
| `$.environment.runtime_version` | Candidate input | Runtime context; assess distribution shift and version memorization. |
| `$.dependency.contract_id` | Candidate input | Contract evidence; ensure it is not a post-label identifier. |
| `$.dependency.declared_version` | Candidate input | Declared dependency evidence; define canonicalization. |
| `$.dependency.resolved_version` | Candidate input | Nullable resolved evidence; define missingness and provenance. |
| `$.dependency.verified` | Candidate input | Verification signal; establish whether this is a predictor or adjudication result. |
| `$.authorization.authorization_evidence` | Candidate input | Authorization evidence; distinguish raw evidence from final adjudication. |
| `$.authorization.decision` | Unresolved | ALLOW/DENY may be a legitimate input or a downstream policy result; define task boundary. |
| `$.authorization.policy_id` | Metadata/evaluation-only | Policy identifier; assess policy memorization, generally exclude. |
| `$.authorization.policy_version` | Metadata/evaluation-only | Policy version; may be stratification metadata, not predictor by default. |
| `$.observation.boundary` | Candidate input | Observation context; define canonical boundary vocabulary. |
| `$.observation.observation_complete` | Candidate input | Completeness evidence; verify computed before label assignment. |
| `$.observation.witness_result` | Candidate input | Observation result; verify predicate semantics and avoid using post-adjudication values. |
| `$.claim.expected` | Target/label-side — EXCLUDE | High-risk direct class proxy: observed true for all VALID, false for all INVALID, null/absent for all INDETERMINATE. Do not expose as input for the same prediction task. |
| `$.claim.predicate` | Unresolved | Predicate text may define the task or disclose expected outcome; requires task-specific review. |
| `$.change_event.change_type` | Unresolved | Nullable event category; determine whether known at prediction time and whether label-derived. |
| `$.change_event.changed` | Target/label-side — EXCLUDE PENDING REVIEW | High-risk direct proxy: false for all VALID and true for all INVALID in this sample. Exclude from inputs unless a distinct task-specific protocol justifies it. |
| `$.label.evidence_debt` | Target/label | Annotation/target-side reason array; exclude from predictors for same task. |
| `$.label.reason_codes` | Target/label | Annotation/target-side reason array; exclude from predictors for same task. |
| `$.label.validity` | Target/label | Primary class label; never a predictor for its own prediction. |
| `$.metadata.annotation_status` | Metadata/evaluation-only | Annotation workflow state; assess post-label leakage. |
| `$.metadata.generator_version` | Metadata/evaluation-only | Data-generation provenance; exclude by default. |
| `$.metadata.human_review_status` | Metadata/evaluation-only | Review outcome/status; post-label information must not leak into inputs. |
| `$.metadata.origin` | Metadata/evaluation-only | Record origin/provenance; assess source-specific shortcut risk. |

## 3. Explicit leakage controls

The semantic profile found exact class-aligned distributions for `claim.expected` and `change_event.changed`. These are **potential direct target proxies**, not proof of leakage in every possible task. For the task of predicting `label.validity`, this proposal excludes both from model inputs pending explicit owner ratification.

Also exclude by default:

- `label.validity`, `label.reason_codes`, and `label.evidence_debt` from predictors of those same annotations.
- `scenario.split`, `scenario.lineage_id`, `scenario.scenario_id`, and record/evidence/execution identifiers from predictors.
- Annotation and human-review status fields that may be populated after the target is known.

A field is eligible as an input only if its value is available at the declared prediction timestamp, has documented provenance, is not derived from the target/adjudication, and passes a leakage test on the intended split design.

## 4. Required owner decisions

1. State the benchmark task and prediction timestamp.
2. Ratify a complete input/target/metadata partition for all 55 paths.
3. Define whether each input is available before prediction and how missing values are represented.
4. Confirm lineage-aware split isolation and prohibit split/identifier shortcuts.
5. Run ablation and leakage tests with all excluded fields removed.
6. Record owner, decision date, rationale, protocol version, and approval evidence.

**Decision:** this is an unratified proposal. Until the owner approves the partition, the safe model-input set is **none**. No source records or labels were modified.
