# Phase 5 IAM — MVP Decision Brief

**Document ID:** NAEOS-INT-IAM-BRIEF-001  
**Version:** 0.1.0  
**Status:** Partially accepted — IAM-01, IAM-02, IAM-06, and IAM-07 accepted; `naeos-crm-production` selected as IdP; remaining IAM decisions open  
**Related:** `PHASE-05-IAM-DECISION-WORKSHEET.md`, `API-CONTRACT.md`, `SECURITY-REQUIREMENTS.md`, `REQUIREMENT-TRACEABILITY-MATRIX.md`

> This brief remains a decision aid, not a complete accepted IAM specification. The maintainer has accepted Supabase Auth session JWTs with RS256 for IAM-01 and selected the `naeos-crm-production` project (`oruykkehukoiipldzcvc`, Singapore) as the hosted IdP for IAM-02. The `naeos.db` project (`kqmhpsftijskesjdovjm`, Tokyo) remains the NAEOS Intelligence database. IAM-03 through IAM-05 and IAM-08 through IAM-14 remain open. The maintainer has accepted isolated single-partner deployments and server-side deployment-to-partner binding for IAM-06/07; no shared claims-based multi-tenancy is enabled for MVP. See `ADR-005-SUPABASE-AUTH-HOSTED-IDP.md`. Provider-specific production activation remains gated.
**Status:** Draft for maintainer decision — not an accepted ADR  
**Related:** `PHASE-05-IAM-DECISION-WORKSHEET.md`, `API-CONTRACT.md`, `SECURITY-REQUIREMENTS.md`, `REQUIREMENT-TRACEABILITY-MATRIX.md`, [ADR-0003](../adr/20261110-single-tenant-mvp-baseline.md)

> This brief provides options and provisional recommendations for the remaining IAM decisions. The MVP tenancy baseline is recorded in accepted ADR-0003; that decision does not close other IAM items or authorize provider-specific implementation.
**Status:** Partially accepted — IAM-01 and IAM-02 accepted; `naeos-crm-production` selected as IdP; IAM-03 through IAM-14 remain open  
**Related:** `PHASE-05-IAM-DECISION-WORKSHEET.md`, `API-CONTRACT.md`, `SECURITY-REQUIREMENTS.md`, `REQUIREMENT-TRACEABILITY-MATRIX.md`
> This brief remains a decision aid, not a complete accepted IAM specification. The maintainer has accepted Supabase Auth session JWTs with RS256 for IAM-01 and selected the `naeos-crm-production` project (`oruykkehukoiipldzcvc`, Singapore) as the hosted IdP for IAM-02. The `naeos.db` project (`kqmhpsftijskesjdovjm`, Tokyo) remains the NAEOS Intelligence database. IAM-03 through IAM-14 remain open. See `ADR-005-SUPABASE-AUTH-HOSTED-IDP.md`. Provider-specific production activation remains gated.

## 1. Decision objective

Select a minimal, auditable identity and access-control baseline for NAEOS Intelligence early access. The accepted deployment baseline isolates each partner in a distinct deployment and data boundary; shared claims-based multi-tenancy is deferred.

## 2. Constraints and decision principles

- The MVP currently exposes read-only analysis behavior; do not introduce operational approval or consequential execution through IAM work.
- Security-critical behavior must fail closed and be testable in CI.
- Separate end-user/service principal identity from OAuth client identity.
- Do not trust identity or tenant values supplied through arbitrary headers or request payloads.
- Provider-specific code and requirements status changes remain gated on maintainer-approved decisions.
- Recommendations below are provisional; operating model, partner onboarding, deployment topology, and threat model can change them.

## 3. Decision options and provisional recommendations

### IAM-01 — Authentication protocol and token format

| Option | Benefits | Costs / risks |
|---|---|---|
| OIDC/OAuth 2.0 with signed JWT access tokens | Broad ecosystem support; local signature validation; interoperable clients | Correct claim validation, key rotation, revocation and token lifetime policy required |
| OAuth 2.0 opaque token with introspection | Centralized revocation and policy | Runtime dependency/latency; availability and cache policy complexity |
| Service-specific signed credentials | Simple for tightly controlled machine integrations | Poorer interoperability; bespoke lifecycle and security burden |

