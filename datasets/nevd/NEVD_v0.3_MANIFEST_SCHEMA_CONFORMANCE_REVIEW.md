# NEVD v0.3 Manifest Schema — Mechanical Conformance Review

**Status:** STANDARD VALIDATOR ADOPTED; CI verification pending.  
**Reviewed against:** owner-ratified manifest contract A–H, 2026-12-22.  
**Scope:** JSON Schema representation and synthetic-only validation. No operational manifest entries and no source-data changes.

## 1. Validator implementation decision

The previous custom checker was a bounded keyword interpreter, not a general Draft 2020-12 implementation. Its implementation surface could drift from the specification and had previously missed root-level conditional evaluation. It has been replaced with the maintained `python-jsonschema` implementation:

- Dependency: `jsonschema[format-nongpl]==4.26.0`, pinned in `scripts/requirements-nevd-validator.txt`.
- Validator: `Draft202012Validator`, selected explicitly rather than relying on automatic draft inference.
- Schema meta-validation: `Draft202012Validator.check_schema(schema)` runs before instance validation.
- Format assertions: explicit `FormatChecker()` is passed to the validator; the checker fails closed if required `date-time` or `uuid` format checkers are unavailable.
- Schema regex remains responsible for the canonical six-fractional-digit UTC-Z timestamp serialization. The date-time format assertion separately checks calendar/time validity.
- No operational manifest is consumed by CI; self-tests use synthetic fixtures only.

The selected library documents full Draft 2020-12 support. JSON Schema format checks are not enabled merely by declaring `format`; they are explicitly activated by the validator configuration.

## 2. Synthetic fixture coverage

The self-test now includes positive and negative cases for:

1. VERIFIED entry satisfying the conditional requirements.
2. Non-VERIFIED entry with explicit nullable fields.
3. Missing required top-level property.
4. Malformed archive and source-value SHA-256 values.
5. Timestamp with wrong fractional precision.
6. Impossible calendar date.
7. Timestamp using a non-canonical UTC offset.
8. VERIFIED entry with UNKNOWN producer.
9. VERIFIED entry missing availability time, clock evidence, uncertainty, or evidence references.
10. Incomplete uncertainty object and negative uncertainty bound.
11. Invalid UUID.
12. Invalid JSON Pointer escape and root pointer.
13. Unexpected top-level and nested properties.

The test output records each expected/actual result and fails the workflow on any mismatch.

## 3. Workflow and dependency controls

- The NEVD validation workflow installs the exact pinned validator dependency before running the synthetic self-test.
- The dependency manifest is included in the workflow path filters.
- No third-party action or new permission is introduced by this change.
- Dependency installation is network-dependent and must be confirmed by the actual GitHub Actions run; a committed dependency pin is not evidence that CI passed.

## 4. Remaining validator-only invariants

Passing JSON Schema validation does not establish:

1. RFC 8785 canonicalization and SHA-256 digest correctness over the ratified payload scope, excluding the complete `integrity` object.
2. Resolution of archive digest + exact record ID + JSON Pointer to exactly one source value, or source-value digest equality.
3. Evidence-reference safety, access control, immutability, retention, or external evidence authenticity.
4. Trusted-clock source verification, uncertainty interval classification, cutoff equality, or fail-closed clock-health behavior.
5. Append-only supersession graph invariants: target existence, single linear successor, no cycles/branches, and one active assertion per logical source key.
6. Semantic field contract, derivation lineage, post-cutoff/post-label construction checks, or field-level model-input approval.

These remain separate implementation and evidence gates. The schema validator must not claim to verify them.

## 5. Disposition and safety boundary

- **Schema validation:** implemented with a standard Draft 2020-12 validator; CI evidence pending until a run is observed.
- **Operational manifest:** not authorized; do not create real entries or timestamps.
- **Dataset:** v0.2 archive, records, labels, and splits remain immutable.
- **Model-input allowlist:** remains 0/55.
- **Benchmark release / PR merge:** not approved.
- **PR #93:** remains draft/open pending independent review and all required gates.

## 6. Historical correction record

The earlier bounded checker correction at `0aad9730921ccb3ae0fe74ae713c7a32bcf001cc` added a manual `allOf` evaluator and negative VERIFIED fixtures. That implementation is superseded by the standard validator in this change. Its earlier CI status was not available at inspection time and is not treated as passing evidence.
