# NEVD v0.2 Origin and Generation Lineage Intake

**Status:** OWNER-ASSERTED ORIGIN CLASSIFICATION — DETAILS INCOMPLETE  
**Dataset:** NEVD v0.2 immutable archive  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Recorded:** 2026-12-22  
**Scope:** provenance intake only; no source-data or label changes.

## 1. Owner-provided origin statement

The dataset owner stated on 2026-12-22:

> NEVD v0.2 was created internally, with assistance from AI.

This is recorded as an owner assertion. It is not independently corroborated by generation logs, prompts, source manifests, version history, or contemporaneous records.

**Provisional origin classification:** INTERNAL_AI_ASSISTED  
**External dataset import:** NOT REPORTED by the owner; not yet independently ruled out for individual fields or source materials.  
**Synthetic-only classification:** NOT ESTABLISHED.

## 2. What this statement establishes — and does not establish

It establishes the owner's reported high-level creation route. It does not yet establish:

- whether every record and every field was generated synthetically;
- whether examples, specifications, documents, code, logs, or datasets from external sources informed any content;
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

AI assistance is a production method, not by itself proof that content is synthetic, factual, or independently verified.

## 5. Impact on P0 eligibility

- All 12 Tier A candidates remain `HOLD`.
- Approved model inputs remain **0/55**.
- The owner statement does not supply field-level producer contracts, source-value bindings, pre-cutoff availability evidence, or trusted-clock evidence.
- No model-input projection, training, scoring, benchmark release, or operational provenance manifest is authorized by this intake.
- The original v0.2 archive, records, labels and splits remain immutable.

## 6. Next intake gate

Before provenance qualification can continue, obtain the generation/annotation lineage evidence above. Where historical logs or prompts were not retained, explicitly document that gap and assess whether reproducible regeneration or a prospective, newly versioned dataset is required. Do not silently substitute reconstructed records for original v0.2.

## 7. Approval boundary

This document records the owner's high-level origin statement and defines the evidence intake. It does not ratify the dataset's semantic correctness, synthetic-only status, source provenance, label quality, benchmark suitability, or model-input eligibility.
