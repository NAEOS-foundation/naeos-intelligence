# NEVD v0.3 — P0.4 Source Owner Evidence Request Pack

**Status:** PREPARED — DISPATCH BLOCKED; ALL 12 OWNERS NOT IDENTIFIED  
**Date:** 2026-12-22  
**Scope:** 12 explicitly enumerated Tier A candidate fields; one-count discrepancy in P0.2 is unresolved  
**Task target:** `label.validity` — VALID / INVALID / INDETERMINATE  
**Current disposition:** exactly 12 Tier A paths are enumerated in the corrected P0.2 register; all remain HOLD and `OWNER_NOT_IDENTIFIED`; 0 approved model inputs. See `NEVD_v0.3_P0_4_1_SOURCE_OWNER_DISCOVERY.md`.

## 1. Purpose and dispatch rule

This pack converts the P0.3 evidence gaps into precise requests for the 12 Tier A paths explicitly listed in the P0.2 field register. The corrected P0.2 register contains 12 Tier A paths, 8 Tier B paths, and 3 Tier C paths (23 nested HOLD leaves total). The former Tier A count of 13 was a documentation counting error; there is no missing thirteenth path.

This pack is prepared but MUST NOT be dispatched yet. P0.4.1 repository owner discovery found no accountable source owner for any of the 12 paths. Dispatch each request only after the actual source owner and authority are established from an authoritative dataset-generation pipeline, source manifest, or source-system ownership registry. Do not infer ownership from a field name, repository path, job title, GitHub repository ownership, or general familiarity with NAEOS. Until verified, all 12 requests remain `OWNER_NOT_IDENTIFIED`.

This is an evidence-acquisition request, not a feature approval, dataset amendment, production change, or authorization to create provenance retrospectively. Do not ask an owner to invent missing timestamps or reconstruct unsupported clock claims.

## 2. Evidence packet requirements

For each field, the owner should provide the following, or explicitly mark it unavailable:

| ID | Required item | Acceptance condition |
|---|---|---|
| E01 | Field semantics | Exact meaning, type, allowed values, cardinality, null/absent/empty semantics |
| E02 | Accountable producer | Named system/component, accountable team/role, immutable producer version |
| E03 | Source of truth | Stable access-controlled reference to exact source record, artifact, event, or registry entry |
| E04 | Value binding | Demonstration that the source produced the exact value in the NEVD record; include digest method where applicable |
| E05 | Derivation lineage | Transformations, parser/resolver versions, source commit/build, and intermediate artifacts |
| E06 | Temporal assertions | Separate event, availability, and capture times where applicable; do not conflate them |
| E07 | Clock evidence | Clock/source ID, synchronization mechanism/state, measured offset and uncertainty bound with units, measurement time, retained evidence reference; collector identity for capture |
| E08 | Cutoff relationship | Evidence sufficient to classify availability under the ratified interval rule; equality and uncertainty overlap remain blocked |
| E09 | Label independence | Evidence the value was not generated or modified by label assignment, adjudication, post-decision verification, or downstream outcome |
| E10 | Retention/access | Evidence reference remains access-controlled and retained under an identified policy; do not expose credentials or secret values |
| E11 | Known limitations | Missing records, clock gaps, conflicting sources, backfills, mutable artifacts, or other uncertainty stated explicitly |

An owner may submit partial evidence. Missing items must remain explicitly missing; a partial packet does not qualify a field.

## 3. Candidate-specific requests

Each candidate below requires E01–E11 plus the additional field-specific evidence stated.

### A. Evidence and provenance

| Field | Additional owner request |
|---|---|
| `evidence.artifact_digest` | Identify the exact artifact and immutable storage/version reference; state digest algorithm and byte scope; show the digest was computed by the claimed producer; identify artifact creation and first-availability evidence. Include checks for artifact reuse across records and splits. |
| `evidence.provenance` | Provide the provenance schema and complete source-to-record derivation chain, including transformations and producer versions. Distinguish source assertions from descriptive summaries. |
| `execution.build_attestation` | Provide the attestation statement/predicate, issuer identity, trust-root and verification procedure, subject binding, signature status, and issued/available times. Explain whether the attestation is created before or after the target decision. |