**Provisional recommendation:** Prefer standard OIDC/OAuth 2.0 JWT access tokens for a partner-facing pilot only if the issuer supports required validation and lifecycle controls. Evaluate opaque introspection if prompt revocation is a requirement. Avoid bespoke credentials absent a compelling constraint.

**Maintainer decision:** Open; defer exact token format until a partner/deployment model is known.
**Maintainer decision:** Accepted — Supabase Auth session access JWT; RS256 allowlist. See `ADR-005-SUPABASE-AUTH-HOSTED-IDP.md`.

### IAM-02 — Identity provider / issuer authority

| Option | Benefits | Costs / risks |
|---|---|---|
| Existing organization or partner IdP | Reduces NAEOS identity operations; may fit pilot partners | Multiple issuers and onboarding variance |
| NAEOS-managed hosted IdP | Consistent onboarding and policy control | Operational ownership, availability, cost, account recovery and security responsibility |
| Build/operate a custom IdP | Maximum control | High complexity and security risk; inappropriate without demonstrated need |

**Provisional recommendation:** Use an established hosted/organization IdP for early access; do not build a custom IdP. Select the exact issuer only after partner and deployment requirements are known.

**Maintainer decision:** Open; do not select an issuer without a partner/deployment requirement.
**Maintainer decision:** Accepted — hosted Supabase Auth in `naeos-crm-production` (`oruykkehukoiipldzcvc`, Singapore). `naeos.db` (`kqmhpsftijskesjdovjm`, Tokyo) remains the Intelligence database. The exact issuer/audience policy is still subject to IAM-03 and real-token verification. See `ADR-005-SUPABASE-AUTH-HOSTED-IDP.md`.

### IAM-03 — Issuer and audience policy

**Options:** single pinned issuer/audience per deployment; allowlisted multiple issuers/audiences.

**Provisional recommendation:** Pin issuer and audience per environment/deployment as the safer initial trust boundary. Expand to allowlisted multi-issuer only with explicit issuer-to-client/tenant binding and tests.

**Maintainer decision:** Open; proposed policy is one configured issuer/audience per deployment, with actual values deferred.

### IAM-04 / IAM-05 — Principal canonicalization and client semantics

**Options:** canonical principal as validated `iss + sub`; provider-specific stable mapping; conflated client/principal identity for machine-only service use.

**Provisional recommendation:** Namespace principal identity by issuer (validated `iss + sub` or a stable server-side mapping). Keep client identity distinct from principal. For machine-to-machine callers, define an explicit service principal instead of treating `client_id` as a human actor. Persist both actor and client where the audit model supports it.

**Maintainer decision:** Open; `client_id` versus `sub` and human/service actor mapping remain unresolved.

### IAM-06 / IAM-07 — Tenant applicability and binding

| Model | Benefits | Costs / risks |
|---|---|---|
| Single-tenant deployment / isolated pilot | Smallest trust boundary and simplest isolation story | Separate deployments/configuration may be needed per partner |
| Tenant-scoped deployment | Clear tenant partitioning | Requires explicit tenant identity, binding, persistence and operational controls |
| Shared claims-based multi-tenancy | Efficient shared operations | Highest risk/cost: cross-tenant authorization, registry, migration, incident and test burden |

**Provisional recommendation:** Do not enable shared multi-tenancy by default for MVP. Prefer single-tenant deployment or an explicitly isolated tenant boundary based on the early-access deployment model. If shared tenancy is selected, require a trusted server-side client-to-tenant binding, persistence-level tenant scoping, and cross-tenant integration tests before acceptance. Never accept tenant identity solely from request body or caller-controlled headers.

**Maintainer decision:** Accepted — one isolated deployment per partner for early access. No shared claims-based multi-tenancy in MVP. This selects the operating model only; it does not authorize provisioning or production data/configuration changes.

### IAM-07 — Partner binding to deployment

