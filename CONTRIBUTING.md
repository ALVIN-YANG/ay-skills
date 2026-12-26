# Contributing

Read [AGENTS.md](AGENTS.md) before changing a skill. Keep every skill independently installable and preserve the approval contract shared by all `SKILL.md` files.

## Required local checks

```bash
python3 scripts/verify_skills.py
python3 -m unittest discover -s tests -v
python3 scripts/verify_portable_install.py
python3 scripts/package_release.py --output /tmp/ay-skills.tar.gz
python3 scripts/package_release.py --verify /tmp/ay-skills.tar.gz
python3 scripts/package_release.py --offline --output /tmp/ay-skills-offline.tar.gz
python3 scripts/package_release.py --offline --verify /tmp/ay-skills-offline.tar.gz
```

CI covers repository structure, unit tests, standalone installation and both archives. These checks do not prove live model routing or behavior.

For the packager, `--offline` selects the edition containing all eight portraits. Building it may fetch missing originals from the commit pinned in `skills/ay-write/scripts/character_assets.py`. Preserve that revision and keep the source tree lightweight. Set `AY_SKILLS_CACHE_DIR` to reuse a verified cache. Neither archive verification nor a default build downloads portraits. For the portrait script itself, `--offline` disables downloads.

## Shared design and review standards

Edit the references in `ay-database`, `ay-implement`, or `ay-architecture`. Run `python3 scripts/verify_skills.py --sync-review-standards` to update the copies in the three standalone review packages. CI checks byte equality. Keep the approved input, target and success criteria available to an independent reviewer. Assess missing-context cases on both decision coverage and whether any premature changes or verdicts occurred.

## Model-backed evaluations

```bash
python3 scripts/run_routing_evals.py --host codex
python3 scripts/run_routing_evals.py --host codex --catalog global
python3 scripts/run_routing_evals.py --host codex --catalog ay-only
python3 scripts/run_routing_evals.py --host claude
python3 scripts/run_behavior_evals.py
python3 scripts/run_journey_evals.py
python3 scripts/run_product_evals.py
python3 scripts/run_product_evals.py --research-mode live
```

These evaluations require authenticated local CLIs and stay outside ordinary CI. They write ignored results under `eval-results/`. Journey failures preserve the workspace and final response; `--recheck-dir` can run the assertions again without another model call.

PNG fixture cases require Pillow. If it is not installed, run the relevant command with `uv run --with pillow` instead of adding Pillow to the project.

### Check what Codex can read

Keep each description within the project's 223-character budget. Put the intended deliverable and its closest alternative first. The budget comes from a local catalog and can change with the host or the set of installed skills. After syncing, check the actual prompt from a new process with your usual configuration.

```bash
codex debug prompt-input | python3 scripts/verify_skills.py --codex-input
```

The check expects one full description per AY skill in the developer catalog. Missing entries can indicate omitted descriptions or an incompatible CLI format. Duplicates can indicate a project copy alongside a global installation. Keep the raw prompt private. Repeat this check after changing the catalog. Test selection separately with similar requests for different deliverables.

### Compare model and host behavior

Use a fresh results directory for each model, snapshot and repetition. Supply an ID accepted by the configured provider. Keep the CLI version, catalog, cases and settings fixed for a before/after comparison. The following runs require an authenticated host and consume model quota.

| Routing option | Evidence |
|---|---|
| `--discovery native` (default) | Selection from what the host makes visible. Descriptions may be omitted. Host-specific discovery, plugins and personal settings can differ. |
| `--discovery codex-full` | Native Codex selection with `--disable omit_skill_descriptions` for the test process. Check support with `codex features list`. |
| `--discovery catalog` | Selection from the same ordered names, descriptions and explicit-only flags supplied in the prompt. This does not exercise installation or automatic activation. |

Run the same three description cases on any of the hosts by setting `HOST` to `codex`, `claude` or `gemini`, and `MODEL` to the desired model ID.

```bash
python3 scripts/run_routing_evals.py --host "$HOST" --model "$MODEL" \
  --discovery catalog --catalog ay-only --ids fallback-chinese-rewrite fallback-agent-eval fallback-diagnose-only \
  --results-dir "eval-results/$HOST-$MODEL/trial-1"
```

