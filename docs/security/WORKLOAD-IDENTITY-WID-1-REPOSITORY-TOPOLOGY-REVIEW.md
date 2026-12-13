# WID-1 Repository and Runtime Topology Cross-Check

**Document ID:** NAEOS-SEC-WID-RT-001  
**Version:** 0.1.0  
**Status:** Maintainer evidence review — design-only; independent security review pending  
**Review date:** 2026-12-13  
**Repository baseline:** `main` at `42693b89599595a4e4ba5818b2e1ff9c84c60a1c`  
**WID-1 head reviewed:** `a86929bb5eebfaa85c8e8a7892c6cfb229225ed3`

> This is a repository-level cross-check, not a production topology attestation. It does not authorize implementation, credentials, key generation, database changes, deployment, or governed execution.

## 1. Executive result

WID-1 correctly identifies trust boundaries that are not yet represented by the current runtime. The repository currently exposes one generic HTTP authentication boundary backed by an RS256 JWKS verifier. It does not contain a dedicated NAEOS workload issuer, workload registry, workload token verifier, or typed workload principal path.

The review found concrete compatibility gaps that must be resolved before WID-2 can be treated as an implementation-ready contract:

1. The current human verifier falls back from an empty `client_id` to `sub`, contrary to the recorded IAM decision that `client_id` is separate and must not fall back to the canonical human subject.
2. The current principal contains only `ClientID` and scopes; it does not preserve a typed principal kind, verified issuer/subject tuple, token ID, grant version, or audience as immutable authorization context.
3. The current verifier accepts `scope` and `scopes` directly from the JWT claims. No workload registry/grant authority is connected to that verifier path.
4. The current verifier accepts an audience array containing the configured audience. WID's ratified workload profile requires one exact service audience per token; this is a workload-profile requirement and must not be retroactively applied to human tokens without an ADR decision.
5. The current verifier does not enforce the proposed workload profile's required `iat`, `jti`, `typ`, `naeos_principal_type`, `naeos_capabilities`, or `naeos_grant_version`, nor a workload maximum lifetime.
6. The application has one environment-driven human JWKS verifier configuration (`NAEOS_AUTH_ISSUER`, `NAEOS_AUTH_AUDIENCE`, `NAEOS_AUTH_JWKS_URL`). No separate workload issuer/verifier configuration is present in the inspected startup path.
7. Protected API routes share the same `Authenticator`; there is no separate human/workload route policy or dedicated workload verifier.
8. No workload registry, grant-version store, authoritative token/workload revocation lookup, or workload issuance audit path was found in the inspected runtime modules.

These findings confirm that the WID-1 separation requirement is grounded in current code. They do not by themselves prove an exploitable bypass in every deployment.

## 2. Evidence reviewed

| Area | Repository evidence | Observation |
|---|---|---|
| Human auth boundary | `internal/httpapi/auth.go` | Generic `TokenVerifier`; principal is `ClientID` plus scopes |
| Human JWT verifier | `internal/httpapi/jwks_verifier.go` | RS256-only; issuer/audience/exp/nbf checks; client ID fallback; claims-derived scopes |
| JWT tests | `internal/httpapi/jwks_verifier_test.go` | Positive RS256 and rejection tests; tests explicitly exercise `sub` identity without `client_id` |
| Route registration | `internal/httpapi/handler.go` | Protected request routes share one authenticator with fixed scope strings |
| Startup wiring | `cmd/naeos-intelligence/main.go` | One human JWKS verifier loaded from `NAEOS_AUTH_*`; no workload issuer registration |
| Local compose topology | `docker-compose.yml` | Local development app + PostgreSQL + optional migrator; no issuer or KMS/HSM service |
| Environment template | `.env.example` | Auth issuer/audience/JWKS values empty by default; DB passwords explicitly marked development-only |
| Security baseline | `docs/security/SECURITY-REQUIREMENTS.md` | SEC-AUTH-001/002/003 and SEC-AC/SEC-AUD requirements provide relevant acceptance criteria |

The Docker Compose and `.env.example` files are development configuration evidence only. They are not treated as proof of production hosting, production network exposure, or production credential practices.

## 3. Detailed observations and required disposition

### RT-01 — Human identity canonicalization conflict

The current verifier computes `ClientID` from `client_id`, then falls back to `sub` when empty. Existing verifier tests include tokens with `sub` and no `client_id` and expect acceptance.

**Disposition:** preserve the recorded human IAM decision. Before any workload implementation, human principal attribution must be separated from application/client attribution. Do not silently change the accepted human profile in this WID workstream; track the correction under the human IAM/ADR-005 work.

### RT-02 — Principal type and immutable attribution are missing

The current `Principal` has no explicit `principal_type`, `iss`, `sub`, `aud`, `jti`, or grant version fields. Downstream handlers use `ClientID` as the ownership key.

**Disposition:** WID-2 must define a typed principal contract and a compatibility boundary. A workload principal must never be represented as a human client ID. Existing human persistence/ownership semantics require a separate migration decision and must not be silently reinterpreted.

