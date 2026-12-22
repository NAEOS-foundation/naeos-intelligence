# NEVD v0.3 Manifest Schema — Mechanical Conformance Review

**Status:** REVIEWED WITH CORRECTIONS; schema candidate is ready for synthetic-fixture validator implementation subject to the limits below.  
**Reviewed against:** owner-ratified manifest contract A–H, 2026-12-22.  
**Scope:** JSON Schema representation only; no operational manifest entries and no source-data changes.

## 1. Findings and corrections

| Area | Finding | Action |
|---|---|---|
| `source_value_sha256` | Nullable string accepted without enforcing lowercase 64-character SHA-256 when non-null. | Added `^[a-f0-9]{64}$` pattern; JSON null remains valid. |
| `manifest_entry_id` | UUID used `format` only, which may be annotation-only in Draft 2020-12 implementations. | Added canonical hyphenated hexadecimal UUID syntax pattern; retained `format: uuid`. |
| `supersedes_entry_id` | Same format-only weakness for nullable UUID. | Added UUID syntax pattern; null remains valid. |
| VERIFIED producer | A VERIFIED entry could declare `producer_type: UNKNOWN`, inconsistent with the ratified requirement for producer identity. | Added conditional rejection of `UNKNOWN` for VERIFIED entries. |
| Timestamp semantics | Six-digit UTC-Z regex is present, but regex alone cannot prove calendar validity; `format: date-time` may be annotation-only. | Retained regex and format; explicitly assigned semantic date-time assertion to validator conformance tests. |

## 2. Confirmed schema-to-contract coverage

- All 23 top-level properties in the ratified field contract are required.
- Explicit nullable fields remain distinguishable from omitted fields.
- `manifest_version` is constrained to `1.0.0`; status vocabulary is closed to the five ratified values.
- SHA-256 syntax is lowercase hexadecimal and 64 characters for archive, source-value (when present), source-artifact (when present), and entry integrity digests.
- JSON Pointer pattern rejects the root pointer and rejects invalid tilde escapes; actual resolution against the bound archive remains validator logic.
- VERIFIED requires a non-null availability timestamp, clock evidence reference, uncertainty object, and at least one evidence reference; producer type cannot be UNKNOWN.
- Nested objects reject undeclared properties.

## 3. Required validator-only invariants

JSON Schema cannot establish the following and they must be tested by deterministic validator logic using synthetic fixtures only:

1. RFC 3339 calendar-valid timestamp parsing and exact six-digit UTC-Z serialization.
2. RFC 8785 canonicalization and SHA-256 digest calculation over the ratified payload scope, excluding the complete `integrity` object.
3. Resolution of archive digest + exact record ID + JSON Pointer to exactly one source value, and source-value digest comparison.
4. Evidence-reference safety (no credentials, tokens, secret query parameters), access/integrity checks, and retention/access controls.
5. Trusted-clock source verification, uncertainty interval classification, cutoff equality and fail-closed behavior.
6. Append-only supersession graph: target existence, single linear successor, no cycles/branches, and exactly one active assertion per logical source key.
7. Semantic field contract, derivation lineage, post-cutoff/post-label construction checks, and field-level model-input approval.

## 4. Review disposition

**Schema representation:** corrected for the identified mechanical gaps.  
**Validator implementation:** may proceed against clearly synthetic fixtures only.  
**Operational manifest:** not authorized; no real provenance entry or timestamp may be fabricated.  
**Dataset:** v0.2 archive, records, labels, and splits remain immutable.  
**Model-input allowlist:** remains 0/55.  
**Benchmark release / PR merge:** not approved by this review.

The `.proposal.json` filename is retained for continuity; this review does not convert schema validation into operational deployment approval.


## 5. Validator implementation correction — 2026-12-22

A follow-up review of the synthetic checker found that its initial implementation did not evaluate the JSON Schema `allOf` keyword. Because the VERIFIED requirements are expressed under root-level `allOf`, the earlier self-test could not establish those conditional constraints even when individual fixtures appeared to pass.

Correction committed in `0aad9730921ccb3ae0fe74ae713c7a32bcf001cc`:

- Implement deterministic evaluation of `allOf` branches.
- Add negative synthetic fixtures for VERIFIED entries missing `available_at_utc`, `clock_evidence_ref`, or `uncertainty`.
- Add a negative fixture for an incomplete uncertainty object.
- Retain the existing negative fixture for UNKNOWN producer and empty evidence references.

**Verification status:** no GitHub Actions workflow runs or commit status checks were returned for this commit at inspection time. Therefore the correction is committed but not yet CI-verified. The synthetic checker remains bounded to the schema keywords implemented in this script; it is not a general-purpose Draft 2020-12 validator and must not be represented as full JSON Schema conformance.
