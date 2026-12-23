# NEVD v0.3 Manifest Schema — Mechanical Conformance Review

**Status:** STANDARD VALIDATOR AND SYNTHETIC SUPERSESSION GRAPH TESTS PASS CI.  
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

The test output records each expected/actual result and fails the workflow on any mismatch. Verified on commit `b575d2475b4979ab01a9024de4ed732caf1b6183`: 20/20 schema fixtures and 10/10 supersession graph fixtures passed in NEVD Dataset Validation run #51008131207.

## 2A. Cross-entry supersession graph fixtures

A synthetic-only graph check now exercises the owner-ratified append-only linear-chain rules. It uses the logical source key:

`(source_archive_sha256, source_record_id, source_json_pointer)`

The checker verifies:
- unique `manifest_entry_id` values;
- each non-null supersession target exists;
- no self-reference or cycle;
- a supersession edge cannot cross logical source keys;
- no predecessor has more than one successor;
- exactly one root and one active head exist per logical source key;
- all entries for a logical source key form one connected chain.

Ten graph fixtures cover a valid single-entry chain, a valid multi-entry chain, missing targets, self-cycles, two-entry cycles, branching, cross-key edges, duplicate IDs, disconnected chains, and independent source keys. These are synthetic fixtures only; the CLI does not read or authorize a real operational manifest as part of this test.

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
5. Supersession graph invariants now have a synthetic-only implementation and fixture coverage; this does not establish real manifest correctness or operational authorization.
6. Semantic field contract, derivation lineage, post-cutoff/post-label construction checks, or field-level model-input approval.

These remain separate implementation and evidence gates. The schema validator must not claim to verify them.

## 5. Disposition and safety boundary

- **Schema and graph self-tests:** 20/20 schema fixtures and 10/10 supersession graph fixtures passed in NEVD Dataset Validation run #51008131207 on commit `b575d2475b4979ab01a9024de4ed732caf1b6183`.
- **Operational manifest:** not authorized; do not create real entries or timestamps.
- **Dataset:** v0.2 archive, records, labels, and splits remain immutable.
- **Model-input allowlist:** remains 0/55.
- **Benchmark release / PR merge:** not approved.
- **PR #93:** remains draft/open pending independent review and all required gates.

## 6. Historical correction record

The earlier bounded checker correction at `0aad9730921ccb3ae0fe74ae713c7a32bcf001cc` added a manual `allOf` evaluator and negative VERIFIED fixtures. That implementation is superseded by the standard validator in this change. Its earlier CI status was not available at inspection time and is not treated as passing evidence.


## 7. CI execution record — supersession fixtures

