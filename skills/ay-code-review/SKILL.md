---
name: ay-code-review
description: Review source code, a pull request, branch, commit, diff, or named module for requirement gaps, correctness, maintainability, simplicity, and performance. Use when checking code quality, reviewing a change before merge, or examining a specific implementation tradeoff, including 代码审查、审 PR、性能评审、可维护性 and 过度设计. Use for staged or named code and ordinary diff reviews. When available, a dedicated fixed-base reviewer leads a request comparing a branch to both its originating issue and repository standards.
---

# AY Code Review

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

## Establish scope

Read [the code standard](references/code-standard.md), project instructions, supplied requirements and artifacts before judging the work. Identify the target, the comparison point for a change, and the guarantees the caller relies on. For a module review, inspect the named code and its callers directly. Respect the requested focus.

If a material fact remains undiscoverable, directly ask the user for all missing information that could change the judgment in one message. Name the affected decisions and wait for the answers before giving the verdict. Merely listing decisions for someone else to settle does not request the input. An explicit technical guarantee or repository rule can be checked directly.

## Review independently

When checking work you just authored, use a fresh reviewer context if available. Give it the agreed criteria and artifacts so it can reach its own judgment.

Use the approved requirements, applicable project decisions, actual code and tests as evidence. Independently trace the important paths through callers, implementation and affected consumers. Examine failure, retry, concurrency, compatibility or scale where the change touches them. Test a concrete counterexample or explain the reachable code path and why existing safeguards miss it.

For a diff, distinguish introduced regressions from pre-existing issues. For structural suggestions, show the change that becomes harder or unsafe and the behavior a simpler alternative must preserve. Apply the code standard's workload and measurement rules to performance findings.

## Report

Lead with actionable findings in severity order. Give the file and tightest relevant location, triggering conditions, observable impact and supporting evidence. Separate blocking defects, optional improvements and material verification gaps. If there are no findings, say so and state what you checked. Apply fixes only when the request also authorizes them.