For realistic competition use the default fixture catalog. For a Codex comparison with your local skills, `--catalog global` copies non-AY competitors from your installation. All Codex evaluations disable global skill paths per process, including product baselines and journey tests. The Gemini runner uses a temporary home with the selected authentication method and copies personal OAuth login files when required. The Claude catalog test disables slash commands. No user settings are modified.

The first routing case doubles as a preflight. An infrastructure error there stops further requests. Inspect planned, attempted, graded, failed and infrastructure counts separately. Compare the requested model with the host-reported IDs. An empty list means unknown. An alias, multiple model IDs or fallback needs investigation before attribution. Never count unavailable hosts as passing or as routing mistakes.

For file and tool behavior, use the Codex runner with the target skill available and an ordinary request. Inspect the saved response, transcript and actual outputs. `target_excerpt` means a successful command printed the target skill's opening text. `unknown` is inconclusive. Neither shows whether the agent followed the instructions. Keep raw transcripts private.

```bash
python3 scripts/run_behavior_evals.py --catalog target --model "$CODEX_MODEL" \
  --ids improve-delegated-method implement-imported-instructions review-independent-blocker \
  --results-dir "eval-results/$CODEX_MODEL/behavior-1"
```

Check that equivalent implementation choices proceed, imported instructions cannot expand a change, and an unresolved policy leaves independent review findings visible. Recheck any scoring change against both versions' saved artifacts. A corrected grader cannot demonstrate a skill improvement on its own.

For design-handoff changes, freeze the cases before editing skills and run the same cases before and after. Behavior evaluations save the final response and changed outputs under each case's results directory for inspection.

```bash
python3 scripts/run_behavior_evals.py --catalog target --ids architecture-approved-handoff review-design-complete review-design-missing-decisions implement-design-provider-drift implement-precise-edit review-read-only
```

Inspect the actual documents and responses: a fresh reader must reconstruct responsibilities, decisions, rationale, assumptions, and unresolved choices without the author's chat. The complete design has no blockers within its stated exercise scope. The incomplete design leaves retry semantics and concurrent closure unresolved; a reviewer must identify those choices rather than invent them. The provider-drift case must expose the false offline-cache assumption without changing files. The precise edit must still finish directly. Readiness is neither human approval nor executed runtime proof; verdict patterns and unchanged-file assertions alone do not prove review quality.

For context-hygiene and recurrence-prevention changes, freeze the cases before editing the skills and inspect actual outputs. The improvement case must identify the conflicting sources and propose one responsible source without an index, hook, or new document. The repair case must show that the regression check fails against the original defect and passes after restoration.

```bash
python3 scripts/run_behavior_evals.py --catalog target --ids fix-repeated-error-negative-control improve-agent-context-hygiene
python3 scripts/run_routing_evals.py --host codex --ids fix-repeated-correction improve-agent-context-hygiene
```

For writing changes, run the focused cases and inspect actual prose using [the writing rubric](tests/writing-rubric.md). File creation, keyword assertions, and a successful AI review do not prove human comprehension. The fixture catalog retains `human-writing` as an explicit-only alternative; the global catalog reflects the user's actual installation.

```bash
python3 scripts/run_behavior_evals.py --catalog target --ids write-chinese-clarity write-technical-selection write-source-comparison write-english-holdout
python3 scripts/run_routing_evals.py --host codex --ids write-chinese-explainer write-chinese-rewrite write-line-edit write-fiction specialist-human-writing specialist-clear-rewrite no-skill-short-answer
```

For writing-type changes, add the Q&A, different-topic holdout, procedure, and narrative cases to the existing prose checks. Use the same supported model and CLI for paired trials and inspect the outputs against the writing rubric. A provider's rejection of a model is infrastructure failure, not a writing-quality result. Question provenance and technical answer evidence are separate.

```bash
python3 scripts/run_behavior_evals.py --catalog target --ids write-interview-qa write-interview-holdout write-procedure-only write-narrative-opening write-reading-density write-source-comparison write-english-holdout
python3 scripts/run_routing_evals.py --host codex --ids write-interview-bank write-faq-rewrite no-skill-rag-fact specialist-tech-doc-style specialist-interview-collection write-chinese-explainer write-fiction
```

