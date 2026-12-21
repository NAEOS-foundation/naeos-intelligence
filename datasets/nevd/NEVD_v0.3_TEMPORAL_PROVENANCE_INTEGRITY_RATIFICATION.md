# NEVD v0.3 Temporal Provenance Manifest — Integrity Policy Ratification

**Status:** OWNER-RATIFIED LIMITED DECISION  
**Scope:** Integrity baseline for the separate temporal-provenance manifest  
**Source dataset:** NEVD v0.2 (immutable)

## Ratified decision

1. SHA-256 is the required integrity-digest baseline for v1 of the provenance manifest.
2. Digital signatures are **not mandatory for v1**.
3. Digital signatures remain a future hardening option. Their adoption requires a separately approved design for signer identity, key custody, key rotation, revocation, and verification policy.

## Scope limitations

This ratification approves only the integrity-baseline choice. It does not, by itself, ratify every technical detail in the manifest technical-contract proposal, including timestamp semantics, canonicalization rules, append-only/supersession mechanics, clock trust, or validator implementation.

The SHA-256 digest provides integrity checking against an independently trusted expected digest; it does not authenticate who created or approved a manifest assertion.

## Non-mutation and fail-closed requirements

- The NEVD v0.2 archive and source records remain unchanged.
- No provenance timestamps or field-level assertions may be fabricated.
- Missing, conflicting, unverifiable, or post-cutoff provenance remains ineligible.
- No model-input field is approved by this decision.
- Manifest entries must be backed by verifiable source evidence before operational use.

## Approval boundary

This decision is not benchmark-release approval, dataset-label approval, PR merge approval, or authorization to publish unsupported provenance claims.

