# WID-0 — Workload Identity Issuer Decision Brief

**Document ID:** NAEOS-SEC-WID-DEC-001  
**Version:** 0.2.0  
**Status:** Maintainer-ratified architectural baseline — technical parameters remain TBD  
**Date:** 2026-12-13  
**Related:** `docs/specifications/WORKLOAD-IDENTITY-ISSUER-SPECIFICATION.md`, Phase 5 IAM Decision Worksheet, accepted Security Requirements

## 1. Ratification and decision boundary

This brief decomposes WID-0 into decisions that must be explicit before implementation. The maintainer has explicitly approved the conservative recommendations for WID-D01 through WID-D13 as the architectural baseline. This ratification accepts the stated security invariants and conditional preferences; it does not fabricate values or waive the evidence gates below.

**Ratification:** WID-D01 through WID-D13 are ratified at the architectural-constraint level. Exact issuer URI, signing algorithm/key type, KMS/HSM provider, bootstrap mechanism, numeric workload-token lifetime, registry source, revocation consistency/cache parameters, and audit implementation remain **TBD** until supported by repository, provider, threat-model, and operational evidence.

**Current authorization:** WID-0 remains open for evidence closure. Workload identity implementation, signing-key creation, token issuance, persistent registry/revocation schema, staging, and production changes remain unauthorized.

## 2. Repository-grounded baseline

The current Phase 5 IAM worksheet records:
- human Supabase Auth session JWTs use RS256;
- canonical human principal is verified `(iss, sub)`;
- `client_id` is separate and must not fall back to `sub`;
- human access-token maximum lifetime is 900 seconds;
- capabilities must come from server-controlled grant state;
- revocation lookup is required, while its authoritative source and consistency design remain open.

The current `internal/httpapi/jwks_verifier.go` is an RS256 human-token verifier. It currently derives `ClientID` from `client_id` and falls back to `sub` if blank, and does not validate `iat`, enforce maximum token lifetime, or perform revocation lookup. Those are existing human IAM gaps; this WID-0 brief does not modify or accept them.

Security Requirements SEC-AUTH-003 requires service-to-service authentication. SEC-AC-001 requires least privilege. SEC-AUTH-002 requires validated principal attribution. SEC-POL-001/002 require policy enforcement and fail-closed behavior for executable actions.

## 3. Proposed decision register

| ID | Decision | Options / evaluation | Conservative recommendation | State |
|---|---|---|---|---|
| WID-D01 | Trust-domain separation | Separate issuer, verifier, audience, and principal type vs shared verifier | Separate issuer and dedicated workload verifier; never cross-accept human tokens | Ratified — architectural constraint; implementation evidence pending |
| WID-D02 | Issuer identifier | Stable HTTPS URI per environment; avoid project URL reuse or environment ambiguity | Reserve a NAEOS-controlled URI namespace, one issuer per environment; exact URI only after domain/control verification | Ratified — constraint accepted; exact parameter TBD |
| WID-D03 | Signing algorithm | EdDSA/Ed25519, ES256, or RS256; evaluate runtime/library support, KMS support, key custody, interoperability, auditability | Select one asymmetric algorithm only after deployment/KMS compatibility proof; no algorithm agility at runtime | Ratified — constraint accepted; exact parameter TBD |
| WID-D04 | Key custody | Managed KMS/HSM, cloud workload signing service, or tightly isolated secret boundary | Prefer non-exportable KMS/HSM signing key where available and operationally supportable; no key material in repo, CI variables, or application filesystem | Ratified — constraint accepted; exact parameter TBD |
| WID-D05 | Bootstrap authentication | mTLS, workload identity federation, or one-time enrollment | Prefer platform-native workload identity federation or mTLS with bounded certificate lifecycle; one-time enrollment only as controlled fallback | Ratified — constraint accepted; exact parameter TBD |
| WID-D06 | Audience model | One exact service audience vs small allowlisted audience set | One exact receiving-service audience per token; no wildcard or implicit shared audience | Ratified — architectural constraint; evidence pending |
| WID-D07 | Token lifetime | Very short TTL vs operationally longer TTL | Choose the shortest practical TTL supported by issuance and revocation availability; numeric limit remains open pending workload/latency threat model | Ratified — constraint accepted; exact parameter TBD |
| WID-D08 | Capability model | Fixed named capabilities with resource constraints vs generic roles/scopes | Server-controlled, deny-by-default, bounded operation/resource capabilities; no generic admin or wildcard grants | Ratified — architectural constraint; evidence pending |
| WID-D09 | Revocation | Online `jti`/workload/grant-version check; short TTL only; hybrid | Because an authoritative lookup is already required by IAM ratification, use online fail-closed check plus bounded cache only if propagation guarantees are measured | Ratified — constraint accepted; exact parameter TBD |
| WID-D10 | Registry source | Durable database table, control-plane API, external identity registry | Select only after threat model, availability, ownership, and audit requirements; no schema change in WID-0 | Ratified — constraint accepted; exact parameter TBD |
| WID-D11 | Audit persistence | Existing durable evidence store vs dedicated security audit store | Reuse only if integrity, actor attribution, access control, retention, and availability criteria are proven; otherwise specify dedicated append-only event contract | Ratified — constraint accepted; exact parameter TBD |
| WID-D12 | Delegation | Prohibit initially vs explicit token-exchange/on-behalf-of contract | Prohibit human/workload delegation in initial workload issuer MVP | Ratified — architectural constraint; evidence pending |
| WID-D13 | Environment separation | Separate issuer and keys per environment vs shared issuer/key with environment claims | Separate issuer, signing key set, audiences, and registry per environment | Ratified — architectural constraint; evidence pending |