### B. Execution identity

| Field | Additional owner request |
|---|---|
| `execution.build_identity` | Identify the build service and immutable build/run ID; provide the event record and source commit/artifact binding. Explain whether the identity is assigned before the prediction cutoff. |
| `execution.test_build_identity` | Identify the test pipeline and immutable test-build record; provide build-to-test lineage and establish whether the identifier is available before any test result or adjudication outcome. |
| `execution.test_identity` | Define exactly what is identified (test definition, suite, run, or other entity); provide registry/producer and identifier lifecycle. Explain whether the value encodes test outcome, scenario, class, or evaluation split. |

### C. Environment

| Field | Additional owner request |
|---|---|
| `environment.configuration_digest` | Provide the exact configuration snapshot, canonicalization/digest rules, producer/version, and immutable snapshot reference. Identify whether the configuration is a scenario/template fingerprint or was assembled after execution. |
| `environment.runtime` | Provide the controlled vocabulary and runtime detection source, collection point, producer version, and whether runtime is known before the decision boundary. Explain any mapping from scenario or label. |
| `environment.runtime_version` | Provide the exact version source, parser/detector version, collection stage, immutable build/runtime record, and proof that the value was available before cutoff. |

### D. Dependency

| Field | Additional owner request |
|---|---|
| `dependency.contract_id` | Identify the contract registry, immutable contract record, ID assignment semantics, and whether the identifier is stable across classes/splits or encodes scenario/outcome. |
| `dependency.declared_version` | Provide the original manifest/lockfile input and source commit/event; identify parser/version and prove it reflects the declared input rather than a post-execution resolution. |
| `dependency.resolved_version` | Provide resolver identity/version, resolution event/log, exact lockfile or registry response, and first-availability evidence. Distinguish deterministic pre-decision resolution from post-run verification. |

## 4. Owner response template

Copy and complete one response per candidate field. Use `UNKNOWN` or `NOT_AVAILABLE` rather than guessing.

```text
NEVD P0.4 — SOURCE OWNER RESPONSE

Candidate field:
Accountable owner/team:
Source system/component:
Producer version/build:
Field definition:
Type / vocabulary / cardinality:
Null / absent / empty semantics:

Exact source-of-truth reference:
Exact source record/artifact/event identifier:
How the source value maps to the NEVD value:
Digest algorithm and scope (if applicable):
Transformation / parser / resolver lineage:

event_time_utc:
available_at_utc:
captured_at_utc:
Clock/source ID:
Synchronization state and mechanism:
Measured offset:
Uncertainty/error bound and unit:
Clock evidence reference:
Collector identity (if applicable):

Evidence that the value predates the prediction cutoff:
Evidence that it is independent of label/adjudication/post-outcome:
Known conflicts, backfills, mutability, or limitations:

Evidence references (access-controlled; no secrets):
Retention/access policy:
Unavailable items and reason:
Owner attestation date:
```

Do not place credentials, access tokens, private keys, or unrestricted personal data in the response or repository. Supply stable access-controlled evidence references and arrange access through the approved channel.

## 5. Intake and disposition workflow

1. Identify and verify the actual accountable source owner using authoritative source-system evidence; repository maintainer status alone is not sufficient.
2. Only after owner identity and authority are verified, register each field request with a unique request ID and record dispatch date, recipient role/team, response status, and follow-up owner in a controlled tracker.
3. Preserve received evidence without editing the source artifact; compute and record a SHA-256 digest for each retained evidence file where policy permits.
4. Review semantic contract and producer/source binding first. Reject unsupported or retrospective assertions.
5. Review event/availability/capture timestamps and clock evidence against the ratified trusted-clock and cutoff policies.
6. Verify source-value binding and derivation lineage independently.
7. Test label independence and feature leakage, including value, missingness, identifier, scenario/template, artifact reuse, split, and temporal leakage.
8. Record a field-specific decision in a versioned feature contract. A source owner's attestation is evidence, not automatic approval.
9. Promote only after all gates pass and the dataset owner explicitly approves the exact field for the exact prediction boundary.