**Maintainer decision:** Accepted — bind the partner identity server-side to its isolated deployment. Do not derive partner/tenant identity from request bodies, caller-controlled headers, or an unverified token claim. A deployment binding is not a decision about resource ownership (IAM-09) or OAuth client semantics (IAM-05).
**Maintainer decision:** Accepted for MVP baseline by ADR-0003: one logical tenant per deployment; no shared claims-based multi-tenancy or tenant identity from caller-controlled input. IAM-07 tenant claim and binding work is deferred until a shared-tenancy requirement exists.

### IAM-08 / IAM-09 — Authorization vocabulary and resource ownership

**Options:** role-based authorization; scopes/capabilities; resource ownership; layered scopes plus ownership.

**Provisional recommendation:** Use layered authorization: narrow operation scopes/capabilities at API boundaries plus server-side resource ownership checks. Keep vocabulary small and map each endpoint/action explicitly. Decide whether ownership attaches to client, principal, or tenant before changing persistence semantics; do not infer a policy from the current fallback implementation.

**Maintainer decision:** Accepted for the read-only API by ADR-0004: scopes plus server-side owner checks. `Principal.ClientID` claim source remains unresolved under IAM-04/05.

### IAM-10 — Token validation requirements

**Provisional recommendation:** Require algorithm allowlisting (no algorithm negotiation from token), trusted JWKS source, key selection, signature, issuer, audience, expiration, and explicit required claim/type checks. Define clock skew and treatment of `nbf`/`iat`; reject ambiguous or malformed claims. Tests should cover each requirement. This recommendation is a specification proposal, not an assertion that the current verifier fully satisfies it.

**Maintainer decision:** Open; current checks are implementation evidence only. `iat`, maximum token lifetime, and required-claim profile need a separate decision.

### IAM-11 — Revocation and key rotation

**Options:** short-lived tokens with JWKS rotation; introspection; denylist; hybrid.

**Provisional recommendation:** For JWT pilot, establish short token lifetime and documented JWKS cache/rotation behavior first; define emergency revocation path and acceptable propagation time. If that cannot meet partner risk requirements, use introspection or hybrid. Specify behavior for unknown `kid`, JWKS outage, cache refresh, and old/new key overlap, and test those cases.

**Maintainer decision:** Open; current JWKS cache behavior is not an accepted revocation or compromise-response policy.

### IAM-12 — Identity propagation

**Provisional recommendation:** Propagate validated identity through immutable server-created request context. Strip or ignore untrusted identity headers. If identity crosses a service trust boundary, specify authenticated/signed propagation with replay and audience controls.

**Maintainer decision:** Accepted for in-process read-only API by ADR-0004; cross-service identity propagation remains out of scope.

### IAM-13 — Denial and information disclosure

**Provisional recommendation:** Return 401 for missing/invalid authentication and 403 for authenticated but insufficient authorization; consider 404 for protected resource existence disclosure where consistently applied. Normalize error details and avoid secrets or sensitive claim leakage.

**Maintainer decision:** Accepted for read-only API by ADR-0004: 401 for missing/invalid authentication, 403 for missing scope, and 404 for inaccessible resources.

### IAM-14 — Audit attribution

**Provisional recommendation:** Define minimum event fields: request/correlation ID, issuer, canonical principal or service actor, client ID, tenant ID only if enabled, operation/resource reference, authorization outcome, timestamp, and policy/decision version where applicable. Apply data minimization, retention, and access controls. Persisted actor attribution and audit integrity must be verified before Phase 5 acceptance.

**Maintainer decision:** Open.

## 4. Suggested acceptance sequence

