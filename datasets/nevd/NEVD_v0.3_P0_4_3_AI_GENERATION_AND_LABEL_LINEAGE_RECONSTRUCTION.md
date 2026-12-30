# NEVD v0.3 P0.4.3 — AI Generation and Label Lineage Reconstruction

**Status:** EVIDENCE RECONSTRUCTION PLAN — HISTORICAL LINEAGE NOT YET RECONSTRUCTED  
**Dataset:** NEVD v0.2 immutable archive  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Recorded:** 2026-12-22  
**Parent intake:** `NEVD_v0.3_P0_4_2_ORIGIN_AND_GENERATION_LINEAGE_INTAKE.md`

## 1. Purpose and decision boundary

This document separates the owner's high-level origin assertion from recoverable generation evidence, record-level lineage, label authorship, and independent quality review. It provides a controlled reconstruction procedure for historical artifacts and a prospective control plan where historical evidence was not retained.

This is not a claim that prompts, logs, timestamps, model identifiers, or annotation records have been recovered. No historical fact may be inferred from the current archive's file metadata, Git commit time, current system time, or the fact that AI tools were used.

## 2. Established owner assertion

The owner explicitly stated that all 1,500 records in NEVD v0.2 were generated synthetically by AI, without copying record content from external datasets, logs, documents, or other external sources.

Classification at this stage:

- Dataset-level origin: owner-asserted `INTERNAL_SYNTHETIC`.
- Evidentiary strength: owner assertion; not independently corroborated.
- Record-level generation mapping: not established.
- Field-level generation mapping: not established.
- Label authorship: owner-asserted AI-generated labels.
- Label verification: owner-asserted sample-based human verification by the dataset owner; the owner did not individually check all 1,500 labels.
- Sample size, sampled record IDs, selection method, class/scenario/split coverage, criteria, corrections, and retained review evidence: not yet established.
- External reference material used to design prompts/specifications: not yet assessed. The owner's denial concerns copying external record content; it must not be broadened into a claim that no external reference material was consulted.

## 3. Evidence register and current disposition

Use the following statuses consistently:

- `OWNER_ASSERTED`: explicitly stated by the owner, without independent corroboration.
- `EVIDENCE_LOCATED`: an identifiable artifact exists and has been preserved with a stable reference and integrity digest.
- `NOT_RETAINED`: owner confirms the historical artifact was not retained.
- `NOT_KNOWN`: owner cannot determine the historical fact.
- `NOT_YET_ASSESSED`: no sufficient inquiry has been completed.
- `CONFLICTING`: credible evidence sources disagree; fail closed pending resolution.
- `NOT_APPLICABLE`: supported explanation establishes that an item does not apply.

| ID | Lineage dimension | Current disposition | Minimum evidence to accept |
|---|---|---|---|
| G01 | Overall synthetic origin of 1,500 records | OWNER_ASSERTED | Owner statement plus independent corroboration if available |
| G02 | Human operator/creator and responsibilities | NOT_YET_ASSESSED | Contemporaneous account, retained task record, or explicit owner declaration with limitations |
| G03 | AI provider and product/interface | NOT_YET_ASSESSED | Account/export metadata, API logs, or contemporaneous record |
| G04 | Model identifier and version | NOT_YET_ASSESSED | Provider response metadata or retained run record |
| G05 | System/developer/user prompts and generation instructions | NOT_YET_ASSESSED | Original prompt/transcript export or retained prompt artifact |
| G06 | Generation date/time and time zone | NOT_YET_ASSESSED | Contemporaneous provider/API logs with clock provenance; never infer from Git |
| G07 | Internal task specification and reference material | NOT_YET_ASSESSED | Versioned task spec and documented reference-material inventory |
| G08 | Generation batch, parameters, seed, and orchestration | NOT_YET_ASSESSED | Run manifest or contemporaneous orchestration logs; mark unavailable if not retained |
| G09 | Mapping of generated output to each record_id | NOT_YET_ASSESSED | Batch/output manifest with deterministic record mapping |
| G10 | Field-level generation or derivation method | NOT_YET_ASSESSED | Field mapping and transformation lineage |
| G11 | Post-generation edits, filtering, balancing, and deduplication | NOT_YET_ASSESSED | Transformation scripts/logs and versioned outputs |
| G12 | Label authorship method | OWNER_ASSERTED — AI generated labels | Retained generation output or contemporaneous label-generation record, if available |
| G13 | Label-to-record mapping and label changes | NOT_YET_ASSESSED | Annotation/export history or deterministic labeling script and version |
| G14 | Human verification by dataset owner | OWNER_ASSERTED — owner says they verified the AI-generated labels | Review scope, criteria, per-record coverage, corrections, and retained review evidence; do not equate this assertion with independent double annotation or formal adjudication |
| G15 | External input/reference and license review | NOT_YET_ASSESSED | Input inventory, source/license records, and scope statement |
| G16 | Archive assembly and release process | NOT_YET_ASSESSED | Packaging script/build record and archive hash at assembly time |

