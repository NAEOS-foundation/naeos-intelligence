# NEVD v0.3 Field-Level Prediction-Time Audit — 55-Path Register

**Status:** Audit register under owner-ratified temporary policy; not a feature allowlist.  
**Task:** Predict `label.validity` (VALID / INVALID / INDETERMINATE).  
**Source baseline:** NEVD v0.2 archive SHA-256 `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`.  
**Policy:** `NEVD_v0.3_PREDICTION_TIME_BOUNDARY_RATIFICATION.md`.  
**Inventory basis:** 55 normalized paths (15 top-level envelope/container paths + 40 nested leaf paths).

## 1. Decision semantics

The temporary policy is ratified, but field-level feature approval is not. Therefore this register assigns a conservative audit disposition:

- **EXCLUDE — target/proxy:** must not be a predictor for this target.
- **EXCLUDE — metadata/identifier:** retained for lineage, grouping, or evaluation only.
- **HOLD — container:** do not flatten or pass the parent object wholesale; review children individually.
- **HOLD — candidate:** potentially relevant evidence, but not approved until timestamp, provenance, semantics, and leakage checks pass.
- **HOLD — high risk:** potentially a downstream decision/result or target-correlated observation; excluded from the initial feature set pending task-specific evidence.

No field is approved as a model input in this register. A HOLD disposition is not permission to use the field.

## 2. Top-level paths (15)

| Path | Audit disposition | Reason / required next evidence |
|---|---|---|
| `$.dataset_id` | EXCLUDE — metadata | Dataset identity; preserve for lineage, not prediction. |
| `$.dataset_version` | EXCLUDE — metadata | Version can encode collection artifacts; preserve outside features. |
| `$.record_id` | EXCLUDE — identifier | Identity/memorization shortcut risk. |
| `$.schema_version` | EXCLUDE — metadata | Protocol compatibility metadata; not a predictor by default. |
| `$.scenario` | HOLD — container | Inspect child fields for scenario, template, lineage, and split leakage. |
| `$.evidence` | HOLD — container | Candidate evidence only after per-artifact time/provenance review. |
| `$.execution` | HOLD — container | Separate pre-boundary execution facts from post-decision results. |
| `$.environment` | HOLD — container | Review configuration capture time and environment shortcut risk. |
| `$.dependency` | HOLD — container | Verify dependency facts existed at prediction boundary. |
| `$.authorization` | HOLD — container | Separate pre-decision authorization context from downstream decisions/audit conclusions. |
| `$.observation` | HOLD — high risk container | Observations may be the outcome under evaluation; temporal and predicate semantics required. |
| `$.claim` | HOLD — high risk container | Contains prohibited `claim.expected`; review predicate semantics separately. |
| `$.change_event` | HOLD — high risk container | Contains prohibited `change_event.changed`; possible post-event outcome. |
| `$.label` | EXCLUDE — target/label | All label-side values are excluded from predictors of `label.validity`. |
| `$.metadata` | EXCLUDE — metadata | Annotation/review/generator provenance; not predictive input. |

## 3. Nested paths (40)