“Ratified” means the maintainer accepted the conservative architectural constraint. It does not mean the implementation parameter is selected, technically validated, or authorized for deployment.

## 4. Decision details and acceptance evidence

### WID-D01 — Trust-domain separation

**Required invariant:** the human verifier and workload verifier are separate trust configurations and construct distinct principal types. A valid human token must fail workload authentication; a valid workload token must fail human authentication.

**Evidence required:** verifier architecture sketch, route-to-verifier matrix, negative cross-domain tests, and explicit principal type contract.

### WID-D02 — Issuer URI

Issuer URI must be stable, HTTPS, controlled by NAEOS, environment-specific, and not derived from unverified request input. The domain owner and DNS/control evidence must be verified before the value is accepted. Do not use a placeholder URL as a production issuer.

**Evidence required:** domain ownership/control record, issuer-to-environment mapping, and collision review.

### WID-D03/D04 — Algorithm and key custody

Algorithm selection is inseparable from the actual signing platform and Go/JWT library support. The design must verify:
- exact algorithm and key type;
- signing API and verifier compatibility;
- non-exportability and access policy;
- key rotation and emergency disable capability;
- public JWKS publishing and cache behavior;
- audit trail for administrative key operations.

No key may be generated during the decision stage. RS256 is the accepted human-token profile; that does not automatically select RS256 for workload tokens. ES256 in the open human-token PR is not authority to change the human profile. Workload algorithm choice must be independently decided.

**Evidence required:** non-secret provider capability documentation, threat-model comparison, dependency/library compatibility matrix, and key lifecycle runbook.

### WID-D05 — Bootstrap

Bootstrap identity is the root of trust. It must not depend on a workload presenting a self-asserted workload ID or a token signed by the issuer it is trying to bootstrap from. The issuer must map authenticated platform identity to a pre-registered workload record.

**Evidence required:** trust chain diagram, replay/clone threat analysis, enrollment and decommission procedures, and negative tests for forged identity.

### WID-D06/D07 — Audience and lifetime

A token must be useful only to its intended receiving service. Lifetime must be bounded by the maximum stale-authority window acceptable for a compromised workload, and paired with revocation semantics. The human 900-second rule is not automatically inherited.

**Evidence required:** service audience inventory, clock-skew policy, TTL rationale, and revocation propagation objective.

### WID-D08 — Capability model

Capabilities must be finite, versioned, owned by policy, and mapped to concrete service operations. The issuer computes grants from server-side registry and policy state. The workload can request attenuation only; caller/model input cannot add grants.

**Evidence required:** capability catalogue, operation-to-capability matrix, resource-binding semantics, and negative tests.

### WID-D09/D10 — Revocation and registry

