# NEVD v0.3 — Temporal Provenance Manifest Contract Ratification

**Status:** OWNER-RATIFIED DESIGN BASELINE  
**Ratification:** Owner approval in project conversation on 2026-12-22  
**Scope:** Manifest structure and validator contract; no operational records  
**Bound source archive SHA-256:** 611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073

## 1. Decisions already ratified and carried forward

This proposal does not reopen the following decisions:

1. The manifest is separate from the immutable v0.2 source archive.
2. The durable source-value key is source archive SHA-256 + exact source record ID + RFC 6901 JSON Pointer. Line number is navigation metadata only.
3. Canonical timestamp serialization is RFC 3339 UTC with literal Z and exactly six fractional digits.
4. SHA-256 is the required integrity-digest baseline for manifest v1. Digital signatures are not mandatory for v1 and remain deferred.
5. Trusted-clock provenance and interval-based cutoff rules are fail-closed.
6. Point-estimate equality t == c is CUTOFF_EQUALITY_UNRESOLVED and cannot be promoted by ordering metadata. Upper-bound equality t + u == c is PRE_CUTOFF only when t < c and all baseline checks pass.
7. No v0.2 data/labels/splits are changed; no model input is approved (0/55).

## 2. Ratified manifest unit and identity

**Ratified:** one JSONL entry per source record and JSON Pointer. Each line is one immutable assertion about one exact source value.

The logical uniqueness key is:
- source_archive_sha256
- source_record_id
- source_json_pointer

The assertion identity is a separate UUID manifest_entry_id. Corrections append a new assertion and set supersedes_entry_id; prior assertions are never overwritten or erased.

An active assertion is the latest valid non-superseded assertion in a linear supersession chain. Branching supersession, cycles, missing predecessors, and ambiguous active entries are validation errors.

## 3. Ratified field contract

| Field | Required | Ratified type / rule |
|---|---:|---|
| manifest_entry_id | Yes | UUID string; immutable assertion identity |
| manifest_version | Yes | Exact contract version string, initially 1.0.0 |
| source_archive_sha256 | Yes | Lowercase 64-character SHA-256 |
| source_record_id | Yes | Exact non-empty record_id from bound archive |
| source_json_pointer | Yes | Valid RFC 6901 pointer; root pointer disallowed for field-level entries |
| source_value_sha256 | Yes | Lowercase SHA-256 or null, with documented reason when unavailable |
| source_artifact_sha256 | Yes | Lowercase SHA-256 or null |
| source_artifact_ref | Yes | Stable access-controlled reference or null |
| producer | Yes | Object with producer_id and producer_type; no credentials/secrets |
| producer_version | Yes | Immutable version/build identifier or null |
| event_time_utc | Yes | Canonical timestamp or null; event occurrence only |
| available_at_utc | Yes | Canonical timestamp or null; exact value availability to prediction process |
| captured_at_utc | Yes | Canonical manifest assertion capture timestamp |
| clock_evidence_ref | Yes | Stable clock evidence reference or null |
| uncertainty | Yes | Object or null; absolute bound, unit, method, evidence reference |
| derivation_ref | Yes | Versioned transformation/derivation reference or null |
| evidence_refs | Yes | Array of stable references; non-empty for VERIFIED |
| verification_status | Yes | VERIFIED, UNVERIFIED, CONFLICTING, MISSING, REJECTED |
| field_contract_ref | Yes | Versioned semantic contract reference |
| reviewer_ref | Yes | Pseudonymous accountable reviewer reference or null |
| supersedes_entry_id | Yes | UUID or null |
| integrity | Yes | Object containing algorithm sha-256 and digest |

Null is explicit and distinct from omitted properties. Every property above is required in the schema contract; nullable values represent known absence or unavailable evidence.

## 4. Ratified conditional invariants

- VERIFIED requires available_at_utc, a defensible uncertainty object, clock_evidence_ref, at least one evidence_refs item, producer identity, and field_contract_ref.
- Any non-VERIFIED status is ineligible for temporal feature consideration.
- captured_at_utc never substitutes for availability time. event_time_utc never substitutes for availability time.
- CONFLICTING is used when evidence sources disagree; MISSING when required provenance is absent; UNVERIFIED when evidence exists but trust/verification is insufficient; REJECTED when review explicitly rejects the assertion.
- Source archive digest, record ID, and JSON Pointer must resolve to exactly one value in the bound archive.
- A source-value digest, when present, must match the exact canonical source value.
- Supersession is append-only and must not erase history.
- Manifest integrity is SHA-256 over a canonical entry payload excluding the complete integrity object. The digest scope and canonicalization method must be ratified in Section 6.
- Evidence references must not contain credentials, private keys, access tokens, or secret query parameters.

