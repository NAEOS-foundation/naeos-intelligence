# Phase 5 — Identity and Access Control Decision Worksheet

**Document ID:** NAEOS-INT-IAM-DEC-001  
**Version:** 0.1.0  
**Status:** Partially accepted — IAM-01, IAM-02, IAM-06, and IAM-07 accepted; IAM-03 through IAM-05 and IAM-08 through IAM-14 remain open  
**Scope:** Decisions required before provider-specific Phase 5 implementation. This worksheet does not constitute an accepted ADR.

## 1. Decision gate

The maintainer has accepted IAM-01 and IAM-02 for Supabase Auth session JWTs signed with RS256 and selected the `naeos-crm-production` Supabase project as the hosted identity provider. The selected project is `oruykkehukoiipldzcvc` (Singapore). The `naeos.db` project (`kqmhpsftijskesjdovjm`, Tokyo) remains the NAEOS Intelligence database, not the token issuer. The maintainer has additionally accepted an isolated single-partner deployment model for early access (IAM-06) and a deployment-bound partner identity model (IAM-07). Each partner is assigned a distinct deployment and data boundary; the partner binding is server-side deployment configuration, not a caller-supplied tenant claim/header. No shared claims-based multi-tenancy is enabled for this MVP. This does not decide resource ownership (IAM-09), OAuth client semantics (IAM-05), or issuer/audience policy (IAM-03). Provider-specific production configuration and authorization-claim changes remain gated until the remaining decisions and real-token verification are recorded. A green test suite does not substitute for decision acceptance.
The Phase 5 Copilot prompt explicitly instructs implementers not to select an IdP or token format while unresolved. The repository already contains a concrete RS256/JWKS verifier scaffold; its presence does not accept its identity semantics or authorize provider-specific deployment configuration. Further provider-specific IAM work must remain gated until the decisions below are accepted. A green test suite does not substitute for decision acceptance.
The maintainer has accepted IAM-01 and IAM-02 for Supabase Auth session JWTs signed with RS256 and selected the `naeos-crm-production` Supabase project as the hosted identity provider. The selected project is `oruykkehukoiipldzcvc` (Singapore). The `naeos.db` project (`kqmhpsftijskesjdovjm`, Tokyo) remains the NAEOS Intelligence database, not the token issuer. A maintainer decision now accepts IAM-04/05 for a human-session principal identified by verified `iss + sub`, with OAuth `client_id` kept separate; IAM-09 uses that canonical human owner key for the read-only API (ADR-0004 amendment, 2026-11-22). IAM-03, IAM-08, IAM-10, IAM-11, and IAM-14 remain open. Production configuration and activation remain gated. A green test suite does not substitute for decision acceptance.

## 2. Existing verifier evidence (not an IAM decision)

Static inspection of `internal/httpapi/jwks_verifier.go` found the following current behavior. This records implementation facts only and does not establish that the behavior is the accepted target:

- Requires HTTPS issuer and JWKS URL configuration, RS256 tokens, a trusted `kid`, valid signature, exact issuer, matching audience, and unexpired `exp`; a future non-zero `nbf` is rejected.
- Refreshes cached JWKS data after five minutes or immediately when a token presents an unknown `kid`; JWKS requests have a five-second client timeout and a one-megabyte response limit. Lookup and fetch failures reject the token.
- The current PR implementation requires non-empty verified `iss` and `sub`, preserves them separately on `Principal`, and does not use `client_id` as a human-identity fallback. The handler derives the owner key from `iss + sub`; `client_id` remains a separate attribute.
- Accepts both space-delimited `scope` and array-valued `scopes`, combining their entries. Endpoint scope enforcement is implemented, but the trusted NAEOS scope source and mapping remain open under IAM-08; do not treat generic Supabase `authenticated` role or user-editable metadata as an NAEOS capability.
- Does not validate `iat`, impose a maximum token lifetime, or implement token revocation/introspection. Tenant identity and server-side client-to-tenant binding are not represented; this is consistent with the accepted single-tenant MVP baseline and must be revisited only if shared tenancy is introduced.