- Commit: `b575d2475b4979ab01a9024de4ed732caf1b6183`.
- Workflow: [NEVD Dataset Validation run #51008131207](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/51008131207).
- Overall result: `completed / success`.
- Draft 2020-12 schema fixtures: 20 passed, 0 failed.
- Supersession graph fixtures: 10 passed, 0 failed.
- Archive validator, structural inventory, nested inventory, observed-shape validation, semantic profile, dependency installation, synthetic self-tests, and artifact publication: successful.
- An earlier run on commit `e2b010d8c2be21556783628546783106cbcefb96` failed because of a literal newline escape in the newly added self-test call. The syntax defect was corrected in `b575d2475b4979ab01a9024de4ed732caf1b6183`; the successful run above verifies the correction.

This CI result is limited to the stated synthetic and read-only workflow scope. It is not evidence of operational manifest validation or external provenance truth.

## 8. P4 internal adversarial review — supersession graph

**Review type:** internal adversarial code review; not an external third-party audit.  
**Review target:** `scripts/nevd_manifest_schema_check.py` at commit `1bb354b92251f5a37896e68f86ad552c84fa9a29`.

### Findings and remediation

1. **Malformed logical-source keys could raise an uncaught exception.** The previous edge-validation path called `logical_source_key()` before the guarded grouping block. An entry missing a key member could therefore abort graph validation rather than produce a deterministic invalid result. The function now validates all three key members as non-empty strings before graph construction and reports invalid entries as errors.
2. **Recursive cycle detection could hit Python's recursion limit.** A long but valid linear chain could raise `RecursionError` even though it satisfied the contract. Cycle traversal is now iterative. A 1,200-entry synthetic linear chain is included as a regression fixture.
3. **Malformed non-object entries were not handled explicitly.** Graph validation now reports a non-object entry as invalid rather than raising on `.get()`.

### Additional synthetic regression fixtures

- Missing logical-source key fails closed.
- A 1,200-entry linear chain validates without recursion.
- Existing fixtures continue to cover missing targets, self/two-entry cycles, branching, cross-key edges, duplicate IDs, disconnected chains, and independent source keys.

The P4 patch is recorded at commit `98616553661454b076beb127db6ad82438e4bab6`. Dedicated NEVD Dataset Validation run [#51008820343](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/51008820343) completed successfully on documentation-updated head `97e7da1689ae06eb559edb3d4c954ffb340b1607`; logs show 12/12 supersession graph fixtures passed, including the 1,200-entry chain and malformed-key regression. The review does not claim external independence, operational-manifest validation, or provenance authenticity.

### Residual boundaries

- The graph function is still a helper used by synthetic self-tests; it is not wired into a reader for an operational JSONL manifest.
- Callers must still perform Draft 2020-12 schema validation before treating entries as structurally conformant.
- Duplicate IDs are reported as invalid; no attempt is made to choose a canonical duplicate.
- No real manifest entries, timestamps, clock evidence, or source-data modifications were created.


### CI evidence — P4 regressions

- Workflow: [NEVD Dataset Validation run #51008820343](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/51008820343).
- Head commit: `97e7da1689ae06eb559edb3d4c954ffb340b1607`.
- Result: `completed / success`.
- Draft 2020-12 schema fixtures: 20/20 passed.
- Supersession graph fixtures: 12/12 passed.
- Regression evidence includes the malformed logical-source-key rejection and 1,200-entry linear chain.
- This is dedicated dataset-validation CI evidence. General Go CI runs for this head were still in progress when inspected; no all-checks-green claim is made here.

## 9. P5 — RFC 8785 canonicalization and SHA-256 integrity

**Status:** implemented for synthetic fixtures; operational verification remains unauthorized.

### Implementation

- Pinned `rfc8785==0.1.4` (Trail of Bits, Apache-2.0, pure-Python JCS implementation).
- Canonical bytes are UTF-8 bytes returned by the library; the validator does not substitute ordinary sorted-key JSON serialization.
- Entry integrity payload is a deep copy of the entry with the complete top-level `integrity` object removed.
- Entry digest is lowercase SHA-256 over those canonical bytes.
- Source-value digest helper computes SHA-256 over the canonical JSON value supplied to it. Resolving the archive/record/JSON Pointer to obtain that value is not implemented here.
- Verification fails closed for missing integrity object, unsupported algorithm, malformed digest shape, canonicalization errors, or digest mismatch.

### Synthetic fixtures

Six P5 cases are included:
1. Object property ordering.
2. ECMAScript-compatible number serialization.
3. UTF-8 Unicode values.
4. Valid entry integrity.
5. Payload tampering detected.
6. Complete integrity object excluded from digest scope.

Expected canonical byte strings and SHA-256 values are fixed in the test code. No digest is generated from or asserted about the real NEVD v0.2 archive or its records.

### Boundaries

- JCS serialization and SHA-256 calculation are implemented and tested only for supplied JSON-compatible values.
- This does not prove that a source JSON Pointer resolves to the correct archive value.
- It does not authenticate the producer, reviewer, clock source, evidence reference, or assertion author.
- It does not verify external evidence storage, signatures, or operational JSONL snapshots.
- No live manifest entries/timestamps/clock evidence created; v0.2 remains unchanged; model-input allowlist remains 0/55.

### P5 CI correction record

The first P5 validation attempt installed both pinned dependencies successfully but stopped at Python parsing because the UTF-8 expected-output fixture used a non-ASCII bytes literal. The fixture was corrected to encode the Unicode string explicitly as UTF-8 in commit `644070d84afd3452f7423709c90b379f24db112e`. This was a test-source defect, not a canonicalization mismatch. The corrected-head NEVD Dataset Validation run is pending at the time of this record; no P5 pass is claimed until that run completes successfully.


## 10. Current-head CI reconciliation — 2026-12-23

The earlier P5 correction note above is historical. The corrected validator and all synthetic-only self-tests have since passed on the current PR head:

- PR head: `3250b262ffca0ad65089da62d2bc3e4e06f0a87b`.
- NEVD Dataset Validation: [run 51260572636](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/51260572636) — SUCCESS.
- General CI: [run 51260572711](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/51260572711) — SUCCESS.
- Draft 2020-12 manifest schema fixtures: 20/20 passed.
- Synthetic supersession graph fixtures: 12/12 passed, including missing-key rejection and the 1,200-entry linear chain.
- RFC 8785 / SHA-256 fixtures: 6/6 passed.
- Structural audit: 1,500 records, zero parse errors, all seven declared structural checks passed. A separate negative regression test confirms an invariant failure returns non-zero.
- Dependency installation: the 20-distribution SHA-256 lock passed under the explicitly checked CPython 3.14 / Linux x86_64 runtime with `--require-hashes --only-binary=:all:`.
- Artifact [17632208302](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/51260572636) was downloaded and inspected: six aggregate/report files, no row-level review queue. ZIP SHA-256: `76b0cb8f355c7c4494538965aa233b106d82e368dd54ff8d73199afdfb373997`.

These results supersede the pending status in the historical P5 correction record for the current PR head. They remain synthetic/read-only validation evidence only: no operational manifest entries, verified external provenance, semantic label approval, model-input qualification, benchmark release, or PR merge is authorized.
