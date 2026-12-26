# AY Skills

[![Tests](https://img.shields.io/github/actions/workflow/status/ALVIN-YANG/ay-skills/test.yml?branch=main&style=flat-square&label=tests)](https://github.com/ALVIN-YANG/ay-skills/actions/workflows/test.yml)
[![Release](https://img.shields.io/github/v/release/ALVIN-YANG/ay-skills?style=flat-square)](https://github.com/ALVIN-YANG/ay-skills/releases)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)](LICENSE)

[简体中文](README.zh-CN.md)

AY Skills is a set of nineteen standalone skills for coding agents. Each skill defines when the agent can proceed, when a decision needs your approval, and what evidence counts as done.

## Quick start

List the skills, then choose what to install:

```bash
npx skills@latest add ALVIN-YANG/ay-skills -l
npx skills@latest add ALVIN-YANG/ay-skills
```

Describe the outcome you need. To select a skill explicitly, use `$ay-implement` in Codex or the installed slash command in Claude Code.

```text
Add CSV export to this app and verify the result.
```

## Lightweight and offline installs

The default install and `ay-skills-vX.Y.Z.tar.gz` include every skill. Text, diagrams and user-supplied references need no portrait downloads. For recurring characters, `ay-write` checks local files first and fetches only the missing portraits from a pinned GitHub revision. It verifies size and SHA-256 before caching them under `${XDG_CACHE_HOME:-~/.cache}/ay-skills`. Set `AY_SKILLS_CACHE_DIR` to override this location.

For all eight portraits, download `ay-skills-vX.Y.Z-offline.tar.gz` from [Releases](https://github.com/ALVIN-YANG/ay-skills/releases/latest). Extract into a fresh directory and copy the complete skill folders you want from `skills/` into your host's skills directory, keeping `ay-write/assets/` intact. Offline coverage applies to the reference files. Generating new images still requires an image tool.

To fetch one portrait manually, run `python3 scripts/character_assets.py kimi` inside the installed `ay-write` folder (Python 3.9+, standard library). Add `--offline` to accept only verified local files.

## Skill selection across hosts

The same 19 [Agent Skills](https://agentskills.io/specification) work from the requested deliverable. The host selects the model and available tools. Names and descriptions guide selection. Load the body and relevant references for the selected task.

- **Codex** may expose only names when `codex features list` shows `omit_skill_descriptions` enabled. Try `codex --disable omit_skill_descriptions` for one session when similar skills compete. Including descriptions costs additional context.
- **Claude Code** supports individual skill folders and the plugin below. Use the command shown by your host, including any plugin namespace.
- **Gemini CLI** can discover complete skill folders in a trusted project's `.agents/skills/`. Keep any bundled scripts and references. Check discovery with `gemini skills list`. See the [Gemini CLI guide](https://geminicli.com/docs/cli/skills/).

Check discovery, selection and completed tasks separately. See [the evaluation guide](CONTRIBUTING.md) for cross-model checks.

## How it behaves

- A clear request runs directly. The agent chooses routine methods and exercises delegated judgment.
- When behavior, architecture, contracts, dependencies, scope, risk, cost or recovery depend on an open decision, the agent recommends a direction and waits on that choice. Independent approved work continues.
- External actions require authorization. An uncertain write calls for a state check before any retry.
- Reviews stay read-only unless fixes are requested.

The skills are independent. They do not require a router, shared runtime, modes, hooks, telemetry, automatic commits, or planning files.

## Skills

### Plan and design

| Skill | Use it for |
|---|---|
| [`ay-expert-lens`](skills/ay-expert-lens/SKILL.md) | Apply a real expert's documented framework to an open decision |
| [`ay-product`](skills/ay-product/SKILL.md) | Research a product idea and define a focused, testable direction |
| [`ay-ui`](skills/ay-ui/SKILL.md) | Choose a visual direction, design screens, and prepare a UI handoff |
| [`ay-website`](skills/ay-website/SKILL.md) | Design product websites, compare visual directions, and verify responsive pages |
| [`ay-architecture`](skills/ay-architecture/SKILL.md) | Set system boundaries, ownership, deployment, and failure behavior |
| [`ay-api`](skills/ay-api/SKILL.md) | Design consumer-facing APIs, events, webhooks, and service contracts |
| [`ay-database`](skills/ay-database/SKILL.md) | Design schemas, indexes, transactions, and migrations for the exact engine |

### Build and hand off

| Skill | Use it for |
|---|---|
| [`ay-implement`](skills/ay-implement/SKILL.md) | Implement an approved change and verify the result |
| [`ay-fix`](skills/ay-fix/SKILL.md) | Confirm a bug's cause, then make the smallest useful repair |
| [`ay-improve`](skills/ay-improve/SKILL.md) | Refactor or optimize from a measured baseline |
| [`ay-database-review`](skills/ay-database-review/SKILL.md) | Review a schema, access paths, concurrency, and migrations for its engine |
| [`ay-code-review`](skills/ay-code-review/SKILL.md) | Review implementation, regressions, maintainability, and performance in the actual stack |
| [`ay-architecture-review`](skills/ay-architecture-review/SKILL.md) | Evaluate architectural decisions against business and failure scenarios |
| [`ay-review`](skills/ay-review/SKILL.md) | Start a review when scope is unclear or trace an outcome across delivery stages |

### Specialized work

| Skill | Use it for |
|---|---|
| [`ay-agent-eval`](skills/ay-agent-eval/SKILL.md) | Evaluate agent outcomes, measurement quality, and bounded repair experiments |
| [`ay-audio`](skills/ay-audio/SKILL.md) | Build or debug streaming TTS and voice playback on Apple platforms |
| [`ay-write`](skills/ay-write/SKILL.md) | Write articles, Q&A, social content, video scripts, and client integration handoffs |
| [`ay-icon`](skills/ay-icon/SKILL.md) | Design and install store or launcher icons |
| [`ay-store-screenshots`](skills/ay-store-screenshots/SKILL.md) | Produce reproducible App Store screenshots from shipped UI |

Since v0.13.0, `ay-integration-docs` is part of `ay-write`. Update to `ay-write` and remove the old standalone skill from existing installations. API contract design remains in `ay-api`.

See [Choosing a skill](docs/choosing-a-skill.md) for common overlaps and a typical product handoff.

## One example

```text
You: Add offline mode.

AY: I found that the app currently assumes a live connection. I recommend making
cached data read-only offline, showing when it became stale, and leaving queued
writes out of this change. I will check cold launch, reconnect, and stale-data
behavior. Approve this boundary?

You: Approved.

AY: Implemented the approved flow and ran the focused tests. Queued writes remain
out of scope; real-device reconnect behavior is the only unverified surface.
```

## Evidence in this repository

The test suite checks routing, behavior, protected files, reproducible assets, portable installation, release archives, and multi-skill handoffs. The three end-to-end journeys—FieldLog, PairDown, and NextStop—are synthetic fixtures, not claims of user research or production adoption. Their inputs and assertions live in [`tests/journey-scenarios.json`](tests/journey-scenarios.json).

Development commands and the limits of each proof layer are in [CONTRIBUTING.md](CONTRIBUTING.md).

## Other install options

Install all nineteen skills for Codex and Claude Code:

```bash
npx skills@latest add ALVIN-YANG/ay-skills -s '*' -a codex claude-code -g -y
```

<details>
<summary>Claude Code plugin and maintenance commands</summary>

```text
/plugin marketplace add ALVIN-YANG/ay-skills
/plugin install ay-skills@ay-skills
```

```bash
npx skills@latest list -g
npx skills@latest update -g
npx skills@latest remove ay-audio -g
```

</details>

AY Skills follows the [Agent Skills specification](https://agentskills.io/specification). The Codex manifest is for local marketplace testing and a possible future directory submission; this repository does not claim a public Codex plugin listing.

## Acknowledgements and license

The project is original work informed by several agent-skill and app-delivery projects. The exact sources, licenses, and boundaries are recorded in [docs/influences.md](docs/influences.md).

[MIT](LICENSE) © 2026 Alvin Yang
