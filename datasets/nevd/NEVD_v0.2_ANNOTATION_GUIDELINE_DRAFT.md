# NEVD v0.2 Annotation Guideline — Draft for Owner Ratification

**Status:** DRAFT — NOT APPROVED FOR LIVE ANNOTATION  
**Dataset:** NEVD v0.2 immutable archive  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Intended review population:** 500 records in the semantic-profile review queue.

## 1. Purpose

This draft converts the existing human-review protocol into a reviewer-facing decision guide. It is not a substitute for the missing domain definitions of each predicate, evidence source, policy boundary, or reason code. The dataset owner must complete and approve those definitions before reviewers assign labels.

## 2. Permitted decisions

- **VALID:** every required evidence element defined by the approved task contract is present, attributable, internally consistent, and supports the claim under review.
- **INVALID:** affirmative evidence demonstrates a contradiction or a violation of the approved policy/contract at the relevant boundary.
- **INDETERMINATE:** no affirmative contradiction is established, but at least one required evidence element is missing, ambiguous, incomplete, or unverifiable.
- **UNRESOLVED:** reviewer cannot apply the approved guideline because the predicate, policy, evidence source, or rule is undefined or inaccessible. This is a review workflow state, not a dataset class.

Do not force UNRESOLVED into one of the three dataset classes.

## 3. Required owner-supplied definitions

Before approval, populate a version-controlled annex defining:

1. Benchmark task and prediction-time boundary.
2. Each observed `claim.predicate` value and the expected interpretation.
3. Meaning and trusted source of `observation.witness_result` and `observation.boundary`.
4. Authorization boundary, decision semantics, policy applicability, and evidence requirements.
5. Provenance statuses and required chain-of-custody evidence.
6. Dependency verification semantics and contract identity.
7. Change-event semantics, including whether `changed` is target-side or input-side.
8. Null, absent, and concrete-value semantics for every nullable/optional field.
9. Reason-code definitions, allowed class associations, and relationship between `reason_codes` and `evidence_debt`.
10. Evidence sufficiency rules, source hierarchy, and escalation procedure.

No definitions are inferred from field names or frequency distributions in this draft.

## 4. Reviewer procedure

For each assigned record:

1. Verify source archive digest and record reference.
2. Read the approved guideline version and the complete source evidence needed by it.
3. Do not view the original label or other annotator's judgment during independent first-pass review.
4. Evaluate the full claim and evidence chain. An ALLOW decision, positive witness, verified dependency, or COMPLETE provenance status alone is not sufficient to conclude VALID.
5. Select VALID, INVALID, INDETERMINATE, or UNRESOLVED.
6. Select only reason codes defined in the approved annex. Do not invent codes.
7. Record confidence from 1 to 5 using owner-approved anchors; until anchors are approved, confidence is descriptive only.
8. Provide a concise rationale tied to evidence references. Do not include secrets, credentials, or unnecessary personal data.
9. Submit once; corrections must be append-only amendments preserving the prior submission.

## 5. Confidence anchors — proposed

- **1:** very low; key semantics or evidence unavailable.
- **2:** low; material ambiguity remains.
- **3:** moderate; interpretation is plausible but one or more assumptions remain.
- **4:** high; evidence and approved rule align with minor residual uncertainty.
- **5:** very high; all required evidence and approved rule are explicit and consistent.

Owner must ratify these anchors before treating confidence scores as comparable.

## 6. Double annotation and adjudication

- Two qualified reviewers independently annotate each of the 500 queued records.
- Reviewers must not see each other's first-pass submissions or source labels.
- Calculate raw agreement and Cohen's kappa for the three dataset classes before adjudication; report unresolved cases separately and publish class counts and confusion matrix.
- Escalate every disagreement, UNRESOLVED case, and low-confidence case to an independent adjudicator.
- Keep original labels, reviewer submissions, and adjudication outcomes as separate immutable records.
- Report reviewer identities pseudonymously, qualifications/role, conflicts, guideline version, and timestamps.

## 7. Prohibited shortcuts

- Do not infer overall validity from a single positive field.
- Do not equate `claim.expected` with `observation.witness_result` without predicate-specific rules.
- Do not infer a label from `change_event.changed`.
- Do not treat identical `reason_codes` and `evidence_debt` arrays as proof that the concepts are identical.
- Do not interpret null and absent as interchangeable until the owner defines them.
- Do not change the source archive or source labels during annotation.

## 8. Approval record

The owner must record: approver, role, approval timestamp, guideline version/commit, source archive digest, adjudicator, reviewer requirements, acceptance thresholds, and any deviations. Until this section is completed and approved, this draft is not operational guidance and live annotation must not begin.
