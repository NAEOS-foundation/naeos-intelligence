# NEVD v0.3 Temporal Provenance Manifest — Technical Contract Proposal

**Status:** PROPOSAL — NOT RATIFIED FOR OPERATIONAL DATA  
**Parent design:** `NEVD_v0.3_TEMPORAL_PROVENANCE_MANIFEST_CONTRACT_PROPOSAL.md`  
**Source archive SHA-256:** `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Contract dialect:** JSON Lines (one JSON object per line); candidate schema dialect JSON Schema 2020-12.

## 1. Recommended contract decisions

The following are proposed defaults for owner review, not silently ratified policy:

| Decision | Recommended default | Rationale |
|---|---|---|
| Entry cardinality | One entry per source record and JSON Pointer | Makes field-level temporal eligibility explicit. |
| Durable record key | Source archive SHA-256 + source record ID + JSON Pointer | Stable across line-ending or line-order changes; archive digest binds the exact source. |
| Timestamp representation | RFC 3339 UTC, explicit `Z`, fixed microsecond precision | Avoids local-time ambiguity and inconsistent precision. |
| Availability rule | Verified `available_at_utc <= prediction_cutoff_utc` | The value must have been available at inference time. |
| Missing/conflicting provenance | Fail closed; retain as unresolved | No guessed timestamps or inferred eligibility. |
| Corrections | Append-only superseding assertion | Preserves audit history. |
| Integrity baseline | SHA-256 for source archive and canonical manifest snapshot | Detects accidental or unauthorized content changes. |
| Digital signatures | Defer until key custody and signer authority are defined | Avoids claiming trust without a managed trust root. |
| Manifest storage | Versioned immutable snapshots plus append-only change log | Supports reproducibility and correction traceability. |

## 2. Proposed entry schema

Each JSONL line represents one assertion about one field in one source record.

| Property | Type | Required | Proposed rule |
|---|---|---:|---|
| `manifest_entry_id` | string | yes | UUID; immutable assertion identity, not a model feature. |
| `manifest_version` | string | yes | SemVer contract version. |
| `source_archive_sha256` | string | yes | Lowercase 64-character SHA-256. |
| `source_record_id` | string | yes | Exact `record_id` from the bound archive. |
| `source_json_pointer` | string | yes | RFC 6901 pointer; root pointer allowed only if explicitly justified. |
| `source_value_sha256` | string/null | no | Digest of canonical source value where deterministic canonicalization is defined. |
| `source_artifact_sha256` | string/null | no | Digest of supporting external artifact. |
| `source_artifact_ref` | string/null | no | Stable resolvable reference; access-controlled as needed. |
| `producer` | object/null | no | Producer system/actor reference and type. |
| `producer_version` | string/null | no | Immutable version/build identity where applicable. |
| `event_time_utc` | string/null | no | Event occurrence time; not availability time. |
| `available_at_utc` | string/null | no | Earliest evidenced availability of this exact value to the prediction system. |
| `captured_at_utc` | string | yes | Manifest assertion capture time; never a substitute for availability. |
| `derivation_ref` | string/null | no | Reference to a versioned derivation/transformation description. |
| `evidence_refs` | array | yes | May be empty only when status is not VERIFIED. |
| `verification_status` | string | yes | VERIFIED, UNVERIFIED, CONFLICTING, MISSING, REJECTED. |
| `reviewer_ref` | string/null | no | Pseudonymous accountable reviewer/owner. |
| `field_contract_ref` | string | yes | Versioned semantic contract for this field. |
| `supersedes_entry_id` | string/null | no | Prior assertion being superseded. |
| `integrity` | object | yes | Algorithm and digest for canonical entry content; signature remains optional/pending. |

Exact JSON types, nested property definitions, nullability, and constraints must be ratified in a normative schema before live entries are accepted.

## 3. Timestamp policy proposal

1. Use UTC with explicit `Z` and exactly six fractional digits, for example `2026-12-21T12:34:56.123456Z`.
2. Reject timezone-naive timestamps, local offsets, invalid calendar values, and unsupported precision.
3. Do not round timestamps to make them pass the prediction cutoff.
4. Define the trusted clock source and clock-synchronization evidence before operational collection.
5. If clock uncertainty can cross the prediction cutoff, classify the assertion as CONFLICTING or UNVERIFIED; do not treat it as eligible.
6. `captured_at_utc` is generated at manifest capture. It records when the assertion entered the manifest, not when the original value existed.
7. If only event time is known and availability time is not evidenced, the field remains HOLD.

## 4. Canonicalization and integrity proposal

- Canonicalize JSON before hashing using RFC 8785 (JSON Canonicalization Scheme), subject to implementation compatibility tests.
- Hash the canonical entry payload excluding its own `integrity.digest` field.
- Store `integrity.algorithm = "sha-256"` and a lowercase hexadecimal digest.
- Hash each immutable manifest snapshot and record the snapshot digest in a versioned manifest index.
- Any correction creates a new entry with a new ID and a `supersedes_entry_id`; prior entries remain preserved.
- Signatures are not considered valid until the project defines trusted signer identities, key custody/rotation/revocation, verification policy, and recovery procedure.

## 5. Eligibility algorithm proposal

A field may move from HOLD to a candidate for task-specific review only if all checks pass:

1. The archive digest, record ID, and JSON Pointer resolve to exactly one source value.
2. The source value digest matches, if value hashing is enabled for that type.
3. A VERIFIED manifest entry exists and its integrity check passes.
4. Supporting evidence is accessible, immutable or integrity-bound, and supports the asserted availability time.
5. `available_at_utc` is present and not later than the task's prediction cutoff.
6. Producer and derivation evidence rule out post-cutoff and post-label construction.
7. The field semantic contract, null/absent semantics, and task-specific leakage review are approved.
8. The field is not a prohibited target, direct proxy, identifier, or evaluation-only field.

Passing these checks permits reconsideration only; it does not automatically approve the field as a model input.

## 6. Validator requirements

A future validator should fail closed on:
- invalid JSONL, duplicate manifest entry IDs, unsupported manifest versions;
- malformed archive digests, unresolved record IDs or JSON Pointers;
- duplicate active assertions for the same archive/record/path without explicit supersession;
- malformed or timezone-naive timestamps;
- `VERIFIED` entries without required supporting evidence or availability time;
- availability after cutoff or uncertainty overlapping cutoff;
- invalid canonical entry hashes;
- supersession cycles, missing superseded entries, or attempts to erase history;
- prohibited field paths or unresolved field-contract references.

Validator output must report counts and stable entry references, not disclose free-text evidence or sensitive artifact contents.

## 7. Operational boundary

No live manifest should be populated until the owner ratifies:
- entry cardinality and required/null fields;
- timestamp precision, trusted clock source, and uncertainty policy;
- canonicalization implementation and digest scope;
- artifact-reference rules and evidence access controls;
- signer requirements or explicit acceptance of digest-only integrity;
- reviewer identity and approval authority;
- retention, correction, and supersession rules.

No field is approved as a model input by this proposal. The current allowlist remains empty (0/55). Source archive, source records, labels, and split assignments remain unchanged.

## 8. Ratification checklist

- [ ] Approve one-entry-per-record-field cardinality.
- [ ] Approve RFC 3339 UTC with fixed microsecond precision.
- [ ] Approve trusted clock and clock-uncertainty policy.
- [ ] Approve RFC 8785 canonicalization and SHA-256 integrity baseline.
- [ ] Decide whether digital signatures are mandatory before operational use.
- [ ] Approve required/nullability rules and normative JSON Schema.
- [ ] Approve reviewer accountability, retention, and supersession policy.
- [ ] Authorize implementation of validator only after schema ratification.

**Current status:** design proposal only; no provenance assertions or timestamps have been created.
