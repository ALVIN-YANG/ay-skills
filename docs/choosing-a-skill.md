# Choosing a skill

Choose the primary skill from the work you need delivered. A domain or artifact-specific skill should lead; AY Skills supplies an approval or evidence boundary only where it helps.

## Common product handoff

A typical sequence is:

```text
ay-product → ay-ui → ay-architecture → ay-api → ay-database → ay-implement → ay-write
```

This is guidance, not a required pipeline. Move architecture earlier when feasibility blocks UI. Use `ay-write` for the client handoff when another team consumes the changed contract. Start with `ay-review` when the review scope is unclear. It points to focused reviews as needed and checks consistency across handoffs. Every skill can also run alone from approved inputs.

## Common overlaps

| Request | Primary skill |
|---|---|
| Design, audit, or run agent behavior evaluations and evaluation-driven repairs | `ay-agent-eval`; ordinary code review and unit testing keep their own skills |
| Apply a real expert's published framework to an open decision | `ay-expert-lens`; the domain skill still owns a concrete artifact or execution |
| Simulate an expert or celebrity in the first person | A dedicated persona skill; `ay-expert-lens` does not impersonate people |
| Design a product homepage, marketing website, or landing page; build it within approved scope | `ay-website`; respect an explicitly selected builder or design skill |
| Design application screens and interaction states before frontend implementation | `ay-ui`; a dedicated frontend skill leads general web UI implementation |
| Design a new API, event, or message contract | `ay-api` |
| Document an approved or implemented contract for one client and release | `ay-write` |
| Generate an exhaustive public reference from OpenAPI | A dedicated API reference generator |
| Upload or submit an App Store release, check review state, or recover from rejection | A dedicated App Store release skill |
| Produce truthful store screenshots from a release build | `ay-store-screenshots` |
| Produce and install Apple AppIcon or `.icns` assets | A dedicated Apple icon asset skill when available; `ay-icon` leads an open metaphor and direction |
| Diagnose a failure without a requested repair | A dedicated diagnosis workflow; use `ay-fix` when the repair should also be completed |
| Choose or deepen a module interface or seam | A dedicated codebase-design skill; use `ay-improve` after the boundary is settled |
| Will older clients still charge the right amount after this release? Check handoffs or scope a review | `ay-review` can use old code as evidence of the consumer outcome |
| Which line in the discount parser miscalculates the total? Check implementation, regressions or performance | `ay-code-review`. A dedicated branch reviewer can compare a fixed base against an issue and repository standards |
| Can the proposed offline checkout design meet its recovery target? Evaluate an existing architecture | `ay-architecture-review` checks boundaries, dependencies and recovery |
| Is the migration safe while old and new registers write concurrently? Audit constraints, indexes or query plans | `ay-database-review` checks evidence for the actual engine and version |
| Write or rewrite authored Chinese or English prose | `ay-write`, including prose-only articles; respect an explicitly selected alternative |
| Shorten the assistant's immediately preceding answer | A dedicated clear-response skill, not the authored-writing workflow |

If two skills still appear to overlap, install only the one that owns the immediate deliverable or name it explicitly in the request.
