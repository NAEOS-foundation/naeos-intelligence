# NEVD v0.2 Human Annotation and Adjudication Protocol — Proposal

**Status:** PROPOSAL — NOT RATIFIED  
**Source baseline:** immutable NEVD v0.2 archive  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Review population:** 500 records in the semantic-profile review queue  
**Queue evidence:** [workflow #50835944796](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50835944796), artifact [17452229548](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50835944796/artifacts/17452229548).

## 1. Objective and non-mutation rule

Obtain independent, evidence-based judgments for the 500 records flagged by the read-only semantic profile. The queue is a review population, **not** a set of proven mislabels.

Annotators must not edit source JSONL, source labels, or the immutable archive. Findings are stored separately as annotation records. Any proposed correction requires a separate owner-approved dataset version, change log, and new digests.

## 2. Preconditions

Before annotation begins, the dataset owner must approve:

- a versioned annotation guideline defining VALID, INVALID, and INDETERMINATE;
- the semantics of each `claim.predicate`, witness, authorization, provenance, dependency, and change-event field;
- null versus absent versus concrete-value semantics;
- the evidence sufficiency threshold and acceptable evidence sources;
- reviewer independence and conflict-of-interest handling;
- the adjudicator and escalation path.

Do not ask annotators to infer missing semantics from field names. If the guideline cannot resolve a case, annotators must select **UNRESOLVED / guideline gap**, not guess.

## 3. Review design

Recommended minimum design:

1. Double-annotate all 500 queued records independently (two annotators per record).
2. Hide the existing `label.validity`, `label.reason_codes`, and `label.evidence_debt` from annotators during first-pass judgment where operationally possible.
3. Provide each annotator the source evidence required by the approved guideline, not merely aggregate profile output.
4. Preserve record order/randomization separately per annotator; do not expose the other annotator's answers.
5. After independent submission, calculate agreement before adjudication.
6. Route every disagreement, unresolved case, low-confidence case, and guideline-gap case to a designated adjudicator.
7. Keep the original label and both annotations immutable; adjudication creates a separate outcome record.

If two qualified independent annotators are not available, report that limitation and do not describe the result as independent double annotation.

## 4. Annotation record template

One row per annotator per record:

| Field | Meaning |
|---|---|
| `record_id` | Stable source record reference; access-controlled. |
| `source_archive_sha256` | Exact immutable source archive digest. |
| `source_line_number` | Queue reference to the source JSONL line. |
| `annotator_id` | Pseudonymous reviewer identifier. |
| `guideline_version` | Exact approved guideline version. |
| `assigned_label` | VALID, INVALID, INDETERMINATE, or UNRESOLVED. |
| `reason_codes` | Zero or more guideline-defined reason codes. |
| `confidence` | Integer 1–5, with anchors defined in the guideline. |
| `rationale` | Concise evidence-linked explanation; no unsupported inference. |
| `evidence_refs` | Source evidence identifiers/locations supporting the judgment. |
| `adjudication_status` | PENDING, AGREEMENT, DISAGREEMENT, or ESCALATED. |
| `adjudicated_label` | Separate final value; null until adjudication. |
| `adjudicator_id` | Pseudonymous adjudicator identifier. |
| `adjudication_rationale` | Evidence-linked resolution or unresolved reason. |
| `review_timestamp` | UTC timestamp of submission. |

The annotation store must preserve append-only history and access control. Do not put credentials, personal data, or unrestricted free-text source contents into CI logs.

## 5. Decision rubric

- **VALID:** all required evidence is present, attributable, internally consistent, and satisfies the approved predicate and policy contract.
- **INVALID:** affirmative contradiction or a demonstrated policy/contract violation is supported by evidence.
- **INDETERMINATE:** no affirmative contradiction is established, but required evidence is missing, ambiguous, incomplete, or unverifiable.
- **UNRESOLVED / guideline gap:** the approved guideline does not define the case or required source evidence is inaccessible. This is a workflow state, not a fourth dataset class.

An ALLOW decision, verified dependency, positive witness, or COMPLETE provenance field alone does not establish overall VALID. Review the complete predicate and evidence chain.

## 6. Agreement and adjudication reporting

Report at minimum:

- number of records assigned and completed;
- number double-annotated;
- class distribution per annotator;
- raw percent agreement;
- Cohen's kappa for two annotators on the three agreed classes, with class counts and caveats;
- per-class confusion matrix;
- disagreement count and categories;
- unresolved/guideline-gap count;
- adjudicated outcomes and rationale categories;
- reviewer exclusions or conflicts;
- guideline version and source archive digest.

Do not rely on a single agreement statistic where class prevalence or label imbalance makes it misleading. Preserve raw agreement and confusion matrix alongside kappa. No acceptance threshold is set here; the owner must ratify it before annotation starts.

## 7. Priority strata from the existing profile

Prioritize review coverage across these overlapping signals; they are not mutually exclusive and counts must not be summed:

1. 400 INVALID records with `claim.expected=false` and `observation.witness_result=true`.
2. 450 INVALID records with authorization evidence=true and decision=ALLOW.
3. 450 INDETERMINATE records with witness_result=true.
4. 500 records where reason_codes and evidence_debt have identical sets.
5. Null/absent values in claim expectation and the other observed evidence fields.

Double-annotate the full 500-record queue rather than drawing a smaller sample if resources permit. If a sample is necessary, use a documented stratified design with deterministic seed, record inclusion probabilities, and explicit limitations; do not claim all 500 were adjudicated.

## 8. Release gate and prohibited claims

Gate B (semantic adjudication) and Gate D (human review) remain OPEN until the approved protocol is executed and its results are reviewed. Gate E (benchmark suitability) remains OPEN until feature/target partition, leakage analysis, split validation, and human-review evidence are accepted.

This protocol does not approve labels, correct records, certify inter-annotator reliability, or authorize a benchmark release. v0.2 remains unchanged and immutable.