No status is upgraded to `EVIDENCE_LOCATED` until the artifact is preserved, its source and custodian are identified, and its integrity can be checked.

## 4. Critical distinction: record synthesis versus label lineage

The owner clarified on 2026-12-22 that **AI generated the labels and the dataset owner personally verified them**. This is recorded as an owner assertion, not as independently corroborated annotation provenance.

Current label-process classification:

- Label authoring: owner-asserted AI-generated.
- Human verification: owner-asserted verification by the dataset owner.
- Verification was sample-based; all 1,500 labels were not individually checked. The owner now estimates the sample at approximately 80 records, with uncertainty (“if remembered correctly”). Treat 80 as an owner-reported estimate only, not an exact count or verified sample manifest. Sampling method, sampled record IDs, and class/scenario/split coverage remain unknown.
- Verification criteria/guideline version and evidence references: not yet documented.
- Whether labels were corrected after verification, and how corrections were tracked: not yet documented.
- Independent second annotator, blinded review, inter-annotator agreement, and formal adjudication: not established.

This resolves the high-level label-authoring pathway; it does not close the evidence requirements for label quality or benchmark ground truth. If labels were generated by the same model from the same prompt or latent construction rule as the record fields, document potential label leakage and circularity. Owner verification does not automatically eliminate leakage or establish independent ground truth.

## 5. Historical reconstruction procedure

1. Search only repositories, provider exports, account data, local archives, and project records that the owner is authorized to access.
2. Preserve original artifacts read-only. Record the custodian, retrieval method, retrieval time (as retrieval time only), original path/identifier, media type, and SHA-256 digest.
3. Distinguish contemporaneous generation timestamps from later retrieval/export timestamps.
4. Build a batch-to-record mapping only where an artifact explicitly supports the mapping. Do not map by approximate ordering, similarity, or guessed batch boundaries.
5. Record transformations as a directed lineage chain: input artifact → transformation/tool/version → output artifact → affected record/field.
6. Reconcile the lineage against the exact immutable archive digest and record identifiers.
7. Record gaps as `NOT_RETAINED` or `NOT_KNOWN` when confirmed; otherwise retain `NOT_YET_ASSESSED`.
8. Escalate contradictions to `CONFLICTING`; do not choose the most convenient source.
9. Do not create retroactive timestamps, prompts, model versions, seeds, reviewer identities, or source references.

## 6. Prospective controls if historical evidence is unavailable

If generation artifacts were not retained, preserve that limitation explicitly for v0.2. For any future dataset version, establish controls before generation:

- versioned task specification and reference-material inventory;
- provider, model/version, interface/API, generation parameters, and prompt/template identifiers;
- immutable run/batch ID and explicit output-to-record mapping;
- generation event time, available-at time, and capture time with the previously ratified clock evidence policy;
- transformation scripts, versions, inputs, outputs, and deterministic mappings;
- separate label-authoring record identifying AI/human/programmatic contributions;
- independent human review and adjudication records with guideline version;
- archive assembly manifest and SHA-256 digest;
- append-only provenance manifest using the ratified NEVD v0.3 contract.

A prospective workflow must use a new dataset version. It must not silently rewrite, relabel, or replace v0.2 records.

## 7. Effect on feature eligibility and benchmark readiness

- All 12 Tier A candidate fields remain `HOLD` pending field-specific source and temporal evidence.
- Approved model inputs remain **0/55**.
- The owner assertion of synthetic generation does not prove semantic validity, label correctness, or absence of target leakage.
- `claim.expected`, `change_event.changed`, all `label.*`, identifiers, and evaluation metadata remain excluded from initial model inputs under the ratified target policy.
- No training, scoring, benchmark release, or operational provenance-manifest generation is authorized by this reconstruction plan.

## 8. Remaining label-verification evidence

The high-level pathway is now owner-asserted: AI generated the labels, and the dataset owner verified them. The remaining work is evidentiary, not another choice among label-authoring pathways. Establish, where records exist, the verification scope (the owner currently estimates approximately 80 sampled records, not an exact evidenced count), sampled record IDs, selection method, class/scenario/split coverage, criteria/guideline, review date evidence, corrections, and retained review artifacts. If these were not retained, record that limitation explicitly. Do not retroactively create review logs or timestamps.

## 9. Approval boundary

This plan records known assertions and defines evidence reconstruction. It does not independently verify synthetic origin, reconstruct missing historical lineage, certify labels, approve model features, change the source archive, or authorize benchmark release or PR merge.
