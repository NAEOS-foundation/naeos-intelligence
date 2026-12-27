# Independent Evidence Contract (Proposed)

Status: Proposed — not implemented as an execution-verification contract.

## 1. Purpose

Prevent an orchestration proposal, planner output, model response, or internal state comparison from being represented as proof that an external action executed successfully.

## 2. Current behavior

The current read-only orchestrator compares the classifier intent with the planner intent. This is an intent-consistency check only. It does not execute a tool and does not independently observe an external outcome.

The event `orchestration.intent_consistency_checked` records that limited scope. Its message must include `scope=intent_consistency` and `execution_verified=false`.

The event `orchestration.completed` means only that the read-only orchestration pipeline completed its own processing and durable evidence write. It must not be interpreted as completion of a proposed task or external execution.

The verification package exposes a declared-value comparison only. Equal non-empty strings produce `matched`; unequal values produce `mismatched`; missing values produce `inconclusive`. The comparison record has a correlation identifier, but no execution identifier, receipt, observation provenance, or execution-verification status. A matching pair alone does not prove source authenticity, independence, integrity, or that an execution occurred.

There is deliberately no string-only API that returns `verified`. Execution verification remains unavailable until the receipt contract below is implemented and validated.

## 3. Required execution receipt

Before any future subsystem may claim an execution was verified, it must produce a durable receipt containing, at minimum:

- request ID and unique execution ID;
- immutable proposal identifier and canonical proposal digest;
- policy decision identifier, policy version, and decision outcome;
- final authorization decision and the identity of the authorizing principal;
- executor identity and execution boundary identifier;
- execution start/end timestamps and terminal state;
- observation source and observation timestamp;
- expected outcome and observed outcome;
- artifact/result digest where applicable;
- receipt schema version and integrity protection.

Fields that are not applicable must be explicitly absent or marked not applicable under a versioned schema; they must not be silently fabricated.

## 4. Trust and validation requirements

1. The observation must originate from the execution boundary or a designated independent observer, not from the agent's claim.
2. The proposal digest must match the proposal that was authorized.
3. The policy decision must be valid for the same principal, action, target, and policy version.
4. Authorization must be revalidated at the last controllable boundary before side effects.
5. A missing, malformed, stale, mismatched, or unverifiable receipt must fail closed.
6. A timeout or unavailable observer must produce an inconclusive result, never success.
7. Receipt persistence must be durable before success is returned to the caller.
8. Audit records must distinguish proposal, policy decision, authorization, execution, observation, and verification.

## 5. Required negative tests

- planner output matches classifier intent but no execution occurred;
- agent claims success without an executor receipt;
- receipt has a different proposal digest;
- receipt references a different principal or target;
- policy decision is expired or version-mismatched;
- observed result is empty or whitespace-only;
- observation source is untrusted or unavailable;
- receipt persistence fails;
- replayed or duplicated receipt is presented;
- execution result differs from expected outcome.

Every case above must be rejected or reported inconclusive; none may produce a verified execution result.

## 6. Acceptance criteria

This contract is accepted only when an implementation, schema version, persistence path, and adversarial test suite exist. Documentation or string comparison alone is not acceptance evidence.

Until then, NAEOS remains NO-GO for governed execution and must label the existing orchestrator as read-only.