The authoritative revocation source must be durable and queryable. Define what is revoked (token, workload, grant version, key), consistency, cache TTL, invalidation, recovery, and outage behavior. If a required check is unavailable or indeterminate, protected requests fail closed.

**Evidence required:** source-of-truth decision, data ownership, consistency/propagation measurements, outage runbook, and failure-injection tests. No database DDL is authorized in WID-0.

### WID-D11 — Audit

Do not assume the existing evidence recorder is automatically suitable for security audit. Prove durable actor attribution, append/integrity properties, redaction, retention, read access, and fail-closed behavior for issuance/admin operations.

**Evidence required:** data contract, threat analysis, retention/access policy, and persistence failure tests.

### WID-D12/D13 — Delegation and environment

Initial release should not support delegated identity. Development/test, staging, and production must have independent issuer configuration, keys, audiences, and workload registry namespaces. Production credentials must never be valid in non-production and vice versa.

**Evidence required:** environment matrix and cross-environment token rejection tests.

## 5. WID-0 threat model starter

| Threat | Attack path | Required control | Verification evidence |
|---|---|---|---|
| Workload impersonation | Caller supplies another workload's `sub` or registry ID | Bootstrap identity mapped server-side to registered workload | Forged subject/identity tests |
| Token replay | Stolen bearer token reused | Short TTL, audience restriction, revocation; sender constraint if justified | Replay and revocation tests |
| Capability escalation | Caller requests `admin` or edits claims | Server-side grant intersection and deny-by-default catalogue | Escalation/unknown-capability tests |
| Cross-domain confusion | Human token accepted as workload or vice versa | Separate issuer, verifier, audience, typed principal | Cross-verifier rejection tests |
| Cross-environment use | Staging token presented to production | Separate issuer, keys, audience, registry | Environment mismatch tests |
| Signing-key compromise | Private key theft or unauthorized signing | KMS/HSM custody, restricted signing identity, emergency rotation/revocation | Key compromise tabletop and rotation drill |
| Revocation bypass | Revocation store unavailable or stale | Fail-closed lookup and bounded cache/propagation | Fault injection and stale-cache tests |
| JWKS abuse | Unknown `kid` causes repeated remote fetch | Rate-limited refresh, timeout, size limits, cache policy | Fetch amplification tests |
| Audit repudiation | Issuance/admin action lacks actor evidence | Durable actor-attributed audit with integrity controls | Missing actor and persistence failure tests |
| Issuer SSRF/key substitution | Token header directs verifier to attacker key URL | Issuer-pinned JWKS; ignore token-supplied key URLs | Malicious header tests |

## 6. WID-0 exit criteria

WID-0 may close only when all of the following exist:
1. explicit maintainer decision for every WID-D01 through WID-D13 item (architectural baseline ratified; evidence and TBD parameter resolution still outstanding);
2. independent security review or documented sole-maintainer compensating review with unresolved risks;
3. issuer and environment namespace evidence;
4. algorithm/key custody compatibility evidence (no keys created);
5. bootstrap trust chain and threat model;
6. audience and token-lifetime rationale;
7. capability catalogue and operation mapping;
8. revocation source/consistency/outage contract;
9. audit event and persistence contract;
10. requirement-to-test mapping and a WID-1 threat-model plan.

A green CI run cannot substitute for these decisions or evidence.

## 7. Explicit authorization boundary

This brief authorizes documentation and design review only. It does NOT authorize:
- creating or exporting signing keys;
- creating bootstrap credentials or issuing JWTs;
- changing Supabase Auth settings, hooks, claims, or keys;
- changing `naeos.db` or any database schema/data/grants;
- staging or production configuration or deployment;
- activating workload identity on any endpoint;
- enabling agent/tool execution or expanding capabilities.

## 8. Review record

| Reviewer | Outcome | Date | Evidence |
|---|---|---|---|
| Maintainer | Approved conservative WID-D01–WID-D13 architectural baseline; all unsupported technical values remain TBD | 2026-12-13 | Explicit approval recorded in project coordination; ratification comment on PR #91 |
| Independent security reviewer | Pending | Pending | Required before implementation acceptance |

**Current status: WID-0 OPEN — architectural baseline ratified; technical evidence and TBD resolution pending.**