The remaining identity and token gaps depend on IAM-03, IAM-08, IAM-10–11, and IAM-14. Do not resolve them by silently changing verifier behavior before the relevant decisions and contract updates are accepted. Reopen IAM-07 if shared tenancy becomes a requirement.

## 3. Decision register

| ID | Decision | Options to evaluate | Recommended evaluation criteria | State |
|---|---|---|---|---|
| IAM-01 | Authentication protocol and token format | Supabase Auth session access JWT; opaque token with introspection; service-specific signed credentials | ecosystem interoperability, validation reliability, revocation, operational complexity | Accepted — Supabase Auth JWT; RS256 allowlist |
| IAM-02 | Identity provider / issuer authority | NAEOS-owned IdP; existing organization IdP; external compatible issuer(s) | control, partner onboarding, key lifecycle, availability, deployment fit | Accepted — `naeos-crm-production` Supabase Auth project (`oruykkehukoiipldzcvc`) |
| IAM-03 | Issuer and audience policy | Single pinned issuer/audience; allowlisted multi-issuer/audience | trust boundary, client separation, environment separation | Open |
| IAM-04 | Principal canonicalization | Map validated `iss + sub` to principal; alternate stable provider subject mapping | uniqueness, stability, collision avoidance, attribution | Open |
| IAM-05 | Client identity semantics | Separate OAuth client identifier from end-user principal; service principal for machine clients | clear attribution and distinction between acting client and actor | Open |
| IAM-06 | Tenant applicability and source of truth | Single-tenant MVP; tenant-scoped deployment; claims-based multi-tenancy | early-access operating model, isolation requirements, schema migration cost | Accepted — isolated deployment per partner; no shared multi-tenancy in MVP |
| IAM-07 | Tenant claim and ownership binding | Trusted claim mapped to canonical tenant ID; server-side client/tenant registry; combination | prevent tenant claim spoofing and mismatched client/tenant bindings | Accepted — partner identity bound server-side to its isolated deployment; no caller-supplied tenant claim/header |
| IAM-08 | Authorization vocabulary | Roles; capabilities/scopes; resource ownership checks; layered model | least privilege, ease of audit, explicit operation mapping | Open |
| IAM-09 | Resource ownership semantics | Owner client; principal; tenant; mixed explicit ownership policy | request/result access control and consistent persistence enforcement | Open |
| IAM-06 | Tenant applicability and source of truth | Single-tenant logical boundary per deployment for MVP; shared claims-based tenancy deferred | early-access operating model, isolation requirements, schema migration cost | Accepted for MVP by ADR-0003 |
| IAM-07 | Tenant claim and ownership binding | No tenant claim or caller-supplied tenant ID in the single-tenant MVP; revisit before shared tenancy | prevent tenant claim spoofing and mismatched client/tenant bindings | Deferred; not applicable to current baseline |
| IAM-08 | Authorization vocabulary | Roles; capabilities/scopes; resource ownership checks; layered model | least privilege, ease of audit, explicit operation mapping | Accepted for read-only API by ADR-0004: endpoint scopes plus server-side owner checks |
| IAM-09 | Resource ownership semantics | Owner client; principal; tenant; mixed explicit ownership policy | request/result access control and consistent persistence enforcement | Accepted for read-only API by ADR-0004 amendment: owner key is derived from verified `iss + sub`; legacy rows are not reassigned |
| IAM-10 | Token validation requirements | Signature algorithm allowlist; JWKS key selection; issuer/audience; exp/nbf/iat; required claims | standards conformance, reject malformed/ambiguous claims, clock skew policy | Open |
| IAM-11 | Revocation and key rotation | Short token lifetime; revocation/introspection; denylist; key rotation with cache policy | compromise response, operational availability, acceptable latency | Open |
| IAM-12 | Identity propagation | Validated immutable request context; signed internal propagation if crossing trust boundary | prevent spoofed headers and preserve actor attribution | Accepted for in-process read-only API by ADR-0004; cross-service propagation remains out of scope |
| IAM-13 | Authorization denial and information disclosure | 401 for unauthenticated; 403/404 policy for authenticated but unauthorized resource | API contract consistency and non-disclosure of resource existence | Accepted for read-only API by ADR-0004 and API contract: 401 invalid/missing auth, 403 missing scope, 404 inaccessible resource |
| IAM-14 | Audit attribution | Persist issuer, canonical principal, client, tenant (if applicable), operation and decision reference | accountability, minimization, retention and queryability | Open |

