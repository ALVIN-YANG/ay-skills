---
name: ay-database
description: Design or revise a database model and migration plan. Use when choosing a database, defining tables, collections, indexes, transactions, or producing an ERD or DDL, including 数据库设计、设计表结构、编写建表 SQL. Exclude independent reviews of existing schema or migrations and requests to execute DDL.
---

# AY Database

Design storage for the business rules and workload of the selected engine.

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

## Establish the design inputs

Read the supplied requirements, architecture, API, schema, migrations and application access paths. Apply the [database standard](references/database-standard.md). If missing or conflicting information would change the design, ask all outstanding material questions together and wait for answers before drafting. Check that each proposed business state, transition, uniqueness scope and nullability rule follows from the supplied contract. If the design depends on an unstated choice, collect it with the other open questions and wait before creating a schema or handoff. Labeling a business assumption does not settle it.

Preserve an existing engine unless the requested outcome justifies a change. When engine choice is open, compare the smallest credible options against the workload and operational constraints. For the selected engine, use [PostgreSQL](references/postgresql.md), [MySQL or MariaDB](references/mysql.md), or [SQLite](references/sqlite.md). Check version-sensitive decisions against the deployed release's primary documentation.

## Deliver the design

Map approved domain terms to storage names consistently across tables and consumers. Show how the model enforces the critical rules, serves the requested reads and writes, and changes safely from the current state. Give the reasoning and a concrete verification case for consequential choices. Preserve the API contract independently of physical storage.

Produce the requested design or handoff. Identify which claims follow from engine semantics, which were exercised and which still need verification. Design approval alone does not authorize live migrations.