1. Early-access deployment model accepted: isolated deployment and data boundary per partner; partner binding is server-side and deployment-scoped.
2. Accept IAM-01 through IAM-03 (protocol, issuer, trust boundaries).
3. Accept IAM-04 through IAM-09 (actor/client/tenant and authorization semantics).
4. Accept IAM-10 through IAM-14 (validation, lifecycle, propagation, denial, audit).
1. Keep the accepted single-tenant logical boundary for MVP; reopen it only if a partner or deployment requirement calls for shared tenancy.
2. Accept IAM-01 through IAM-03 (protocol, issuer, trust boundaries) after a partner/deployment model is known.
3. Resolve IAM-04/05 actor/client semantics; the bounded API authorization and ownership contract for IAM-08/09 is accepted by ADR-0004.
4. Resolve IAM-10/11 token validation and lifecycle plus IAM-14 audit attribution; the in-process propagation and API denial contract for IAM-12/13 is accepted by ADR-0004.
5. Record rationale and date in the worksheet and create accepted ADR(s).
6. Align API Contract, Security Requirements, Data Model, traceability matrix, and Phase 5 implementation prompt.
7. Implement in scoped PRs with requirement-mapped tests and retained CI evidence. Do not mark requirements verified without evidence.

## 5. Early-access decision questions

Maintainer input is required for these questions; this document intentionally does not answer them on the maintainer's behalf:

- Does a future partner or deployment requirement require shared tenancy? If so, reopen IAM-06/07 before implementation.
- Which IdP/issuer must the first partner integration use, if already known?
- Are callers exclusively machine-to-machine, or will human users act through clients?
- Is rapid token revocation required beyond short-lived tokens and key rotation?
- What actor/client/tenant attribution and retention are mandatory for audit?

## 6. Review record

| Decision group | Maintainer outcome | Rationale / ADR | Date |
|---|---|---|---|
| IAM-01–05 | Pending | Partner and caller model not yet known; exact issuer and actor/client mapping remain open | Pending |
| IAM-06 | Accepted for MVP baseline | ADR-0003 | 2026-11-10 |
| IAM-07 | Deferred for MVP | No tenant identity in the single-tenant baseline; reopen before shared tenancy | 2026-11-10 |
| IAM-08–09 | Accepted for read-only API | ADR-0004; claim-to-client mapping remains open | 2026-11-10 |
| IAM-10–11, IAM-14 | Pending | Token lifetime/revocation and actor-audit requirements remain open | Pending |
| IAM-12–13 | Accepted for read-only API | ADR-0004 | 2026-11-10 |
| IAM-01–02 | Accepted — Supabase Auth RS256 JWT; `naeos-crm-production` selected as IdP | ADR-005 | 2026-11-11 |
| IAM-03 | Pending — pin issuer/audience per environment after real-token verification | Pending | Pending |
| IAM-04–05 | Pending | Pending | Pending |
| IAM-06 | Accepted — isolated deployment per partner; no shared claims-based multi-tenancy in MVP | Maintainer confirmation | 2026-11-16 |
| IAM-07 | Accepted — server-side deployment-to-partner binding; no caller-controlled tenant claim/header | Maintainer confirmation | 2026-11-16 |
| IAM-08–09 | Pending | Pending | Pending |
| IAM-10–14 | Pending | Pending | Pending |

## Ratification amendment — 2026-11-22

**Status: RATIFIED BY SOLE MAINTAINER; NON-PRODUCTION IMPLEMENTATION AUTHORIZED; STAGING AND PRODUCTION HOLD.** The five IAM decision selections are ratified as the design baseline. The single-maintainer model is disclosed; independent security review is unavailable. Compensating controls include threat-model review, requirement-mapped automated tests, CI, denied-side-effect checks, and retained evidence.

**Ratified selections:** canonical human principal is validated `iss + sub`; a server-controlled capability registry is required with deny-by-default behavior; maximum human access-token lifetime is 900 seconds; a revocation lookup is required, with its authoritative source and consistency model still to be designed; Core repository metadata is classified as a shared platform resource, not tenant-owned. These selections do not close IAM-03 issuer/audience policy, IAM-05 OAuth client/service semantics, or IAM-14 durable audit attribution.

**Open design gates:** exact issuer/audience and issuer compatibility proof; revocation lookup source/key, cache consistency and propagation; OAuth client/service actor semantics; IAM-14 audit attribution and retention; Core allowlist ownership and governance process. Resolve with evidence before claiming pilot readiness. Preserve ADR-0003 single-logical-tenant-per-deployment and ADR-0004 read-only scopes/server-side ownership.

No staging or production change is authorized. Production remains untouched.
