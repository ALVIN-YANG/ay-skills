---
name: ay-database-review
description: Review an existing database schema, DDL, indexes, or migration plan. Use when asked for schema review, 数据库表设计评审、审查建表 SQL、索引或迁移评审, including data integrity, access paths, concurrency and migration safety. Exclude creating a design, diagnosing a live incident, or executing migrations.
---

# AY Database Review

Determine whether the supplied design or change meets its database contract.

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

## Establish the review inputs

Read the target schema or diff, requirements, existing data shape, migrations, writers and representative queries. Apply the [database standard](references/database-standard.md) and the relevant engine reference: [PostgreSQL](references/postgresql.md), [MySQL or MariaDB](references/mysql.md), or [SQLite](references/sqlite.md). Check version-sensitive claims against the relevant release's primary documentation.

When any missing input could change the decision, hold the assessment. Directly ask the user for all outstanding facts and evidence in one message, explain why they matter, and wait. Withhold both approval and rejection while a business rule, target version, data profile or operating limit remains unresolved. Reuse any answers already supplied.

## Report what the evidence supports

When checking work you just authored, use a fresh reviewer context if available. Give it the agreed criteria and artifacts so it can reach its own judgment.

Trace a business operation to the actual keys, constraints, transaction or query and its callers. For a migration, consider existing rows and old and new writers at each step. Use a concrete counterexample or representative plan to test a claim. A proposed experiment or estimated cost is not an observed outcome.

Report consequential findings in severity order. Locate the affected object or migration, state the triggering data or sequence, show the impact and suggest a focused correction or verification. Separate observed defects from unverified performance or rollout claims. If the evidence supports the design, say so. Keep review read-only unless fixes are requested.
