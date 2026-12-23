# NEVD v0.2 Origin and Generation Lineage Intake

**Status:** OWNER-ASSERTED SYNTHETIC ORIGIN FOR ALL 1,500 RECORDS — LINEAGE DETAILS INCOMPLETE  
**Dataset:** NEVD v0.2 immutable archive  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Recorded:** 2026-12-22  
**Scope:** provenance intake only; no source-data or label changes.

## 1. Owner-provided origin statement

The dataset owner stated on 2026-12-22:

> NEVD v0.2 was created internally with AI assistance. The owner further confirmed that all 1,500 records were generated synthetically by AI, without copying record content from external datasets, logs, documents, or other external sources.

This is an explicit owner assertion recorded on 2026-12-22. It is not independently corroborated by generation logs, prompts, source manifests, version history, or contemporaneous records.

**Provisional origin classification:** OWNER-ASSERTED `INTERNAL_SYNTHETIC` for all 1,500 records.  
**External record-content sourcing:** Explicitly denied by the owner for the 1,500 records; independent corroboration remains outstanding.  
**Field-level lineage and generation evidence:** NOT YET ESTABLISHED.

## 2. What this statement establishes — and does not establish

It establishes the owner's reported high-level creation route. It does not yet establish:

- whether the AI-generated records were produced from a fully documented internal task specification and how that specification was authored;
- whether any non-record reference material informed the task specification or generation process (the owner denied external record-content copying, but the reference-material history is not yet documented);
- the human creator/operator and their exact responsibilities;
- AI provider, model name/version, interface/API, generation dates, or settings;
- prompts, system instructions, generation batches, seeds, or retained transcripts;
- transformations, filtering, deduplication, balancing, or manual edits after generation;
- who authored the labels and by what rule or process;
- whether labels were AI-proposed, human-assigned, programmatically derived, or mixed;
- whether a human reviewed each record and what evidence was retained.

No missing details are inferred or backfilled.

## 3. Required lineage evidence

Collect evidence where it exists. If it does not exist, record `NOT_RETAINED` or `NOT_KNOWN`; do not reconstruct historical timestamps or claim contemporaneous evidence.

| ID | Evidence item | Current disposition |
|---|---|---|
| L01 | Human creator/operator and responsibility statement | NOT YET DOCUMENTED |
| L02 | AI provider, model and version, interface/API | NOT YET DOCUMENTED |
| L03 | Prompts/instructions and generation transcripts | NOT YET ASSESSED |
| L04 | Generation period and timestamp evidence | NOT YET ASSESSED |
| L05 | Inputs/references used, including external materials | NOT YET ASSESSED |
| L06 | Record/field generation method and batch process | NOT YET DOCUMENTED |
| L07 | Post-generation transformations and filtering | NOT YET DOCUMENTED |
| L08 | Label authoring method and responsible party | NOT YET DOCUMENTED |
| L09 | Human review, adjudication and quality-control evidence | NOT YET DOCUMENTED |
| L10 | Mapping from generation artifacts to archive records/fields | NOT YET DOCUMENTED |
| L11 | License/permission review for any external inputs | NOT YET ASSESSED |

## 4. Provenance classification rules

Each record or field must ultimately be classified based on evidence, not on the dataset-level statement alone:

- `INTERNAL_SYNTHETIC`: generated internally without external source content being represented as observed evidence; requires generation lineage.
- `INTERNAL_DERIVED`: transformed or derived from identified internal or external source material; source and transformation lineage required.
- `EXTERNAL_SOURCE`: sourced from an identified external provider/artifact; source identity, version, license and acquisition evidence required.
- `MIXED_ORIGIN`: combines two or more of the above; lineage must identify the contribution and transformation path.
- `UNKNOWN`: insufficient evidence; fail closed for provenance-dependent eligibility.

AI assistance alone is not proof of synthetic origin. Here, the owner has explicitly asserted synthetic AI generation for all 1,500 records; that assertion remains distinct from independently verified lineage and does not establish factual accuracy or label correctness.

## 5. Impact on P0 eligibility

- All 12 Tier A candidates remain `HOLD`.
- Approved model inputs remain **0/55**.
- The owner statement supports a provisional dataset-level `INTERNAL_SYNTHETIC` classification, but does not supply field-level generation lineage, source-value bindings, pre-cutoff availability evidence, or trusted-clock evidence.
- No model-input projection, training, scoring, benchmark release, or operational provenance manifest is authorized by this intake.
- The original v0.2 archive, records, labels and splits remain immutable.

## 6. Next intake gate

Before provenance qualification can continue, obtain the generation/annotation lineage evidence above, especially the AI model/provider, prompts or retained generation records, generation period, internal task specification, and label-authoring method. Where historical logs or prompts were not retained, explicitly document that gap and assess whether reproducible regeneration or a prospective, newly versioned dataset is required. Do not silently substitute reconstructed records for original v0.2.

## 7. Approval boundary

This document records the owner's high-level origin statement and defines the evidence intake. It does not ratify the dataset's semantic correctness, synthetic-only status, source provenance, label quality, benchmark suitability, or model-input eligibility.
