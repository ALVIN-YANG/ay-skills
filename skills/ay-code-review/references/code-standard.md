# Code implementation and review standard

## Decide what wins

Start with the approved behavior, supported consumers and data, project rules, and the versions actually deployed. Preserve observable behavior outside the change, including permissions, errors, compatibility and data invariants. For two approaches that satisfy these constraints, prefer the simpler one to understand, verify, and change within the existing codebase. Respect an equally sound choice. A preference becomes a blocking finding only when it violates an applicable requirement or has a demonstrable consequence. [Google code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html)

## Choose boundaries

Keep each business rule with its owner. Before reusing code, verify that the callers share the same semantics and change together. Split responsibilities that change independently or have different lifecycles, dependencies, or side effects. Keep related logic together when a split only forwards calls. Keep a function at one level of abstraction, public interfaces narrow, and domain names consistent. Avoid unrelated code accumulating under names such as `util` or `common`.

AY caps each new or changed handwritten source file, including tests, at 20,000 bytes. Measure bytes on disk. Generated files, vendored code and lockfiles are exempt. Split oversized files by responsibility.

## Verify behavior and cost

Trace a real caller through state changes and observable effects. Where work can fail partway, retry or overlap, identify what has already taken effect and what prevents duplicate or lost work. Check behavior with existing data and consumers. Choose a test or observation that would fail if the specific guarantee broke.

For performance claims, identify the workload, scale and limiting resource. Query or call counts can establish growth. Claims about latency, throughput, or savings need comparable measurements under representative conditions. Weigh improvements against write cost, resource use, complexity and operational cost where relevant.

## Apply the actual stack

Read dependency manifests, versions, configuration and neighboring code before applying language or framework advice. Check the maintainer's version-appropriate guidance when runtime semantics or an unfamiliar contract could change the decision. For example:

- In Go, trace request cancellation to the database call that accepts the context. [Go database cancellation](https://go.dev/doc/database/cancel-operations)
- In Spring's default proxy mode, check whether a call enters through the proxy before relying on a method's transaction annotation. [Spring transaction semantics](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html)
- In React, derive values from current props and state during rendering when possible. Reserve Effects for synchronization with external systems. [React Effects](https://react.dev/learn/you-might-not-need-an-effect)

For other stacks, apply the same decision to the actual runtime and its documentation. Formatting and stylistic conventions come from the project.
