# NEVD v0.3 P0.5 — Label Leakage and Owner Verification Audit

**Status:** EXECUTED — EVIDENCE-BOUNDED DESK AUDIT; LABEL QUALITY NOT CERTIFIED  
**Recorded:** 2026-12-22  
**Prediction target:** `label.validity` (VALID / INVALID / INDETERMINATE)  
**Immutable source:** NEVD v0.2 archive SHA-256 `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Scope:** Existing semantic profile, 55-path prediction-time register, P0.4.2/P0.4.3 owner assertions, and current ratified leakage controls.

## 1. Executive result

The audit confirms material target-proxy risks and unresolved label-lineage evidence. It does **not** certify the labels as correct or incorrect.

- `claim.expected` is an exact observed proxy for all three target classes.
- `change_event.changed` perfectly separates VALID from INVALID in the observed sample; INDETERMINATE is mixed.
- Other fields show cross-class combinations that require predicate-specific semantics; they cannot be treated as simple validity indicators.
- The owner confirms that AI generated the labels and the owner personally verified them **on a sample basis, not by checking all 1,500 labels individually**. The owner currently estimates the sample at approximately 80 records (“if remembered correctly”); this is an uncertain owner recollection, not an exact count or contemporaneous evidence. At 80/1,500 the nominal proportion is approximately 5.33%, but the sample manifest, selection method, class/scenario/split coverage, criteria, correction history, and retained review evidence remain undocumented.
- Whether AI label generation used the same prompts, templates, or latent rules that generated the record fields is unknown. Potential circularity remains open.
- The initial feature allowlist remains empty: **0 approved / 55 observed paths**.

No source record, label, archive byte, or split assignment was modified. No model training, scoring, benchmark release, or PR merge is authorized.

## 2. Evidence basis and limits

This audit relies on the repository's existing read-only semantic profile and field-level register, not a new modification of source records.

The semantic profile reports 1,500 records, no JSON parse errors, no malformed/unrecognized labels, balanced class counts (500 each), and a 500-record human-review queue. It explicitly characterizes its findings as aggregate profiling rather than per-record adjudication.

The owner-origin record states:
- all 1,500 records are owner-asserted synthetic AI-generated records, without copied record content from external datasets, logs, documents, or other external sources;
- labels are owner-asserted AI-generated;
- the owner says they personally verified the AI-generated labels.

These assertions have not been independently corroborated by retained generation transcripts, provider metadata, record-to-generation mapping, or review artifacts. The assertion about not copying external record content does not establish that no external reference material was used to design prompts or specifications.

## 3. Leakage findings

### 3.1 Direct proxy — `claim.expected`

Observed distribution:
- VALID: `true` for 500/500 records.
- INVALID: `false` for 500/500 records.
- INDETERMINATE: null/absent for 500/500 records.

**Disposition: EXCLUDE.** This field must not enter model inputs for prediction of `label.validity`. Its observed value pattern is class-aligned and functions as a direct target proxy in this sample.

### 3.2 Strong proxy — `change_event.changed`

Observed distribution:
- VALID: `false` for 500/500 records.
- INVALID: `true` for 500/500 records.
- INDETERMINATE: `false` for 450 and `true` for 50.

**Disposition: EXCLUDE.** This field must not enter initial model inputs. The sample shows perfect separation of VALID and INVALID, although this aggregate relationship alone does not establish how the field was authored or whether the pattern generalizes.

### 3.3 Outcome ambiguity — observation, authorization, dependency, provenance

The semantic profile reports:
- 400 INVALID records have `claim.expected=false` and `observation.witness_result=true`.
- 450 INVALID records have authorization evidence `true` and decision `ALLOW`.
- 450 INDETERMINATE records also have authorization evidence `true` and decision `ALLOW`.
- 350 INDETERMINATE records have dependency `verified=true` and provenance status `COMPLETE`.

These combinations demonstrate that a positive witness, ALLOW decision, verified dependency, or COMPLETE provenance cannot independently stand in for overall validity. Their normative meaning depends on the predicate, policy boundary, evidence sufficiency, and timing.

**Disposition: HOLD.** These fields remain unapproved; no aggregate profile can establish that they were available before prediction or independent of label construction.

### 3.4 Reason-code / evidence-debt equivalence

The semantic profile observes exact set equality between `label.reason_codes` and `label.evidence_debt` across all 1,500 records.

**Disposition: LABEL-SIDE HOLD FOR SEMANTIC DEFINITION.** Both fields remain excluded from predictors. The owner must define whether they are synonyms, subset/superset concepts, or distinct dimensions. Observed equality is not sufficient to collapse their normative meanings.

### 3.5 Text, templates, identifiers, and split shortcuts

The current register excludes identifiers, split/evaluation metadata, and label-side metadata. `scenario.description`, `scenario.scenario_family`, and `claim.predicate` remain HOLD because text, taxonomy, or templates may encode expected outcomes. No new text-level or template-level leakage test is claimed in this audit.

**Disposition: KEEP EXCLUDED OR HOLD AS CURRENT REGISTER SPECIFIES.** Do not flatten parent containers or use unknown fields.

## 4. AI label authorship and human verification

### Established as owner assertions

1. AI generated the labels.
2. The dataset owner personally verified the AI-generated labels on a **sample basis**.
3. The owner did not individually check all 1,500 labels.

### Not established by retained evidence

- Exact sample size and record IDs. The owner currently estimates approximately 80 records, but explicitly qualifies the recollection; treat 80 as an estimate, not an established count.
- Sampling method (random, stratified, convenience, risk-based, or other).
- Class/scenario/split coverage and whether the sample was representative.
- Whether verification was blind to AI labels/rationales.
- The verification criteria and approved guideline version used at the time.
- The dates/times of verification and trustworthy contemporaneous evidence for those times.
- Which labels, if any, were corrected after verification and the history of those changes.
- Whether the owner saw AI-generated labels during verification and whether review was blinded to the generation rationale.
- Whether an independent second reviewer or adjudicator participated.
- Inter-annotator agreement, class-specific confusion matrix, or adjudication outcomes.
- Whether label generation and feature generation shared prompts, templates, examples, or deterministic construction rules.

Owner verification is meaningful human oversight, but it is not equivalent to independent double annotation, formal adjudication, or proof of ground truth. It also does not remove the possibility of target leakage when the same AI generation process produced both record content and labels.

## 5. Required next evidence — no retrospective fabrication

The next evidence gate is a controlled owner-supplied verification statement and retrieval of existing artifacts, if retained:

| Item | Required clarification/evidence | If unavailable |
|---|---|---|
| Verification coverage | Sample-based review is confirmed; owner estimates approximately 80 records, not exact. Establish exact count if recoverable, record IDs, selection method, and class/scenario/split coverage | Preserve “approximately 80, owner-reported estimate” and mark exact count/method/coverage `NOT_KNOWN` or `NOT_RETAINED`; do not imply all 1,500 were reviewed |
| Verification criteria | Identify the actual rules/guideline used at the time and its version, if any | Do not substitute the current draft guideline |
| Review artifacts | Existing notes, exports, checklists, or correction records with stable references and digests | Record absence; do not recreate historical logs |
| Corrections | Identify whether any labels were changed and preserve before/after lineage | State no retained evidence or not known |
| Generation independence | Existing prompts/transcripts/specifications showing how record fields and labels were generated | Keep circularity risk unresolved if not retained |
| Independent review | Evidence of a second reviewer/adjudicator, if one existed | Do not claim independent validation |

Do not create retroactive timestamps, prompts, reviewer identities, or per-record verification events. A current owner declaration may clarify recollection, but it must be identified as a present-day assertion, not contemporaneous evidence.

## 6. Mandatory controls

1. Keep `claim.expected`, `change_event.changed`, all `label.*`, identifiers, split/evaluation metadata, and post-label metadata out of model inputs.
2. Keep the model-input allowlist empty until field-specific provenance, prediction-time availability, semantic definitions, and leakage tests pass.
3. Preserve target labels in a separate evaluation/target channel.
4. Do not train or publish benchmark scores while label semantics, verification coverage, and generation/label circularity remain unresolved.
5. Any future correction must be append-only and versioned; do not mutate the immutable v0.2 archive.
6. If v0.2 historical artifacts were not retained, preserve the gap and apply prospective generation/review controls to a new dataset version.

## 7. Disposition

| Gate | Result |
|---|---|
| Direct proxy controls | EXCLUDE — enforced by current feature policy |
| Cross-field semantic anomalies | OPEN — predicate-specific human review required |
| AI label authorship | OWNER_ASSERTED |
| Owner human verification | OWNER_ASSERTED — sample-based; approximately 80 records by uncertain owner recollection; exact count, selection method, and protocol not evidenced |
| Independent annotation/adjudication | NOT ESTABLISHED |
| Generation/label circularity | UNRESOLVED |
| Approved model inputs | 0/55 |
| Benchmark release readiness | NOT READY |
| Source archive mutation | NONE |
| PR merge approval | NOT GRANTED |

**Conclusion:** The current evidence supports a fail-closed feature policy and a focused label-lineage evidence request. It does not support a claim that all labels are independently validated or that the dataset is benchmark-ready.