## 5. Ratified eligibility algorithm

A VERIFIED assertion is only a candidate for task-specific review if:
1. archive digest, record ID, and JSON Pointer resolve uniquely;
2. source value digest matches, when supplied;
3. entry integrity digest validates;
4. supporting evidence is accessible and integrity-bound;
5. availability timestamp and uncertainty are supported by an eligible clock source;
6. interval classification is PRE_CUTOFF under the ratified trusted-clock and equality policies;
7. derivation evidence excludes post-cutoff and post-label construction;
8. semantic/nullability/leakage review passes.

Passing these checks does not approve a model input. Field-level owner approval remains separate.

## 6. Ratified decisions A–H

Owner ratifies the following design decisions:

**A. Entry cardinality — RATIFIED:** one entry per source record + JSON Pointer.

**B. Required fields — RATIFIED:** use the required-field contract in Section 3, with conditional requirements for VERIFIED.

**C. Status vocabulary — RATIFIED:** VERIFIED, UNVERIFIED, CONFLICTING, MISSING, REJECTED, with meanings in Section 4.

**D. Correction model — RATIFIED:** append-only supersession with one linear chain; no in-place edits/deletions.

**E. Canonicalization — RATIFIED:** RFC 8785 JSON Canonicalization Scheme for entry payload and source-value digest where supported. SHA-256 digest excludes the complete integrity object from the canonical payload. RFC 8785 and the stated digest scope are ratified here in addition to the earlier SHA-256 algorithm baseline.

**F. Manifest serialization — RATIFIED:** UTF-8 JSON Lines, one JSON object per line, LF line endings, no blank lines, deterministic ordering by source archive digest, record ID, JSON Pointer, then manifest entry ID for snapshot generation. This does not replace per-entry integrity.

**G. Evidence references and retention — RATIFIED:** stable access-controlled references; immutable/tamper-evident evidence storage; retention period and access policy to be decided by owner before operational use.

**H. Validator boundary — RATIFIED:** implement a deterministic validator only after the schema and decisions A–G are ratified. Initial tests use clearly synthetic fixtures only.

## 7. Validator error vocabulary baseline

- INVALID_JSON
- DUPLICATE_MANIFEST_ENTRY_ID
- UNSUPPORTED_MANIFEST_VERSION
- INVALID_ARCHIVE_DIGEST
- SOURCE_RECORD_NOT_FOUND
- SOURCE_POINTER_INVALID
- SOURCE_VALUE_DIGEST_MISMATCH
- REQUIRED_FIELD_MISSING
- INVALID_TIMESTAMP_FORMAT
- VERIFIED_WITHOUT_AVAILABILITY
- VERIFIED_WITHOUT_CLOCK_EVIDENCE
- VERIFIED_WITHOUT_UNCERTAINTY
- VERIFIED_WITHOUT_SUPPORTING_EVIDENCE
- CLOCK_EVIDENCE_UNVERIFIED
- CUTOFF_EQUALITY_UNRESOLVED
- CUTOFF_OVERLAP
- POST_CUTOFF
- INTEGRITY_DIGEST_MISMATCH
- DUPLICATE_ACTIVE_ASSERTION
- SUPERSESSION_TARGET_MISSING
- SUPERSESSION_CYCLE
- SUPERSESSION_BRANCH
- FIELD_CONTRACT_UNRESOLVED
- PROHIBITED_FIELD_PATH
- EVIDENCE_REFERENCE_INVALID

Error codes are diagnostic identifiers, not proof that the validator can independently establish external evidence truth.

## 8. Explicit non-effects

This proposal does not create manifest entries, timestamps, or clock evidence. It does not select numeric uncertainty maxima, approve any model input, modify v0.2 records/labels/splits, approve benchmark release, or authorize PR merge.

**Current status:** A–H design decisions ratified. The JSON Schema file remains a mechanically reviewable schema candidate until schema conformance checks and synthetic fixtures pass. No operational provenance entries exist. Model-input allowlist remains 0/55.

## 9. Implementation gate

Ratification approves the design contract, not operational deployment. Before implementation is treated as conformant, the schema representation must be checked against the ratified field/nullability rules, timestamp regex and format behavior, RFC 8785 canonicalization vectors, digest exclusion scope, JSON Pointer resolution, and supersession invariants. Synthetic fixtures only. No live manifest entries may be created without real, retained source evidence.
