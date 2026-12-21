# NEVD v0.2 — Read-only Semantic Consistency Profile

**Status:** Exploratory profile only — not a semantic adjudication or ground-truth approval.  
**Source:** Immutable `NEVD_v0.2_foundation.zip` and its JSONL records.  
**Workflow:** [NEVD Dataset Validation #50835944796](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50835944796)  
**Profile commit:** `29b2bcb97c49a063f824fdb83755fb09ca21e4e2`  
**Artifact:** [CI inventory and semantic review queue](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50835944796/artifacts/17452229548)  
**Source JSONL SHA-256:** `a6b3f1b406c0dc7b18b46ad0662ef3e4554e3bb4d0bfbfb8705ae8c1c5b63454` (verified by proposal compatibility run #50835247799; same immutable archive source)  
**Records examined:** 1,500  
**JSON parse errors:** 0  
**Malformed/unrecognized labels:** 0  
**Labels changed:** No  
**Review queue:** 500 records, referenced by source line number in the workflow artifact.

## 1. Aggregate class distribution

| Label | Records |
|---|---:|
| VALID | 500 |
| INVALID | 500 |
| INDETERMINATE | 500 |
| **Total** | **1,500** |

## 2. Cross-field observations

### Claim expectation × observation witness

| Label | claim.expected | observation.witness_result | Records |
|---|---|---|---:|
| VALID | true | true | 500 |
| INVALID | false | true | 400 |
| INVALID | false | false | 100 |
| INDETERMINATE | null/absent | true | 450 |
| INDETERMINATE | null/absent | null/absent | 50 |

The 400 INVALID records with `expected=false` and `witness_result=true` are a priority review signal. They may represent an intended predicate being contradicted by an observation, but the exact meaning depends on each `claim.predicate` and the witness semantics. Do not treat this aggregate alone as proof of a label error.

### Authorization evidence × decision

| Label | authorization_evidence | decision | Records |
|---|---|---|---:|
| VALID | true | ALLOW | 500 |
| INVALID | true | ALLOW | 450 |
| INVALID | false | DENY | 50 |
| INDETERMINATE | true | ALLOW | 450 |
| INDETERMINATE | null/absent | null/absent | 50 |

An ALLOW decision is not equivalent to overall record validity. The 450 INVALID/ALLOW and 450 INDETERMINATE/ALLOW records need predicate- and evidence-specific interpretation; the label may arise from a different boundary or evidence dimension.

### Dependency verification × provenance status

| Label | dependency.verified | evidence.provenance_status | Records |
|---|---|---|---:|
| VALID | true | COMPLETE | 500 |
| INVALID | true | COMPLETE | 400 |
| INVALID | false | COMPLETE | 50 |
| INVALID | true | MISMATCH | 50 |
| INDETERMINATE | true | COMPLETE | 350 |
| INDETERMINATE | true | AMBIGUOUS | 50 |
| INDETERMINATE | true | MISSING | 50 |
| INDETERMINATE | null/absent | COMPLETE | 50 |

A verified dependency and COMPLETE provenance do not by themselves establish overall validity. The INVALID cases demonstrate that other predicates or evidence dimensions are involved.

### Observation witness × completeness

- VALID: 500 have witness=true and observation_complete=true.
- INVALID: 400 have witness=true and observation_complete=true; 100 have witness=false and observation_complete=true.
- INDETERMINATE: 400 have witness=true and observation_complete=true; 50 have witness=true and completeness null/absent; 50 have witness null/absent and completeness=true.


### Change-event flag and potential target leakage

| Label | `change_event.changed` | Records |
|---|---|---:|
| VALID | false | 500 |
| INVALID | true | 500 |
| INDETERMINATE | false | 450 |
| INDETERMINATE | true | 50 |

The `change_event.changed` value perfectly separates the VALID and INVALID classes in this sample. `claim.expected` also maps exactly to VALID=true, INVALID=false, and INDETERMINATE=null/absent. These are high-priority **potential target-leakage features** if either field is exposed to a model or evaluator as an input. They may be legitimate target-side annotations or scenario metadata, but the dataset must explicitly declare their role. Before benchmark use, create a feature/target/metadata partition and rerun leakage analysis with these fields excluded from model inputs.

## 3. Reason-code and evidence-debt relationship

- INVALID: 500 records have a reason code; the per-code distribution is 50 for each of 10 observed INVALID codes.
- INDETERMINATE: 500 records have a reason code; the per-code distribution is 50 for each of 10 observed INDETERMINATE codes.
- VALID: all 500 have empty reason-code and evidence-debt arrays.
- In all 1,500 records, the set of `reason_codes` is exactly equal to the set of `evidence_debt`.

The exact set equality is an observed dataset property, not proof that the fields should be identical in the normative model. The contract owner should decide whether these fields are synonyms, one is a subset of the other, or they serve separate functions. If separate, create fixtures demonstrating a valid difference.

## 4. Review signals

The profile generated 500 review-queue entries. Signal counts overlap and must not be summed as unique records:

| Signal | Records |
|---|---:|
| claim.expected null/absent | 500 |
| observation.witness_result null/absent | 50 |
| observation.observation_complete null/absent | 50 |
| authorization.authorization_evidence null/absent | 50 |
| dependency.verified null/absent | 50 |

All 500 INDETERMINATE records have `claim.expected` null/absent in the observed profile. This does not prove that null is the correct domain representation; the contract must define whether null means unknown, not applicable, or unavailable.

## 5. Priority semantic review queue

1. **Predicate/witness semantics:** review the 400 INVALID records with expected=false and witness=true against their exact predicate and evidence.
2. **INVALID despite ALLOW:** review the 450 INVALID records with authorization evidence=true and decision=ALLOW. Establish whether the violation occurs at another policy boundary or whether the label rationale is contradictory.
3. **INDETERMINATE despite apparently positive evidence:** review 450 records with witness=true, 450 with authorization evidence=true/ALLOW, and 350 with dependency verified=true/provenance COMPLETE. These dimensions may be positive while another required dimension remains unknown.
4. **Reason/debt field semantics:** ratify whether the two arrays are intentionally identical or represent distinct concepts.
5. **Potential target leakage:** determine whether `claim.expected` and `change_event.changed` are target-side metadata or input features; their observed distributions strongly encode VALID/INVALID class membership. Exclude them from model inputs unless a task-specific rationale explicitly permits them.\n6. **Null contract:** define `claim.expected` null and the 50 records with null/absent witness, observation-completeness, authorization-evidence, or dependency-verification fields.

## 6. Limitations and decision

- This is aggregate profiling, not per-record source-evidence adjudication.
- The checker deliberately suppresses free text and arbitrary identifiers; the review queue uses source line numbers and bounded categorical fields.
- `claim.expected` and `observation.witness_result` are not assumed equivalent without predicate-specific semantics.
- Null and absent are combined in this profile; a separate missingness audit is needed.
- Cross-field correlation does not prove causation, correctness, or evidence sufficiency.
- No record or label was changed. The 500-item queue is a human-review input, not a list of proven mislabels.

**Gate B remains OPEN.** Independent reviewers must inspect source evidence, approve the field semantics, record rationale and confidence, and adjudicate disagreements before any label correction or benchmark claim.
