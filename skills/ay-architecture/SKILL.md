---
name: ay-architecture
description: Design or revise a system architecture before implementation. Use when choosing module boundaries, data ownership, integration, deployment shape, or tradeoffs, including 技术架构, 后端架构, 系统拆分, or 单体还是微服务. A request to assess an existing architecture is an architecture review.
---

# AY Architecture

Choose the simplest system shape that satisfies the product and its real constraints.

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

## Establish the design context

Read requirements, approved user flows, existing decisions, code, deployment configuration and available workload evidence. Where a product UI is planned, work from its approved flows unless a feasibility decision blocks UI design. Use the [architecture standard](references/architecture-standard.md) to select the scenarios that could change the design. If a missing business priority, operating constraint, or failure guarantee could change the choice, collect all such questions, ask them together and wait for answers before designing. Never invent a target or quietly choose a business priority.

## Choose and justify boundaries

Trace critical journeys using the project's domain terms. Establish module responsibilities, data ownership, trust boundaries, deployment units, and what happens when a dependency fails. Use the existing system as the comparison point. For a new service, start with the simplest deployable shape the constraints permit. Compare credible alternatives for material decisions and explain what evidence justifies additional boundaries.

State the expected benefit, the cost accepted, the condition that would warrant revisiting the decision and the cheapest useful validation. For a change to a running system cover the transition, including compatibility and recovery where relevant. Distinguish measured results, estimates, and proposed checks.

Make the handoff understandable without the conversation. Produce `architecture.md`, an ADR, or a diagram when requested or needed for an approved handoff. Leave endpoint payloads, physical tables and implementation to their respective tasks.