### RT-03 — Capability source is not server-side registry

The verifier maps JWT `scope` and `scopes` claims directly into the authorization map. No workload registry or server-side grant intersection is visible in the inspected path.

**Disposition:** workload capabilities must be derived from registry state and issuer policy, not copied from caller/model metadata or accepted as self-authorizing claims. The verifier may validate signed claims, but protected-operation authorization must compare them against current server-side grant/revocation state.

### RT-04 — Audience behavior differs by trust profile

The current helper accepts either a single audience string or an array containing the configured audience. WID's workload baseline requires one exact receiving-service audience.

**Disposition:** implement audience strictness only in a dedicated workload verifier/profile. Do not break or alter the human Supabase verifier profile without explicit human IAM ADR review.

### RT-05 — Workload token lifecycle claims are absent

The current verifier checks `exp` and optional `nbf`, but does not enforce the workload profile's `iat`, `jti`, token type, principal type, grant version, or a maximum token lifetime. There is no authoritative revocation lookup in the inspected verifier.

**Disposition:** WID-2 must define the logical contract for these fields and their validation ownership. Numeric TTL, clock skew, revocation consistency, and cache parameters remain TBD until measured evidence and explicit decisions exist.

### RT-06 — Single authentication wiring

Startup creates one verifier from `NAEOS_AUTH_*`; route registration injects one `Authenticator` across protected API operations.

**Disposition:** WID-2 must specify separate verifier construction, issuer/audience configuration, principal namespaces, and route-to-principal acceptance rules. Do not add a second issuer to the existing generic verifier as a shortcut.

### RT-07 — Runtime topology is only partially evidenced

The checked-in Compose file describes local development components: application, PostgreSQL, and an optional migration profile. The application is configured with the human JWKS environment variables, while no workload issuer, signing boundary, registry, or revocation service appears in that local Compose topology.

**Disposition:** production hosting, service-to-service network topology, KMS/HSM, platform workload federation, DNS ownership, and operational ownership remain unverified. Obtain deployment/platform evidence before selecting bootstrap or key-custody parameters.

## 4. CI evidence and blocker

Workflow run [49081711658](https://github.com/NAEOS-foundation/naeos-intelligence/actions/runs/49081711658) completed with failure at `govulncheck`. The log reports five Go standard-library vulnerability findings in the Go 1.26.11 toolchain, with fixes available in Go 1.26.12. The scan reports no other vulnerabilities in imported packages/modules.

The following steps completed successfully before the failure:
- Docker Compose network/database role-boundary validation;
- Go setup and module sum verification;
- isolated test role/schema bootstrap;
- bootstrap SQL-error failure-path verification;
- third-party notice verification.

Secret scan, vet, tests, and build were skipped after the vulnerability gate failed. This is not a full CI pass. Resolve the toolchain finding on the base branch and rerun the complete workflow against the updated PR head; do not infer that documentation-only changes validate application security.

## 5. WID-2 design-only contract scope

WID-2 may proceed as a documentation-only contract, with no schema/API implementation. It must define:

1. Workload identity record: immutable identifier, environment, lifecycle state, ownership, bootstrap binding reference, and audit reference.
2. Grant model: finite capability catalogue, resource/action constraints, grant version, approver, effective time, and change reason.
3. Lifecycle state machine: pending → active → suspended/revoked, including permitted transitions and reactivation constraints.
4. Issuance request/response: authenticated caller proof, requested audience, optional attenuation request, server-derived claims, and explicit rejection semantics.
5. Revocation model: token/workload/key/grant revocation identifiers, authoritative lookup contract, consistency guarantees, and fail-closed outage behavior — parameters remain TBD.
6. Audit event contract: actor, workload, environment, decision, grant version, token identifier digest/reference, correlation ID, timestamp, outcome, and redaction rules; never store bearer tokens or private key material.
7. Ownership and separation of duties: who can enroll, activate, suspend, grant, revoke, rotate, and approve; no self-approval of privileged changes.
8. Compatibility: explicit non-overlap with human OIDC principal and existing API ownership semantics.
9. Negative acceptance tests: cross-domain token rejection, audience substitution, caller-supplied grants, stale grant version, revocation outage, duplicate claims, replay, environment crossover, and audit failure.
10. Traceability to WID-D01–D13, WID-1 threats/tests, SEC-AUTH, SEC-AC, SEC-AUD, and the existing IAM ADRs.

## 6. Gate decision

- WID-1 repository topology cross-check: **completed at repository level**.
- Production topology confirmation: **pending evidence**.
- Independent security review: **pending**.
- WID-2 design-only contract: **eligible to draft**, subject to preserving all TBDs.
- WID-2 database/API/code implementation: **not authorized**.
- Key generation, bootstrap credentials, token issuance, deployment, staging/production changes, and governed execution: **not authorized**.
- PR #91 merge: **NO-GO** pending independent review and complete CI.

No risk is accepted by this review.