Allowed intake states:

- `NOT_DISPATCHED`
- `OWNER_NOT_IDENTIFIED`
- `DISPATCHED`
- `PARTIAL_RESPONSE`
- `EVIDENCE_RECEIVED`
- `EVIDENCE_CONFLICTING`
- `NOT_AVAILABLE`
- `REVIEW_REQUIRED`
- `REJECTED`
- `QUALIFIED_PENDING_OWNER_APPROVAL`
- `APPROVED`

No state in this intake workflow overrides the manifest status vocabulary or cutoff classification. `APPROVED` here requires a separate explicit feature-contract ratification; it must not be assigned merely because a response was received.

## 6. Decision rules and stop conditions

- Missing source, missing exact value binding, unverifiable producer, or missing availability proof => HOLD.
- Conflicting or mutable source without immutable history => HOLD.
- Point estimate exactly equal to cutoff => `CUTOFF_EQUALITY_UNRESOLVED`; HOLD.
- Uncertainty interval overlapping cutoff => `CUTOFF_OVERLAP`; HOLD.
- Missing/indefensible clock or provenance => `UNVERIFIED`; HOLD.
- Evidence indicating post-decision, label-derived, adjudication-derived, or outcome-derived value => REJECT as a model input for this task.
- Evidence of identifier/scenario/template/class encoding => HOLD pending leakage review; reject if it creates target leakage or non-generalizable shortcut.
- No retrospective timestamp fabrication or silent correction is permitted.

## 7. Current request register — 12 identified paths

| Candidate | Request ID | Owner | Dispatch status | Evidence status |
|---|---|---|---|---|
| `evidence.artifact_digest` | P0.4-01 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `evidence.provenance` | P0.4-02 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `execution.build_attestation` | P0.4-03 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `execution.build_identity` | P0.4-04 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `execution.test_build_identity` | P0.4-05 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `execution.test_identity` | P0.4-06 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `environment.configuration_digest` | P0.4-07 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `environment.runtime` | P0.4-08 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `environment.runtime_version` | P0.4-09 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `dependency.contract_id` | P0.4-10 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `dependency.declared_version` | P0.4-11 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |
| `dependency.resolved_version` | P0.4-12 | Unassigned | NOT_DISPATCHED | NOT_AVAILABLE |

**Unresolved source-register defect:** P0.2 summary states Tier A = 13, while its detailed table and the request register above enumerate exactly 12 Tier A paths. The 12 paths are separately listed; none has been combined or dropped. The thirteenth path is unidentified in the source document. Do not create a request for an assumed field. Reconcile the original normalized 55-path inventory and P0.2 tier assignments, then issue a versioned correction/addendum identifying the missing path or correcting the count. Until reconciliation, P0.4 dispatch scope is 12 known paths and one unresolved inventory discrepancy.

## 8. Current governance boundary

- All 13 Tier A candidates remain HOLD until actual evidence is received and reviewed.
- Tier B and Tier C remain HOLD.
- Approved model inputs: 0.
- No model-input projection, training, or benchmark scoring is authorized.
- Dispatch is not yet ready for all claimed Tier A candidates: reconcile the 13-versus-12 discrepancy before declaring P0.4 complete.
- NEVD v0.2 archive, records, labels, and split assignments remain unchanged.
- No operational manifest entries or timestamps are created by this request pack.
- PR #93 remains draft/open and unmerged.


## 7. Current dispatch gate

P0.4.1 (`NEVD_v0.3_P0_4_1_SOURCE_OWNER_DISCOVERY.md`) records the bounded repository search and its result: 12/12 `OWNER_NOT_IDENTIFIED`, 0 dispatched. The request pack is a prepared template, not authorization to contact guessed recipients. No external person or system has been contacted.
