# NEVD v0.3 — P0.3 Tier A Source Evidence Qualification

**Status:** EXECUTED — SOURCE EVIDENCE NOT LOCATED; 12 TIER A CANDIDATES HOLD; OWNER DISCOVERY BLOCKED  
**Date:** 2026-12-22  
**Task:** Predict `label.validity` (VALID / INVALID / INDETERMINATE)  
**Source baseline:** immutable NEVD v0.2 archive SHA-256 `611d94ccee5b60c9333e9d38ec48e41dc03b91b1e02869abf2ca6401bf82a073`  
**Related:** `NEVD_v0.3_P0_2_CANDIDATE_FEATURE_QUALIFICATION.md`; ratified prediction-time and temporal-provenance policies.

## 1. Executive result

A repository-level source-evidence search was performed for all 12 Tier A paths explicitly enumerated in the P0.2 candidate-by-candidate table. No field-specific producer contract, source-of-truth reference, per-value provenance record, or timestamp/clock evidence was located in the inspected repository materials. The corrected P0.2 detailed register contains exactly 12 Tier A paths, 8 Tier B paths, and 3 Tier C paths (23 nested HOLD leaves total). The former count of 13 Tier A fields was a documentation counting error; there is no unidentified thirteenth path.

The repository contains general architecture and configuration documentation, but those documents do not bind any of the 12 enumerated NEVD values to a named producer, immutable source event, exact artifact, or pre-cutoff availability assertion. General descriptions of runtime configuration are not provenance evidence for a dataset field.

**Disposition: 12 NOT LOCATED / HOLD; 0 VERIFIED; 0 eligible. P0.4.1 repository owner discovery found no accountable source owner for any of the 12 paths; all 12 are OWNER_NOT_IDENTIFIED and no request was dispatched. Model-input allowlist remains empty.**

“Not located” means not found in the repository evidence inspected for this qualification. It does not prove that evidence does not exist in external systems, build services, source-control history, artifact stores, or operator records. No external systems were queried and no provenance was inferred from field names.

## 2. Candidate evidence register

| Candidate field | Producer/source evidence | Temporal evidence | Required evidence request | Current disposition |
|---|---|---|---|---|
| `evidence.artifact_digest` | Not located | Not located | Exact artifact URI/ref; digest algorithm; producer; immutable artifact creation record; value availability proof; duplicate/cross-split analysis | HOLD |
| `evidence.provenance` | Not located | Not located | Provenance schema; originating system; source event; transformation/derivation chain; evidence of pre-cutoff availability | HOLD |
| `execution.build_attestation` | Not located | Not located | Attestation statement and predicate; issuer identity/trust root; signature verification; issued-at and available-at evidence; null semantics | HOLD |
| `execution.build_identity` | Not located | Not located | Build system and immutable build/run reference; producer contract; event log; value derivation; availability and clock evidence | HOLD |
| `execution.test_build_identity` | Not located | Not located | Test pipeline contract; immutable test-build artifact; build-to-test lineage; producer and timestamps; proof independent of test outcome/label | HOLD |
| `execution.test_identity` | Not located | Not located | Normative meaning; identifier scope/cardinality; source registry; producer; creation and availability proof; split/memorization analysis | HOLD |
| `environment.configuration_digest` | Not located | Not located | Exact configuration artifact; canonicalization/version; digest producer; immutable config snapshot; capture/availability times; class/template fingerprint analysis | HOLD |
| `environment.runtime` | Not located | Not located | Controlled vocabulary; runtime detector/source; collection point; producer version; timestamp/clock evidence; class/split shortcut analysis | HOLD |
| `environment.runtime_version` | Not located | Not located | Version source and parser; collection stage; immutable runtime/build record; timestamp/clock evidence; proof it predates cutoff | HOLD |
| `dependency.contract_id` | Not located | Not located | Contract registry and immutable record; ID assignment semantics; owner/producer; creation/availability time; registry history; identifier leakage test | HOLD |
| `dependency.declared_version` | Not located | Not located | Original dependency manifest/lock input; source commit or event; parser/version; producer; availability proof; absent/null semantics | HOLD |
| `dependency.resolved_version` | Not located | Not located | Resolver identity/version; resolution log; lockfile or registry response; event and availability times; proof resolution predates cutoff | HOLD |

No evidence reference, timestamp, uncertainty bound, clock identity, or manifest entry has been fabricated or populated.

## 3. Repository evidence inspected

The repository search found general documentation such as:

- `docs/specifications/CONFIGURATION-SPECIFICATION.md`
- `docs/architecture/SYSTEM-ARCHITECTURE.md`
- `README.md`

These describe application configuration/runtime architecture at a general level. They do not define the producer, source of truth, value lineage, or temporal availability of the NEVD Tier A field values. They therefore cannot qualify any candidate.

The NEVD materials inspected include the P0.2 candidate register, semantic profile, and temporal provenance manifest technical contract. They explicitly establish that the current archive/profile does not provide per-field availability timestamps or trusted-clock evidence. These are gap statements, not substitutes for source evidence.

## 4. Required evidence packet per field

Before a candidate can be reconsidered, the accountable source owner must provide:

1. **Semantic contract:** exact meaning, type, allowed values, null/absent/empty semantics, and accountable owner.
2. **Producer identity:** named system/component and immutable producer version/build; actor identity where relevant.
3. **Source-of-truth reference:** stable, access-controlled reference to the exact source record/artifact/event.
4. **Value binding:** proof that the referenced source produced the exact value in the NEVD record; source-value digest where supported.
5. **Temporal proof:** distinct `event_time_utc`, `available_at_utc`, and `captured_at_utc` assertions as applicable.
6. **Clock evidence:** clock/source ID, synchronization state, measured offset and uncertainty/error bound, measurement time, retained evidence reference, and collector identity for capture.
7. **Derivation proof:** transformation code/version and lineage; evidence the value was not generated by label assignment, adjudication, downstream verification, or post-outcome processing.
8. **Leakage review:** value, missingness, identifier, scenario/template, artifact duplication, source lineage, split, and time-based leakage tests.
9. **Owner decision:** explicit versioned approval for the exact field and task boundary.

Under the ratified cutoff policy, only a fully evidenced PRE_CUTOFF assertion can proceed to field-specific leakage review. CUTOFF_OVERLAP, UNVERIFIED, conflicting evidence, missing availability proof, and point-estimate equality to cutoff remain blocked. Passing provenance checks is necessary but not sufficient for feature approval.

## 5. Decision and next gate

- Tier A: exactly 12 paths are enumerated in the corrected P0.2 register; all 12 remain HOLD and OWNER_NOT_IDENTIFIED. No thirteenth path is outstanding.
- Tier B and Tier C: unchanged; remain HOLD.
- Approved model inputs: 0.
- No projection builder, training, or benchmark scoring is authorized.
- NEVD v0.2 archive, records, labels, and split assignments remain unchanged.
- No operational provenance manifest entries or real timestamps were created.
- PR #93 remains draft/open and unmerged.

**Next gate:** identify actual source owners from the authoritative dataset-generation pipeline, source manifest, or source-system ownership registry, as documented in `NEVD_v0.3_P0_4_1_SOURCE_OWNER_DISCOVERY.md`. Only then dispatch the P0.4 evidence packets. Do not infer a producer or synthesize provenance. Once evidence is supplied, qualify one field at a time against the ratified temporal contract and leakage controls.
