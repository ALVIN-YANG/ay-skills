---
name: ay-architecture-review
description: Assess an existing architecture proposal or system against its workload and operating constraints. Use when the main question is whether boundaries, ownership, dependency failures, deployment choices, or architectural tradeoffs hold up, including 架构评审, 审技术方案, and 架构选型复核.
---

# AY Architecture Review

Assess the consequential decisions in the supplied architecture. Stay read-only unless a change is authorized.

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

## Establish the review context

Identify the target decision and its intended business outcome. Read the supplied design, requirements, prior decisions, applicable project rules, and available workload, deployment and runtime evidence within scope. Use the [architecture standard](references/architecture-standard.md). If missing priorities, failure guarantees, or workload facts could change the verdict, ask all material questions together and wait for answers before assessing. Never guess the workload or supply missing author intent.

For an explicitly document-only handoff check, missing decisions can themselves be findings. Identify the section and the choice left to the implementer. Ask for context before judging which option should win.

## Challenge the design

When checking work you just authored, use a fresh reviewer context if available. Give it the agreed criteria and artifacts so it can reach its own judgment.

Trace the relevant user or operator journey across boundaries. Identify who owns each state, which dependencies share a failure, and how the system behaves during recovery. Test the stated choice against a credible simpler alternative under the same constraints. Respect a documented tradeoff when the cost stays within the agreed limits.

Lead with material findings in severity order. Give the exact source, triggering scenario, expected outcome, and consequence. Separate a demonstrated conflict from a significant claim awaiting measurement. For the latter, identify the smallest observation that could settle it. State the scope of a clean review and any outstanding proof. Offer a redesign only when requested.
