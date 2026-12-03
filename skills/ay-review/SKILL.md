---
name: ay-review
description: Start a review when its scope is unclear, or compare requirements, design, contracts, implementation and delivery evidence across handoffs. Use when asked where to start a review, or for 跨环节核对、端到端验收 and 交付证据. A specific source-code, database or architecture review can use its specialist directly.
---

# AY Review

## Approval contract

<!-- ay-contract:start -->
- Read the full request and investigate discoverable facts before asking the user.
- Treat review, diagnosis, explanation, and planning as read-only unless the user also requests change.
- Treat a precise instruction as approval when target, observable result, and acceptance boundary are clear.
- A broad outcome authorizes investigation, not file or artifact changes based on choices the agent must invent.
- For a materially underspecified change, present one recommended proposal and wait for approval.
- After approval, execute autonomously inside the approved boundary; do not ask about ordinary implementation details.
- Reopen approval only when new evidence changes behavior, architecture, data contracts, dependencies, scope, risk, cost, rollback, or external actions.
- Perform external actions only when the request or approved proposal includes them. Confirm the exact target before an irreversible action.
- Preserve unrelated and user-authored work. Verify the real requested outcome before claiming completion.
<!-- ay-contract:end -->

## Review index

Identify what the user wants assessed before loading more instructions.

- Code behavior, maintainability, or performance → `ay-code-review`
- Schema, constraints, indexes, or migrations → `ay-database-review`
- System boundaries, failure modes, or architecture tradeoffs → `ay-architecture-review`
- Consistency across handoffs or delivery evidence → continue below

For a specialist question, read and apply the matching skill from the available catalog. For a cross-stage review, bring in a specialist only when its judgment could change a specific finding. Read the relevant references on demand. If a specialist is unavailable, use project evidence and primary sources, and state any resulting limit. When asked only for guidance, identify the relevant checks.

## Establish the comparison

Identify the user outcome, the agreed scope, and the handoffs to compare. Read the supplied material and its discoverable sources. A document can contain both sides of a handoff. If missing requirements, artifacts, or release targets could change the conclusion, ask directly for all material missing inputs in one message and wait. Explain what each input lets you assess.

## Trace a real outcome

Follow one meaningful action from its requirement to the consumer that must observe the result. Check the same identity, state transitions, failure and retry outcomes, and ownership where the action crosses a boundary. Prioritize paths affected by this change. Distinguish an approved exception or explicitly deferred feature from an accidental omission.

For each discrepancy, cite both sides, describe the triggering situation and its consequence, and check whether another layer already reconciles the difference. When the task is to identify unresolved decisions in a handoff, name the missing decision and the affected consumer. Leave the choice to its owner.

Tie a delivery claim to evidence at the level it asserts. A successful build can support a build claim. An on-device, deployed, or published claim needs evidence for the relevant target and version.

## Report

Lead with confirmed mismatches in order of impact. State the assumptions or missing proof that limit the conclusion and identify the owner of any unresolved decision when known. Apply changes only within an explicitly approved repair scope.
