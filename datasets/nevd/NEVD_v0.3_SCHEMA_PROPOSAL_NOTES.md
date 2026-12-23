# NEVD v0.3 Schema Proposal — Design Notes

**Status:** PROPOSAL — NOT RATIFIED  
**Source baseline:** NEVD v0.2 foundation archive  
**Source archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Inventory commit:** `99a6a5e21eb529cfc22c96f5666031ddd4246652`  
**Inventory workflow:** [NEVD Dataset Validation #50833369929](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50833369929)  
**Artifact:** [NEVD inventory artifact](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/50833369929/artifacts/17450108721)

## 1. Purpose and compatibility boundary

This document records evidence for a future NEVD v0.3 record-schema proposal. It does not replace, amend, or ratify the schema packaged in v0.2. The v0.2 archive and its digest remain immutable.

The deep inventory workflow completed successfully against the packaged v0.2 dataset. It traversed every array element, normalized array paths with `[]`, counted observed JSON types, measured array lengths, recorded array-item types, and summarized object-key shapes. It emitted only booleans, numbers, uppercase enum-like strings, and object-key shapes; free-text values and arbitrary identifiers were not emitted.

## 2. Verified structural facts

- 1,500 JSONL records; zero JSON parse errors.
- 55 normalized observed field paths.
- The packaged validator reported 1,500 records, balanced labels, 30 isolated lineages, and split sizes 900/300/300.
- The inventory is descriptive. It does not prove semantic correctness, schema requiredness, approved enum domains, or cross-field invariants.
- The prior recursive schema audit found 11 object containers without nested `properties`: `authorization`, `change_event`, `claim`, `dependency`, `environment`, `evidence`, `execution`, `label`, `metadata`, `observation`, and `scenario`.

## 3. Rules for drafting v0.3

1. Define nested object properties from observed object-key shapes, then verify every property against source records and domain rules.
2. Define array `items` schemas from the complete array-item type and object-shape inventory, not from a single representative element.
3. Preserve observed nullability as an explicit question. A field observed as nullable must not silently become non-nullable; conversely, observed nulls do not by themselves establish that null is valid in the domain contract.
4. Treat observed categorical values as candidate vocabulary only. Do not convert them into normative `enum` constraints until the dataset owner ratifies the vocabulary and its semantics.
5. Do not infer nested `required` lists from presence frequency alone. Requiredness must be decided from the record contract and applicability rules.
6. Specify `additionalProperties` policy deliberately at each object boundary; do not globally close objects without compatibility review.
7. Define formats, numeric bounds, string patterns, and cross-field constraints only when supported by a documented contract.
8. Keep `claim.expected` as the intended truth condition; do not overload it as the assigned class label.
9. Do not alter v0.2 records or labels as part of schema drafting. Any corrected dataset must be a separately versioned release with new digests and a changelog.

## 4. Required validation plan

Before a v0.3 schema can be considered complete:

- Validate all 1,500 v0.2 records against the candidate schema in a non-mutating compatibility report.
- Report failures by JSON path and failure class; do not rewrite source records to make them pass.
- Separate structural schema failures from semantic rule failures.
- Test nullable and missing-field cases explicitly.
- Test every array item shape and heterogeneous-array case observed by the inventory.
- Test unknown object properties and unknown categorical values.
- Add negative fixtures for invalid types, malformed structures, and prohibited combinations.
- Record schema SHA-256, validator version/digest, source archive SHA-256, CI run URL, and validation summary.

## 5. Approval gates

| Decision | Current status |
|---|---|
| Observed paths and type inventory | Executed in CI |
| Nested object and array contract mapping | Pending detailed review |
| Nullability policy | Not ratified |
| Nested requiredness | Not ratified |
| Enum vocabulary and semantics | Not ratified |
| Unknown-property policy | Not ratified |
| Cross-field invariants | Not ratified |
| Full 1,500-record candidate-schema validation | Not run |
| Human semantic adjudication | Open |

## 6. Explicit non-claims

A successful inventory workflow does not mean the v0.3 schema exists, is complete, or is approved. It does not validate the truth of the 1,500 labels, establish human agreement, establish benchmark suitability, or establish patent novelty.

**Next action:** produce a field-by-field contract matrix from the deep inventory and owner-approved semantics; only then author the candidate JSON Schema and run it against all 1,500 records.