## 4. Proposed security invariants (independent of provider choice)

The following are proposed invariants to carry into the accepted IAM specification:

- Identity claims are trusted only after cryptographic and semantic validation.
- Request identity must not be derived from caller-controlled identity headers.
- Principal identity must be stable and namespaced by issuer when relevant.
- Client identity and human/service principal are distinct concepts unless a decision explicitly establishes otherwise.
- Every protected resource access checks authorization server-side.
- Tenant context, if enabled, is derived from trusted identity or a server-side binding; never from unvalidated request payloads.
- Authorization fails closed when identity is missing, invalid, ambiguous, revoked, or outside its permitted scope.
- Token, credential, and secret material is not logged or exposed in error messages.
- Access to a resource must be scoped consistently in API handlers and persistence queries.
- Any authorization result used for consequential execution must be revalidated at the final enforcement boundary.

These invariants remain proposals except for the read-only API subset accepted by ADR-0004.

## 5. Minimum acceptance criteria for Phase 5

Before Phase 5 can be accepted, the approved decisions and specification must support tests for:

- missing, malformed, invalid-signature, expired, not-yet-valid, wrong-issuer and wrong-audience credentials;
- malformed or missing required claims and claim-type confusion;
- identity spoofing through `X-Client-ID`, `X-Principal`, tenant headers or request-body fields;
- principal/client/tenant binding mismatch;
- unauthorized operation and cross-resource/cross-tenant access (if tenancy is enabled);
- key rotation and defined revocation behavior;
- authorization denial without sensitive resource disclosure;
- identity attribution in persisted records and security audit events;
- fail-closed behavior during validator/JWKS/introspection unavailability, as applicable.

Test cases must map to requirement IDs and produce retained CI evidence.

## 6. Dependencies and non-decisions

- Do not select a concrete IdP, token format, role/scope taxonomy or revocation mechanism solely from this proposal. The MVP tenancy baseline is recorded separately in accepted ADR-0003.
- API Contract, Data Model, Security Requirements, Phase 5 implementation prompt, and applicable threat-model entries must be updated consistently after decisions are accepted.
- Provider-specific code must not begin until the relevant decision(s) are accepted by the maintainer.
- Phase acceptance remains explicit; this document does not authorize merging PR #8 or any Phase 5 implementation.

## 7. Review record

