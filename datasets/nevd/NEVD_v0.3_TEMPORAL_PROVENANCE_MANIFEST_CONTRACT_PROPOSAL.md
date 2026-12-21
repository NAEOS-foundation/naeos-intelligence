# NEVD v0.3 Temporal Provenance Manifest Contract — Proposal

**Status:** PROPOSAL — NOT NORMATIVE; OWNER-RATIFIED DESIGN DIRECTION, FIELD CONTRACT DETAILS PENDING  
**Applies to:** immutable NEVD v0.2 source archive  
**Source archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Benchmark target:** `label.validity` (VALID / INVALID / INDETERMINATE), conditionally ratified  
**Prediction-time policy:** temporary audit policy ratified; no input fields approved

## 1. Ratified design direction

The dataset owner approved using a **separate immutable temporal-provenance manifest** as the authoritative source for field-level temporal provenance, while keeping the original v0.2 records and archive unchanged.

This approval establishes the storage approach only. It does not approve a concrete manifest schema, populate provenance facts, approve model inputs, or authorize benchmark release.

## 2. Immutability and source binding

- Do not rewrite, normalize in place, or append timestamps to the source JSONL records.
- Do not rebuild or replace the source ZIP as part of provenance collection.
- Every manifest entry MUST bind to the exact source archive SHA-256 and a stable record identity.
- Use `record_id` together with the archive digest as the record key. A JSON Pointer (RFC 6901) identifies the field within that record.
- A source line number may be retained as a navigation hint only; it MUST NOT be the sole durable identity.
- If a source artifact is external, bind it by immutable artifact digest and a resolvable reference where access controls permit.

## 3. Proposed entry model

One entry represents one field path in one source record. The following fields are proposed; exact types, requiredness, canonicalization, and versioning remain subject to owner ratification.

| Field | Meaning |
|---|---|
| `manifest_version` | Version of this manifest contract. |
| `source_archive_sha256` | Exact source archive digest. |
| `source_record_id` | Stable record identifier within that archive. |
| `source_json_pointer` | RFC 6901 pointer to the field value. |
| `source_artifact_sha256` | Digest of the evidence/source artifact, when applicable. |
| `source_artifact_ref` | Immutable or resolvable evidence reference, when permitted. |
| `producer` | System or actor that created the source value/evidence. |
| `producer_version` | Producer/build/version identity, when applicable. |
| `event_time_utc` | When the represented event occurred; not when the system learned of it. |
| `available_at_utc` | Earliest evidenced time the exact value/evidence was available to the prediction system. |
| `captured_at_utc` | When the provenance assertion was captured into this manifest. |
| `derivation` | Bounded description or reference to transformations that produced the value. |
| `evidence_refs` | Evidence references supporting the temporal assertion. |
| `verification_status` | Proposed controlled state: VERIFIED, UNVERIFIED, CONFLICTING, MISSING, or REJECTED. |
| `reviewer_ref` | Pseudonymous accountable reviewer/owner reference. |
| `contract_version` | Version of the source-field semantics contract used. |
| `integrity` | Digest/signature metadata for manifest-entry integrity, if ratified. |

No timestamp, producer, artifact, reviewer, or verification fact may be fabricated. Unknown values remain explicitly unknown and cannot satisfy the prediction-time gate.

## 4. Temporal semantics

- `event_time_utc` describes when the event represented by the evidence happened.
- `available_at_utc` describes when the exact value, in the form consumed by the model, became available to the prediction process.
- `captured_at_utc` describes when the manifest assertion was recorded. It MUST NOT be substituted for event or availability time.
- All timestamps should use RFC 3339 UTC with an explicit `Z` offset and a ratified precision policy.
- A field can be considered temporally eligible only when its verified `available_at_utc` is less than or equal to the task's prediction cutoff, and the evidence establishes that the value was not backfilled or derived from post-cutoff information.
- Event time alone does not prove availability time.

## 5. Fail-closed rules

A field remains HOLD / excluded when any of the following applies:

1. No matching manifest entry exists.
2. The source archive digest, record ID, or JSON Pointer does not resolve exactly.
3. Availability time is missing, contradictory, unverifiable, or after the prediction cutoff.
4. Evidence is mutable, inaccessible, or cannot be tied to the asserted value.
5. Producer or derivation provenance is insufficient to rule out post-label or post-decision derivation.
6. The manifest integrity check fails, where integrity protection has been ratified and applied.
7. The field's semantic contract, null/absent behavior, or label-leakage assessment is unresolved.

No fallback to guessed timestamps, file modification times, commit times, annotation times, or `captured_at_utc` is permitted.

## 6. Integrity and auditability

The manifest should be append-only and versioned. Corrections should create superseding assertions that preserve the prior entry and explain the correction; they must not silently overwrite history.

The owner must decide whether to require:
- canonical serialization and a manifest-level SHA-256;
- per-entry hashes or a Merkle root;
- digital signatures and the trusted key/identity lifecycle;
- trusted clock source and timestamp precision;
- retention, access control, and redaction rules.

Until those decisions are ratified, integrity fields are design placeholders, not claims that signatures or trusted timestamps exist.

## 7. Relationship to the benchmark

- `label.*`, `claim.expected`, `change_event.changed`, identifiers, and evaluation metadata remain excluded from initial model inputs under the temporary audit policy.
- The manifest is audit/provenance metadata, not an automatic feature source.
- A manifest entry can establish temporal availability only; it does not establish semantic validity, evidence sufficiency, causal relevance, or freedom from target leakage.
- Candidate fields remain HOLD until a field-specific evidence review and leakage assessment are completed.
- Current approved model-input count remains **0 of 55 observed paths**.

## 8. Decisions still required before operational use

1. Ratify the entry cardinality: one entry per record-field (recommended) or artifact-level provenance with explicit coverage rules.
2. Ratify required versus nullable fields and exact JSON types.
3. Define timestamp precision, clock authority, and handling of clock skew.
4. Define immutable artifact reference format and evidence access controls.
5. Choose integrity controls: archive/manifest digest, per-entry digest, signature, or a combination.
6. Define producer/reviewer identity representation and accountability.
7. Define conflict resolution, supersession, and retention policy.
8. Approve the manifest schema and validator before collecting live entries.

## 9. Non-goals and current status

This proposal does not create manifest entries because no authoritative timestamps or external evidence have been supplied or verified. It does not alter the v0.2 ZIP, JSONL records, labels, or split assignments. It does not approve any model feature, human annotation, benchmark release, or PR merge.

**Current decision:** separate immutable manifest approach approved by owner; detailed contract and operational evidence remain pending.
