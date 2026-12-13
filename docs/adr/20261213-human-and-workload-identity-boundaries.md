# ADR-006: Separate Human and Workload Identity Trust Domains

**Status:** Proposed — requires maintainer ratification and independent security review  
**Date:** 2026-12-13  
**Decision owner:** NAEOS maintainer  
**Scope:** Identity architecture and token trust boundaries. This ADR does not authorize implementation activation, credential issuance, database changes, or deployment.

## Context

The current `main` branch contains an RS256 JWKS verifier and an identity model that maps JWT `client_id` to `Principal.ClientID`, falling back to `sub`. This conflates OAuth client identity with the authenticated actor and does not provide a typed human-versus-workload principal boundary.

ADR-005 currently records RS256 as the accepted Supabase human-session verifier profile. PR #80 preserves RS256 while implementing issuer-qualified human ownership. PR #81 changes the accepted profile to ES256, adds stricter claim validation, and proposes a dedicated `naeos_scopes` capability claim. Therefore PR #81 is not merely a verifier implementation update: it changes an accepted security decision and requires explicit maintainer ratification plus issuer/JWKS compatibility evidence. Until that decision is changed, ADR-005's RS256 policy remains authoritative.

Neither PR establishes a first-party NAEOS workload-token issuer. A passing CI run cannot authorize a change to the accepted token profile or prove the live issuer configuration.

## Proposed decisions

### 1. Human identity — external OIDC during the transition

- Human authentication remains delegated to the selected external OIDC provider (currently Supabase Auth) during the transition.
- A human principal is identified by the exact verified tuple `(iss, sub)`. The issuer namespace is mandatory; identical subjects from different issuers are different principals.
- OAuth `client_id` is a separate client/application attribute. It MUST NOT be used as a fallback for `sub`, as a human owner key, or as proof of a workload identity.
- The verifier MUST validate a single explicitly configured algorithm profile, issuer, audience, key use/type, `kid`, signature, required claims, time bounds, and token lifetime. No algorithm negotiation or silent multi-algorithm fallback is permitted.
- The current accepted human-token algorithm remains RS256 under ADR-005. Before production activation, capture non-secret live metadata from the selected issuer: JWT header (`alg`, `kid`), issuer, audience, required claim presence, and matching public JWKS key type/algorithm. Never attach or log a raw access token.
- Any proposed switch to ES256 (as in PR #81) requires an explicit amendment to ADR-005, compatibility evidence from the selected issuer, key-lifecycle review, and maintainer ratification. Do not merge a verifier algorithm change solely on the basis of branch-local CI.
- NAEOS authorization capabilities must come from a server-controlled trusted mapping or a dedicated claim emitted by an administrator-controlled hook. Generic `scope`, `scopes`, generic authenticated roles, and user-editable metadata are not authorization grants.

### 2. Workload identity — NAEOS-owned issuer as the target

- NAEOS will own the issuer and signing-key lifecycle for internal service/workload credentials. The external human IdP is not the permanent issuer of internal workload credentials.
- Workload principals are a distinct type and namespace; they MUST NOT be represented as human `(iss, sub)` identities or inferred from `client_id`.
- A workload token profile must explicitly bind issuer, audience, subject/service identity, key identifier, allowed signing algorithm, issuance time, expiry, maximum lifetime, and authorized capabilities.
- Workload capabilities are provisioned and constrained by server-side policy. A workload, model, agent, or token subject cannot grant capabilities to itself by editing token claims or request content.
- Private signing keys must remain in an approved server-side secret/key-management boundary. Public verification keys are distributed through a controlled JWKS or equivalent trust mechanism with rotation, overlap, retirement, and compromise procedures.
- Revocation must have an explicit operational model (for example, short-lived credentials plus a durable token/key version or denylist check where required). Key rotation alone is not equivalent to session revocation.
- Issuance and verification must fail closed on unknown issuer/audience/key, unsupported algorithm, malformed claims, excessive lifetime, clock-policy violations, unavailable required revocation state, or ambiguous principal type.

### 3. Trust-domain separation

- Human tokens authorize human-facing API access only, according to the configured human policy.
- Workload tokens authorize only the named service/workload audience and server-assigned capabilities.
- No token is accepted across the human and workload trust domains by implicit fallback, shared audience, or claim-shape guessing.
- Any future delegation from a human to a workload requires an explicit, bounded delegation contract with actor, subject, audience, scope, expiry, correlation, and durable audit evidence. It is not implied by forwarding a human bearer token.

### 4. Canonical attribution and audit

Security-relevant records must preserve, as separate fields where applicable:
- principal type (`human` or `workload`);
- verified issuer and subject;
- OAuth client/application identifier, if present;
- authenticated actor and delegated subject, if applicable;
- audience and granted capability set;
- authorization decision and policy version;
- correlation/request identifier and execution receipt identifier.

Do not overload a database field named `client_id` with a principal identifier without a separately reviewed compatibility/migration decision. Existing rows must not be silently reassigned.

## Required implementation sequence

1. Ratify this trust-domain split and reconcile ADR-005, ADR-0004, the Phase 5 IAM worksheet/brief, and traceability statuses.
2. Obtain safe, non-secret Supabase token-header/JWKS evidence to confirm compatibility with the currently accepted RS256 profile; if evidence requires ES256, obtain an explicit maintainer decision amending ADR-005 before changing code.
3. Resolve PR #80/#81 overlap and merge conflicts only after a unified diff review; retain the `iss + sub` human principal and separate `client_id` semantics.
4. Specify the NAEOS workload issuer, key custody, token profile, capability source, revocation, rotation, and operational recovery before implementation.
5. Implement separate typed verifiers/principal constructors and negative tests proving cross-domain token rejection.
6. Add durable actor/client/workload audit attribution and independent security review.
7. Revisit execution authorization only after IAM gates are closed; this ADR does not authorize governed tool execution.

## Acceptance tests

- Same `sub` from different human issuers yields different human principals.
- Two human subjects sharing one `client_id` remain isolated.
- Missing `iss` or `sub`, client-only tokens, wrong issuer/audience, wrong algorithm, unknown `kid`, invalid signature, expired token, future `nbf`/`iat`, and excessive lifetime fail closed.
- A human token is rejected by workload-only endpoints/verifiers; a workload token is rejected by human-only endpoints/verifiers.
- Workload capability claims not issued by the trusted NAEOS authority are rejected.
- Model output, request fields, and caller-supplied headers cannot alter principal type, owner, audience, or capabilities.
- Key rotation, unknown-key refresh, key compromise, revocation-state outage, and issuer outage have deterministic tested outcomes.
- Audit records preserve actor, client, principal type, policy decision, and outcome without storing raw bearer tokens.

## Non-goals and safety constraints

- No Supabase hook activation or project configuration change.
- No signing-key generation, secret access, token issuance, or credential rotation.
- No database DDL, backfill, grants, staging/production changes, or deployment.
- No approval route or governed tool execution authorization.
- No merge of PR #80, #81, #83, or #89 by virtue of this proposal.
