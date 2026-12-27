# NEVD v0.3 — Clock Evidence Remediation and Safe Implementation Plan

**Status:** Execution plan; does not ratify numeric uncertainty limits or approve operational provenance entries.  
**Purpose:** Remove the temporal-provenance blocker incrementally without weakening the owner-ratified fail-closed policy.

## 1. Recommended solution

Proceed on two independent tracks:

- **Track A — Build the provenance control plane:** finalize the manifest schema, canonicalization rules, validation logic, evidence-reference model, and audit outputs using synthetic fixtures only. This work must not create claims about real timestamps or approve dataset fields.
- **Track B — Onboard real clock sources incrementally:** identify one actual producer/collector at a time, collect its configuration and telemetry, independently review the evidence, then propose a source-class uncertainty maximum for owner ratification.

A source that has not completed Track B remains UNVERIFIED and cannot establish pre-cutoff availability. Track A may proceed without pretending that any source has passed Track B.

## 2. Stage plan and gates

### Stage 0 — Preserve current baseline

- Keep the v0.2 archive, records, labels, and split assignments immutable.
- Keep the model-input allowlist empty (0/55).
- Keep PR #93 draft/open; do not merge without explicit owner authorization.
- Treat all unknown source clocks and uncertainty bounds as UNVERIFIED.

**Exit evidence:** repository digest and existing audit reports remain unchanged; no fabricated operational manifest rows.

### Stage 1 — Finalize manifest contract (design only)

Resolve and document:
- exact JSON types, required/nullability rules, and enums;
- immutable key: archive SHA-256 + record ID + RFC 6901 JSON Pointer;
- timestamp roles and canonical RFC 3339 UTC microsecond serialization;
- canonicalization algorithm and digest scope;
- evidence references, access controls, retention, append-only supersession;
- verification status and stable error codes;
- explicit cutoff equality precedence.

**Gate:** owner ratifies the normative schema/contract before operational validator enforcement or live entries.

### Stage 2 — Build validator against synthetic fixtures

Implement only after Stage 1 ratification. Use synthetic fixtures to test:
- valid and invalid timestamp serialization;
- trusted/untrusted clock evidence states;
- interval classification and exact-cutoff equality;
- missing, contradictory, stale, or malformed telemetry references;
- archive/record/JSON Pointer binding;
- digest mismatch and canonicalization edge cases;
- duplicate active assertions and supersession integrity;
- fail-closed behavior and stable machine-readable reports.

Synthetic fixtures must be visibly marked synthetic and must never be represented as evidence about production or dataset source clocks.

**Gate:** tests prove deterministic fail-closed behavior; no real provenance assertions are admitted.

### Stage 3 — Identify actual source systems

Start with the system that records the evidence value's **availability to the prediction process**, because event time and manifest capture time cannot substitute for availability time.

For each real source, record:
- owner and deployment scope;
- timestamp role and clock domain;
- implementation/configuration version and upstream time authority;
- authentication/synchronization mode and live sync state;
- offset, uncertainty, measurement method, units, and observation period;
- monitoring coverage, gaps, holdover, drift, rollback, restart, and correction behavior;
- timestamp resolution and serialization;
- retained telemetry/audit references and SHA-256 digests.

Do not infer a source from GitHub Actions, repository metadata, file timestamps, or the developer workstation unless that exact system is proven to be the producer for the timestamp role under review.

**Gate:** source inventory is complete and independently reviewable. Until then, the source remains UNVERIFIED.

### Stage 4 — Propose source-class uncertainty maxima

For each precisely scoped source class:
- distinguish guaranteed bounds from observed maxima and statistical estimates;
- include measurement-instrument uncertainty;
- account for deployment variation and degraded/holdover states;
- define monitoring and automatic rejection when evidence falls outside the bound;
- propose a numeric maximum only when supported by the retained evidence.

**Gate:** owner explicitly ratifies each source-class maximum. No universal tolerance is inferred.

### Stage 5 — Controlled operational pilot

After the schema and source-class policy are ratified:
- generate a small, owner-approved manifest pilot for explicitly selected records/fields;
- retain evidence references and digests;
- run validator in report-only mode first;
- independently inspect failures and provenance chains;
- do not change v0.2 records or labels;
- do not approve model inputs automatically from validator success.

**Gate:** pilot evidence is reproducible and reviewed; field-specific eligibility requires separate semantic, leakage, and owner approval.

### Stage 6 — Field-level eligibility review

For each candidate field:
- prove exact source-value binding;
- prove availability no later than the prediction cutoff under the ratified interval and equality policies;
- verify producer/derivation chain and exclude post-label construction;
- approve semantic meaning, null/absent behavior, and task-specific leakage safety;
- record an explicit owner decision.

**Gate:** only individually approved fields enter a task-specific allowlist. Current allowlist remains empty.

## 3. Immediate execution order

1. Complete and ratify the normative manifest schema.
2. Build synthetic-only validator and CI coverage.
3. Obtain actual source inventory and telemetry from the responsible system owner.
4. Evaluate one source class at a time.
5. Submit evidence-backed numeric maximum proposals for owner ratification.
6. Run a small operational pilot only after the preceding gates pass.

## 4. What is needed from the system owner

To begin Track B, provide one of the following for the actual evidence producer/collector:
- sanitized time-sync configuration and version;
- sanitized offset/uncertainty telemetry export with units and measurement period;
- monitoring/holdover/rollback evidence;
- or a technical owner and system identifier so the evidence can be requested from the correct source.

Do not provide passwords, API tokens, private keys, NTS cookies, credentials, or other secrets. Redact hostnames/IPs if needed, but retain stable pseudonymous source IDs and enough configuration detail to verify the clock domain.

If no source evidence can be obtained yet, continue Track A and keep all affected evidence UNVERIFIED.

## 5. Non-negotiable controls

- No invented timestamps, clock sources, uncertainty values, or telemetry.
- No use of file modification time, Git commit time, ZIP ordering, or manual estimates as substitutes.
- No dataset archive/record/label/split mutation.
- No automatic model-input approval.
- No merge or benchmark release authorization.
- No numeric source-class maximum before evidence and explicit owner ratification.

## 6. Current baseline

- Actual clock sources with evidence: **0**.
- Numeric source-class uncertainty maxima ratified: **0**.
- Operational provenance entries: **0**.
- Model-input fields approved: **0/55**.
- Benchmark release approved: **No**.