| Path | Audit disposition | Evidence needed before any reconsideration |
|---|---|---|
| `$.scenario.description` | HOLD — high risk | Free text review for embedded expected outcome, label clues, and template leakage; establish creation timestamp. |
| `$.scenario.lineage_id` | EXCLUDE — identifier | Grouping/split isolation only; never a feature. |
| `$.scenario.scenario_family` | HOLD — high risk | Determine whether family taxonomy is known at prediction time and whether it encodes label or scenario template. |
| `$.scenario.scenario_id` | EXCLUDE — identifier | Grouping/split isolation only; never a feature. |
| `$.scenario.split` | EXCLUDE — evaluation metadata | Split assignment must never be model input. |
| `$.evidence.artifact_digest` | HOLD — candidate | Prove digest exists at boundary; assess artifact memorization, cross-split reuse, and target-derived digest generation. |
| `$.evidence.artifact_id` | EXCLUDE — identifier | Evidence identifier; keep for traceability only. |
| `$.evidence.evidence_id` | EXCLUDE — identifier | Evidence identifier; keep for traceability only. |
| `$.evidence.provenance` | HOLD — candidate | Define provenance semantics, source authority, event time, and whether post-hoc adjudication populates it. |
| `$.evidence.provenance_status` | HOLD — high risk | Establish whether status is raw pre-boundary evidence or a post-hoc verification/adjudication result. |
| `$.execution.build_attestation` | HOLD — candidate | Define attestation issuer, timestamp, verification process, null semantics, and independence from label assignment. |
| `$.execution.build_identity` | HOLD — candidate | Prove it is captured before prediction and not derived from label adjudication. |
| `$.execution.execution_id` | EXCLUDE — identifier | Execution identifier; traceability only. |
| `$.execution.test_build_identity` | HOLD — candidate | Prove pre-boundary availability and no label-generation shortcut. |
| `$.execution.test_identity` | HOLD — candidate | Define test identity semantics; inspect scenario/template and split correlation. |
| `$.environment.configuration_digest` | HOLD — candidate | Establish capture time, null semantics, stable canonicalization, and cross-split reuse. |
| `$.environment.runtime` | HOLD — candidate | Define controlled vocabulary and prove it is context available before prediction. |
| `$.environment.runtime_version` | HOLD — candidate | Establish capture time; test version/collection shortcut and distribution-shift sensitivity. |
| `$.dependency.contract_id` | HOLD — candidate | Define contract identity and prove it is not generated after verification/adjudication. |
| `$.dependency.declared_version` | HOLD — candidate | Define canonical version semantics and capture time. |
| `$.dependency.resolved_version` | HOLD — candidate | Prove resolution occurred by boundary; define null/absent meaning. |
| `$.dependency.verified` | HOLD — high risk | Determine whether this is a pre-boundary verification fact or downstream evaluator result; define verifier and timestamp. |
| `$.authorization.authorization_evidence` | HOLD — high risk | Define what evidence the boolean summarizes, who sets it, and whether it is available before label decision. |
| `$.authorization.decision` | HOLD — high risk | ALLOW/DENY may be an upstream policy decision or downstream result; specify decision boundary and actor. |
| `$.authorization.policy_id` | EXCLUDE — metadata | Policy identifier; preserve for traceability/stratification, not prediction by default. |
| `$.authorization.policy_version` | EXCLUDE — metadata | Policy version; preserve for lineage and shift analysis, not prediction by default. |
| `$.observation.boundary` | HOLD — high risk | Define boundary vocabulary and whether it denotes the measurement point or a post-hoc evaluation boundary. |
| `$.observation.observation_complete` | HOLD — high risk | Establish when completeness is assessed and whether it is computed by the adjudicator. |
| `$.observation.witness_result` | HOLD — high risk | Define witness predicate, observation time, and whether the result is the outcome being judged. |
| `$.claim.expected` | EXCLUDE — direct target proxy | Observed distribution exactly aligns with VALID=true, INVALID=false, INDETERMINATE=null/absent. Prohibited for this task. |
| `$.claim.predicate` | HOLD — high risk | Define whether predicate is task specification or reveals expected outcome; inspect text and provenance. |
| `$.change_event.change_type` | HOLD — high risk | Establish event time and whether event classification is post-decision or outcome-derived. |
| `$.change_event.changed` | EXCLUDE — potential direct target proxy | Observed false for all VALID and true for all INVALID. Prohibited for initial inputs. |
| `$.label.evidence_debt` | EXCLUDE — label-side | Annotation-derived reason/debt; target-side only. |
| `$.label.reason_codes` | EXCLUDE — label-side | Annotation-derived reasons; target-side only. |
| `$.label.validity` | EXCLUDE — target | Benchmark target; never predictor of itself. |
| `$.metadata.annotation_status` | EXCLUDE — metadata | Annotation workflow state may be post-label. |
| `$.metadata.generator_version` | EXCLUDE — metadata | Generator provenance; shortcut/memorization risk. |
| `$.metadata.human_review_status` | EXCLUDE — metadata | Review outcome/status is post-label or post-adjudication information. |
| `$.metadata.origin` | EXCLUDE — metadata | Source origin may encode collection or label shortcuts; lineage only pending separate protocol. |

## 4. Cross-field risk findings

1. **Direct proxy:** `claim.expected` mirrors the three target classes in the observed sample. It is prohibited as an input for this task.
2. **Strong proxy:** `change_event.changed` perfectly separates VALID and INVALID in the observed sample; INDETERMINATE is mixed. It is prohibited from initial inputs.
3. **Outcome ambiguity:** `observation.witness_result`, `observation.observation_complete`, `dependency.verified`, `authorization.decision`, and `evidence.provenance_status` have positive-looking values in many INVALID/INDETERMINATE records. They cannot be treated as ground-truth validity by themselves; their temporal and semantic role must be established.
4. **Identifier leakage:** record, scenario, lineage, evidence, and execution identifiers are excluded from model features and retained only for audit/split controls.
5. **Free-text leakage:** `scenario.description` and `claim.predicate` require text review before any use.
6. **Post-label metadata:** annotation and human-review status are excluded.

These are risk classifications based on the observed inventory and semantic profile, not findings that every candidate is already leaked or invalid.

## 5. Mandatory evidence to promote a HOLD field

A field can be reconsidered only with all of the following recorded:

- authoritative semantic definition and accountable owner;
- source-of-truth and provenance chain;
- event timestamp and proof it is available at the prediction boundary;
- proof it is not derived from `label.validity`, `claim.expected`, `change_event.changed`, adjudication, or post-outcome state;
- explicit absent/null/value semantics;
- controlled type, cardinality, vocabulary, and invariants;
- leakage tests including exact-value, null/absent, scenario/template, identifier, source-lineage, and split leakage;
- written owner approval tied to a versioned task contract.

No single correlation test or current sample distribution is sufficient to approve a feature.

## 6. Gate status

- 55/55 observed normalized paths represented in this register.
- 0/55 fields approved as model inputs.
- Target and direct-proxy exclusions are explicit.
- Candidate/ambiguous fields remain blocked pending temporal provenance and semantic review.
- 11 nested object schemas remain under-specified; this register does not define normative JSON Schema constraints.
- Independent annotation/adjudication remains outstanding.
- No source record, label, archive byte, or split assignment was modified.

**Decision:** this register operationalizes the temporary audit policy only. It does not establish benchmark readiness, authorize training, or approve a feature allowlist.
