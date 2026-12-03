# Database design and review standard

Apply the criteria that affect the requested decision. Use the relevant database product and version, deployment constraints, actual callers, business rules and workload. A design records how a requirement will be met. A review checks the same requirement against the proposed or existing objects.

## Integrity and ownership

- Define the meaning, units, precision and allowed values of fields where ambiguity changes behavior. Distinguish an unknown value from an explicit default. Map each entity's identifier, owner, lifecycle and relationships to the keys and constraints that implement them.
- Express a business rule with its scope and lifetime. Identify every write path and where the rule is enforced. For tenant-scoped data, try a cross-tenant reference. For a required value, try an omitted value, an explicit null and a valid boundary value.
- For an operation spanning multiple writes, state the atomic unit and the result after a retry, failure or competing update. For example, two simultaneous inserts can both pass a preliminary existence check. Identify the constraint or transaction behavior that decides the outcome.
- Match deletion, retention, audit, sensitive-data access and recovery to the actual policy. Check child records and alternate writers when a parent changes or disappears.

## Access paths and cost

- Connect each consequential index or storage choice to an enforced constraint or an actual read or write. For a query, record its predicates, joins, ordering and expected result size. Consider write cost and existing indexes. Apply partitioning or denormalization only for a demonstrated need.
- For a performance conclusion, use representative parameters, data volumes and distributions. Compare plans before and after a change where available. Distinguish optimizer estimates from measured latency, rows processed and resource usage. Explain what remains unverified when only a schema is supplied.

## Migration and recovery

- For an existing system, walk from the current data to the target schema. Trace old and new readers and writers through rollout. Check for old rows that violate a new constraint and writes that can race with a backfill. Identify lock, rebuild, disk, and availability effects relevant to the deployed engine.
- Make interrupted changes recoverable. Check restart behavior, post-change integrity and the recovery path for irreversible data changes. Rehearse material migrations with representative data before claiming runtime safety. Describe remaining operational proof separately from static conclusions.

GitLab's [database review guidelines](https://docs.gitlab.com/development/database_review/) illustrate query-plan comparisons and migration evidence in a production project.