| Decision | Maintainer outcome | Rationale / ADR link | Date |
|---|---|---|---|
| IAM-01–03, IAM-08, IAM-10–11, IAM-14 | Pending / gated | Issuer/audience, trusted scope mapping, token lifecycle, and durable actor-audit decisions remain unresolved | Pending |
| IAM-06 | Accepted for MVP baseline | ADR-0003; no partner is selected, so this is a logical single-tenant boundary per deployment only | 2026-11-10 |
| IAM-07 | Deferred for MVP | ADR-0003; reopen before shared tenancy or tenant identity is introduced | 2026-11-10 |
| IAM-08, IAM-12–13 | Partially accepted / accepted for read-only API | ADR-0004; endpoint enforcement, server-derived request context, and non-disclosing denial behavior accepted; trusted scope source/mapping remains open | 2026-11-10 |
| IAM-04–05, IAM-09 | Accepted for human-session read-only API | ADR-0004 amendment; canonical issuer-qualified subject, separate client identity, and server-derived owner key | 2026-11-22 |
| IAM-01 | Accepted: Supabase Auth session access JWT; RS256 only | `ADR-005-SUPABASE-AUTH-HOSTED-IDP.md` | 2026-11-11 |
| IAM-02 | Accepted: `naeos-crm-production` Supabase Auth project (`oruykkehukoiipldzcvc`, Singapore) is the IdP; `naeos.db` (`kqmhpsftijskesjdovjm`, Tokyo) remains the Intelligence database | `ADR-005-SUPABASE-AUTH-HOSTED-IDP.md` | 2026-11-11 |
| IAM-03 through IAM-05, IAM-08 through IAM-14 | Open — remain gated | Issuer/audience, principal/client semantics, authorization, resource ownership, validation, lifecycle, propagation, denial, and audit decisions still required | Pending |
| IAM-06 | Accepted — isolated single-partner deployment per early-access partner; no shared claims-based multi-tenancy | Explicit maintainer confirmation in ChatGPT; architecture baseline only, not deployment authorization | 2026-11-16 |
| IAM-07 | Accepted — partner binding is server-side and deployment-scoped; no caller-controlled tenant claim/header | Explicit maintainer confirmation in ChatGPT; do not infer resource ownership or OAuth client semantics | 2026-11-16
| IAM-03 through IAM-14 | Open — remain gated | Project selected; remaining issuer/audience, principal, tenant, authorization, validation, lifecycle, propagation, denial, and audit decisions still required | Pending |


## Ratification amendment — 2026-11-22 (single-maintainer)

**Decision status:** The sole maintainer ratified the five explicitly selected Phase 27 decisions on 2026-11-22, following explicit user approval. This recorded self-approval is not independent security review. The selections are recorded below without extending them to adjacent IAM decisions.

- **Canonical human principal:** validated `iss + sub`; issuer namespace prevents collision.
- **Identity boundary:** `iss + sub` is the canonical human principal. OAuth client and machine-service identity semantics beyond keeping `client_id` separate from human ownership remain open; no `sub`-to-client fallback is allowed.
- **Capability registry:** server-controlled registry/grant state only; deny-by-default; generic authenticated role/user metadata cannot grant NAEOS capabilities.
- **Revocation:** a revocation lookup is required. The authoritative source, lookup key, cache/consistency model, propagation target, and recovery details remain implementation design gates; lookup errors and indeterminate outcomes must fail closed.
- **Human token lifetime:** maximum `exp - iat` 900 seconds (15 minutes) for the specified human token profile; service token profile separately governed. Actual issuer configuration compatibility must be verified, not assumed.
- **Core repository metadata:** classified as a shared platform resource, not tenant-owned. Existing read-only/API allowlist controls remain subject to their separate implementation and evidence review; this classification does not assert that IAM-14 audit attribution is complete.

**Governance disclosure:** Sole-maintainer review; independent reviewer unavailable. Compensating assurance: threat-model checklist, requirement-mapped negative tests, CI gates, side-effect verification, and audit evidence. **Implementation authorization:** incremental non-production implementation is authorized. Staging requires separate explicit authorization. Production is not authorized and remains untouched.

**Evidence:** explicit user approval in ChatGPT conversation, 2026-11-22. Git ADR/PR evidence is to be linked once created.

**Decision register reconciliation:** the explicit selections ratify canonical human principal (`iss + sub`), capability registry, maximum human access-token lifetime of 900 seconds, and a required revocation lookup. The shared Core repository classification is a separate Phase 27 architecture decision, not closure of IAM-14. IAM-03 issuer/audience policy, IAM-05 full OAuth client/service semantics, IAM-11 revocation source/consistency design, and IAM-14 durable audit attribution remain open or evidence-gated. Existing IAM-06/07, IAM-09, IAM-12/13 decisions retain their prior bounded scope.
