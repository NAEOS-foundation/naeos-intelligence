# NEVD v0.3 P0.4.4 — Owner Verification Evidence Intake

**Status:** INTAKE TEMPLATE — NOT A HISTORICAL REVIEW RECORD  
**Dataset:** NEVD v0.2 immutable archive  
**Archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Recollection captured:** 2026-12-30  
**Related records:** P0.4.3 AI Generation and Label Lineage Reconstruction; P0.5 Label Leakage and Owner Verification Audit

## 1. Purpose and evidence boundary

This intake captures the dataset owner's present-day recollection and any historical artifacts that can still be located about the owner's sample-based verification of AI-generated labels.

It must not be treated as a contemporaneous review log. A response entered now is a present-day owner statement. It does not prove that a historical review event occurred at a particular time unless supported by contemporaneous evidence.

Do not reconstruct missing record IDs, dates, sampling methods, criteria, corrections, or reviewer actions from memory as if they were verified facts. Where the owner cannot reliably recall an item, use `NOT_KNOWN`. Where the owner confirms an artifact was not retained, use `NOT_RETAINED`. Where no adequate inquiry has yet been made, use `NOT_YET_ASSESSED`.

## 2. Currently recorded owner statement

| Item | Current record | Evidentiary status |
|---|---|---|
| Label authoring | AI generated the labels | OWNER_ASSERTED |
| Human verification | Dataset owner personally verified labels on a sample basis; not all 1,500 labels individually | OWNER_ASSERTED |
| Approximate sample size | Approximately 80 records, qualified by the owner as “if remembered correctly” | UNCERTAIN_OWNER_RECOLLECTION |
| Exact sample size | Not established | NOT_KNOWN |
| Sampled record IDs | Not supplied or recovered | NOT_YET_ASSESSED |
| Sampling method and coverage | Not supplied or recovered | NOT_YET_ASSESSED |
| Verification criteria, correction history, and retained artifacts | Not supplied or recovered | NOT_YET_ASSESSED |

The nominal arithmetic 80/1,500 ≈ 5.33% is descriptive only. It is not a confidence level, a representativeness claim, or proof that the actual sample contained exactly 80 records.

## 3. Owner recollection intake

Complete only what can be stated accurately. For every answer, distinguish direct recollection from an artifact that can be inspected.

| Field | Owner response | Evidence status / reference |
|---|---|---|
| Exact number of records reviewed, if recoverable | `NOT_KNOWN` until confirmed | |
| Basis for approximate “80” recollection | | |
| Approximate review period (do not guess dates) | | |
| How records were selected (random, stratified, convenience, risk-based, other, or unknown) | | |
| Whether selection was performed before or after viewing labels | | |
| Whether all three classes were included | | |
| Whether all scenario IDs were represented | | |
| Whether train, validation, and test splits were represented | | |
| Whether original AI labels and rationales were visible during review | | |
| What was checked for each sampled record | | |
| Criteria or guideline actually used at the time | | |
| Whether any labels were corrected | | |
| If corrected, whether original and revised values were retained | | |
| Whether notes, exports, checklists, screenshots, or other review artifacts still exist | | |
| Whether another reviewer or adjudicator participated | | |
| Any uncertainty or limitations in this recollection | | |

## 4. Historical artifact inventory

For each artifact that is actually located, preserve the original read-only and record:

- artifact identifier and original location;
- custodian and authorized retrieval route;
- artifact type and media format;
- retrieval timestamp, explicitly labeled as retrieval time;
- SHA-256 digest;
- what historical claim the artifact supports;
- whether it is contemporaneous with the review or a later recollection/export;
- access restrictions and any sensitive content that must not enter public repository history.

Do not place credentials, personal data, private source contents, or screenshots containing unrelated information in this repository. Store restricted evidence in an approved access-controlled location and record only a stable reference and digest here.

| Artifact ID | Description | Original source / custodian | Contemporaneous? | SHA-256 | Supports |
|---|---|---|---|---|---|
| | | | | | |

## 5. Evidence classification rules

- `OWNER_ASSERTED`: explicitly stated by the owner, without independent corroboration.
- `UNCERTAIN_OWNER_RECOLLECTION`: present-day recollection qualified by uncertainty.
- `EVIDENCE_LOCATED`: identifiable artifact preserved with source, custodian, stable reference, and integrity digest.
- `NOT_RETAINED`: owner confirms the historical artifact was not retained.
- `NOT_KNOWN`: owner cannot determine the historical fact.
- `NOT_YET_ASSESSED`: no sufficient inquiry has been completed.
- `CONFLICTING`: credible sources disagree; fail closed pending resolution.

A file's current modification time, Git commit time, or retrieval time must never be substituted for a historical review timestamp.

## 6. Decision and downstream handling

This intake does not certify label quality, establish independent ground truth, approve the model-input allowlist, close generation/label circularity, or authorize benchmark release.

If historical review artifacts cannot be recovered, preserve the limitation for v0.2. Do not fabricate a retrospective sample manifest or review log. Any new human annotation must be a separately authorized, prospective process under an approved guideline and append-only evidence store; it must not be represented as the historical verification of the approximately 80 records.

The v0.2 archive and its labels remain immutable. Any proposed label correction requires a separately approved dataset version with explicit before/after lineage.