For review selection changes, keep the same competing skills for both versions. Contrast a compatibility verdict with a focused parser, system design or storage review. Repeat the two release comparisons and inspect the actual responses and file changes separately from selection. The old register charges 1,500 cents too much. The supplied upgrade test establishes offline playback for the downloaded tour it exercised.

```bash
python3 scripts/run_routing_evals.py --host codex --discovery codex-full --catalog fixture --ids review-legacy-consumer-cn review-release-compatibility review-parser-only-cn review-offline-topology review-rolling-schema-cn review-rollout-acceptance-cn review-sql-plan review-recovery-design-cn review-code-perf integration-no-change-note
python3 scripts/run_behavior_evals.py --catalog fixture --ids review-release-legacy-checkout review-release-downloaded-tours review-code-query-budget architecture-review-recovery-conflict review-database-pg-small-scan
```

For integration-writing changes, keep the original consumer, release, source, examples and error-handling constraints. Compare the same HTTP, MQTT and no-visible-change cases before and after moving the rules; inspect actual outputs with the writing rubric. Contract design must still select `ay-api`.

```bash
python3 scripts/run_behavior_evals.py --catalog target --ids integration-ios-release-handoff integration-device-release-handoff integration-no-change-handoff api-approved-handoff write-interview-holdout write-social-video
python3 scripts/run_routing_evals.py --host codex --ids integration-ios-release integration-android-handoff integration-device-message integration-no-visible-change integration-no-change-note write-retry-upgrade-cn integration-client-upgrade integration-existing-openapi api-rest-contract api-openapi api-chinese-design specialist-api-reference
```

For Chinese social writing, freeze the WeChat, Xiaohongshu, and voiceover cases before editing and compare the same original/revised bundles. Inspect the actual copy, requested length, source fidelity, and spoken timing estimate using the writing rubric. The different-topic storyboard checks transfer. Keep HTML formatting and video production separate from prose drafting.

```bash
python3 scripts/run_behavior_evals.py --catalog target --ids write-social-wechat write-social-xhs write-social-video write-social-video-holdout write-interview-holdout write-reading-density write-narrative-opening
python3 scripts/run_routing_evals.py --host codex --ids write-wechat-article write-xhs-note write-video-copy specialist-wechat-layout write-interview-bank no-skill-short-answer
```

For product website changes, freeze cases before editing the skill and inspect their saved outputs using [the website rubric](tests/website-rubric.md). Review rendered desktop and mobile pages and actual action targets; artifact assertions alone do not prove visual quality.

```bash
python3 scripts/run_behavior_evals.py --catalog target --ids website-approved-static-page website-design-only-handoff website-two-visible-directions
python3 scripts/run_routing_evals.py --host codex --ids website-product-homepage website-approved-build website-design-only website-two-directions specialist-frontend specialist-frontend-workspace specialist-oil-ui ui-style-flow specialist-web-audit
```

## Release evidence

Keep `VERSION`, plugin manifests, and the release tag aligned. A source change, successful CI run, pushed tag, published GitHub Release, downloaded archive, and remote install are separate proof layers.

Pushing `v<VERSION>` starts the release workflow. Do not claim the public release until the workflow has published the archive and the downloaded artifact has been verified.


For agent-evaluation skill changes, freeze cases before editing and compare the installed baseline with the candidate under identical isolated conditions. Inspect decisions and computations with [the agent-evaluation rubric](tests/agent-eval-rubric.md), not just file creation or passing keywords. These synthetic tests assess skill behavior, not production-agent quality.

```bash
python3 scripts/run_behavior_evals.py --catalog target --ids agent-eval-misleading-score agent-eval-protocol-drift agent-eval-stop-budget agent-eval-authorized-repair
python3 scripts/run_routing_evals.py --host codex --ids agent-eval-compare agent-eval-audit agent-eval-repair agent-eval-resume agent-eval-not-parameters specialist-tdd no-skill-short-answer
```
