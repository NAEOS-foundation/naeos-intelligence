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
- Label authorship and validation method: not established.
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
| G12 | Label authorship method (AI, human, programmatic, hybrid) | NOT_YET_ASSESSED | Explicit label-generation/assignment procedure and artifacts |
| G13 | Label-to-record mapping and label changes | NOT_YET_ASSESSED | Annotation/export history or deterministic labeling script and version |
| G14 | Human review, double annotation, and adjudication | NOT_YET_ASSESSED | Reviewer records, guideline version, disagreement and adjudication logs |
| G15 | External input/reference and license review | NOT_YET_ASSESSED | Input inventory, source/license records, and scope statement |
| G16 | Archive assembly and release process | NOT_YET_ASSESSED | Packaging script/build record and archive hash at assembly time |

No status is upgraded to `EVIDENCE_LOCATED` until the artifact is preserved, its source and custodian are identified, and its integrity can be checked.

## 4. Critical distinction: record synthesis versus label lineage

The owner assertion that all records were synthetically generated does not answer how the `label.validity` values were produced.

The label process must be determined independently. Possible pathways are:

1. AI generated both the record content and its label in the same generation step.
2. AI generated records; a human assigned labels afterward.
3. AI generated records; a deterministic program assigned labels from explicit rules.
4. AI proposed labels; a human reviewed or adjudicated them.
5. A hybrid or other process.

Do not select one pathway without owner confirmation or supporting evidence. If labels were generated by the same model from the same prompt or latent construction rule as the record fields, document potential label leakage and circularity. Human review does not automatically eliminate leakage or establish ground truth.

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

## 8. Required owner clarification — label pathway

The next unresolved owner decision is the actual label-authoring pathway for the 1,500 records. The answer must identify which of the five pathways in Section 4 applies, including any hybrid sequence. If the historical method is unknown or not retained, state that directly; do not infer it from the shape or values of the labels.

## 9. Approval boundary

This plan records known assertions and defines evidence reconstruction. It does not independently verify synthetic origin, reconstruct missing historical lineage, certify labels, approve model features, change the source archive, or authorize benchmark release or PR merge.
