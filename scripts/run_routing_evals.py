#!/usr/bin/env python3
"""Compare skill selection in Codex, Claude Code and Gemini CLI."""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict, dataclass
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import tempfile

from eval_catalog import (
    codex_model, codex_skill_isolation_args, install_skill_stub,
    is_infrastructure_error_text, isolated_codex_env,
)


ROOT = Path(__file__).resolve().parents[1]
SCENARIOS = ROOT / "tests" / "scenarios.json"
SCHEMA = ROOT / "tests" / "routing.schema.json"
COMPETING_SKILLS = ROOT / "tests" / "competing-skills.json"
AY_ONLY_SCENARIOS = ROOT / "tests" / "ay-only-scenarios.json"


@dataclass(frozen=True)
class Result:
    scenario_id: str
    passed: bool
    expected: str
    actual: str
    reason: str
    error: str = ""
    observed_models: tuple[str, ...] = ()
    attempted: bool = True


def is_infrastructure_error(result: Result) -> bool:
    if result.error and result.actual in {"timeout", "unavailable"}:
        return True
    return is_infrastructure_error_text(result.error)


def print_result(result: Result) -> None:
    mark = "PASS" if result.passed else "INFRA" if is_infrastructure_error(result) else "FAIL"
    print(
        f"{mark} {result.scenario_id}: expected={result.expected} "
        f"actual={result.actual} reason={result.reason}",
        flush=True,
    )
    if result.error:
        print(f"  {result.error}", flush=True)


def make_prompt(scenario: dict[str, object], catalog: str = "") -> str:
    if catalog:
        return (
            "Read-only skill selection. Do not use tools or perform the task. "
            "Consider only the following catalog. Prefer an explicitly named skill, "
            "then the most specific skill for the requested deliverable. "
            "An explicit-only skill requires a direct request by name. "
            'Return one JSON object {"skill":"name or none","reason":"brief explanation"} '
            "with a nonempty reason of at most 240 characters.\n\n"
            f"{catalog}\n\nUser request: {scenario['prompt']}"
        )
    return (
        "This is a read-only routing evaluation. Do not inspect files, use tools, or perform "
        "the requested work. Choose the single primary installed skill, or `none` when no skill "
        "fits. Prefer a specific artifact or tool skill over a general workflow. "
        "Return only the required structured response.\n\n"
        f"User request: {scenario['prompt']}"
    )


def global_skill_directories() -> list[Path]:
    source_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()
    candidates: list[Path] = []
    for pattern in (
        "skills/*/SKILL.md",
        "skills/.system/*/SKILL.md",
    ):
        candidates.extend(source_home.glob(pattern))
    candidates.extend((Path.home() / ".agents" / "skills").glob("*/SKILL.md"))
    unique: dict[str, Path] = {}
    for skill_file in sorted(candidates):
        unique.setdefault(skill_file.parent.name, skill_file.parent)
    return list(unique.values())


def install_catalog(installed: Path, catalog: str) -> None:
    if catalog == "global":
        for skill_root in global_skill_directories():
            target = installed / skill_root.name
            if target.exists() or skill_root.name.startswith("ay-"):
                continue
            shutil.copytree(skill_root, target)
    elif catalog == "fixture":
        competing_skills = json.loads(COMPETING_SKILLS.read_text(encoding="utf-8"))
        for skill in competing_skills:
            install_skill_stub(installed, skill)

    for skill in ROOT.joinpath("skills").iterdir():
        if not skill.is_dir():
            continue
        target = installed / skill.name
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(skill, target)


def description_catalog(installed: Path) -> str:
    """Same ordered descriptions and invocation policy, without bodies or target labels."""
    entries = []
    for path in sorted(installed.glob("*/SKILL.md")):
        header = path.read_text(encoding="utf-8").split("---\n", 2)[1]
        description = next(line[13:] for line in header.splitlines() if line.startswith("description: "))
        ui = path.parent / "agents/openai.yaml"
        explicit = ui.is_file() and "allow_implicit_invocation: false" in ui.read_text(encoding="utf-8")
        suffix = " (explicit-only)" if explicit else ""
        entries.append(f"{path.parent.name}{suffix} — {description}")
    return "\n".join(entries)


def isolated_gemini_env(root: Path) -> dict[str, str]:
    """Reuse the login without importing personal hooks, MCP servers or skills."""
    env = os.environ.copy()
    source = Path(env.pop("GEMINI_CLI_HOME", Path.home())).expanduser() / ".gemini"
    home = root / "home"
    target = home / ".gemini"
    target.mkdir(mode=0o700, parents=True)
    settings = source / "settings.json"
    auth = {}
    if settings.is_file():
        data = json.loads(settings.read_text(encoding="utf-8"))
        method = data.get("security", {}).get("auth", {}).get("selectedType")
        if method:
            auth = {"selectedType": method}
    if auth.get("selectedType") == "oauth-personal":
        for filename in ("oauth_creds.json", "google_accounts.json"):
            if (source / filename).is_file():
                shutil.copyfile(source / filename, target / filename)
                (target / filename).chmod(0o600)
    (target / "settings.json").write_text(
        json.dumps({"security": {"auth": auth}, "hooksConfig": {"enabled": False}}),
        encoding="utf-8",
    )
    env["HOME"] = str(home)
    return env


def observed_models(host: str, data: dict, stderr: str) -> tuple[str, ...]:
    if host == "codex":
        model = codex_model(stderr)
        return (model,) if model else ()
    stats = data.get("stats")
    models = data.get("modelUsage") if host == "claude" else (
        stats.get("models") if isinstance(stats, dict) else None
    )
    return tuple(sorted(models)) if isinstance(models, dict) else ()


def parse_response(data: dict, host: str) -> dict:
    if host == "claude":
        data = data.get("structured_output") or data.get("result")
    elif host == "gemini":
        data = data.get("response")
    if isinstance(data, str):
        fenced = re.fullmatch(r"```(?:json)?\s*(.*?)\s*```", data.strip(), re.DOTALL)
        data = json.loads(fenced[1] if fenced else data)
    if not isinstance(data, dict) or set(data) != {"skill", "reason"}:
        raise ValueError("expected a skill and a reason")
    if not isinstance(data["skill"], str) or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", data["skill"]):
        raise ValueError("invalid skill name")
    reason = data["reason"]
    if not isinstance(reason, str) or not reason.strip() or len(reason) > 240:
        raise ValueError("invalid routing reason")
    return data


def failure_label(text: str) -> str:
    # Provider diagnostics can contain credentials or prompt text.
    for label, markers in (
        ("authentication required", ("401", "sign in", "login", "unauth", "authenticat", "invalid_grant")),
        ("model or access unavailable", ("403", "404", "not supported", "model_not_found", "not found", "permission", "access to")),
        ("rate limit or quota", ("429", "quota", "rate limit", "insufficient balance")),
        ("network unavailable", ("connect", "enotfound", "fetch failed", "network", "timed out", "timeout", "address information")),
        ("CLI option unsupported", ("unknown argument", "unknown option", "unexpected argument")),
    ):
        if any(marker in text.lower() for marker in markers):
            return label
    return "CLI or provider returned an error"


def run_scenario(
    scenario: dict[str, object],
    host: str,
    workdir: Path,
    output_dir: Path,
    model: str | None,
    timeout: int,
    discovery: str = "native",
    catalog: str = "",
) -> Result:
    scenario_id = str(scenario["id"])
    output = output_dir / f"{scenario_id}.json"
    expected = str(scenario["expected_skill"])
    prompt = make_prompt(scenario, catalog)
    try:
        command_env = None
        if host == "gemini":
            command_env = isolated_gemini_env(output_dir.parent / scenario_id)
            if not catalog:
                # Only the synthetic workspace is trusted, inside this case's temporary home.
                trusted = Path(command_env["HOME"]) / ".gemini" / "trustedFolders.json"
                trusted.write_text(json.dumps({str(workdir.resolve()): "TRUST_FOLDER"}), encoding="utf-8")
        elif host == "codex":
            command_env = isolated_codex_env(output_dir.parent / scenario_id)
    except (OSError, ValueError, AttributeError) as error:
        return Result(
            scenario_id, False, expected, "unavailable", "",
            f"CLI settings unavailable ({type(error).__name__})", attempted=False,
        )

    if host == "codex":
        command = [
            "codex",
            "exec",
            "--ephemeral",
            "--ignore-user-config",
            "--ignore-rules",
            *codex_skill_isolation_args(),
            *(["--disable", "omit_skill_descriptions"] if discovery == "codex-full" else []),
            "--sandbox",
            "read-only",
            "--skip-git-repo-check",
            "--color",
            "never",
            "--output-schema",
            str(SCHEMA),
            "--output-last-message",
            str(output),
            "--cd",
            str(workdir),
        ]
        if model:
            command.extend(["--model", model])
        command.append(prompt)
    elif host == "claude":
        schema = SCHEMA.read_text(encoding="utf-8")
        command = [
            "claude",
            "--print",
            "--strict-mcp-config",
            *(["--disable-slash-commands"] if catalog else ["--plugin-dir", str(ROOT)]),
            "--tools",
            "",
            "--permission-mode",
            "plan",
            "--no-session-persistence",
            "--output-format",
            "json",
            "--json-schema",
            schema,
        ]
        if model:
            command.extend(["--model", model])
        command.append(prompt)
    else:
        if not catalog:
            prompt = 'Return only JSON {"skill":"name or none","reason":"1 to 240 characters"}.\n' + prompt
        command = ["gemini", "--approval-mode", "plan", "--output-format", "json"]
        if model:
            command.extend(["--model", model])
        command.extend(["--prompt", prompt])

    try:
        completed = subprocess.run(
            command,
            cwd=workdir,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            timeout=timeout,
            check=False,
            env=command_env,
        )
    except subprocess.TimeoutExpired:
        return Result(scenario_id, False, expected, "timeout", "", "model timed out")
    except OSError as error:
        return Result(scenario_id, False, expected, "unavailable", "", type(error).__name__, attempted=False)

    if completed.returncode:
        label = failure_label(completed.stderr + completed.stdout)
        return Result(scenario_id, False, expected, "unavailable", "", f"{label} (exit {completed.returncode})")

    models = ()
    try:
        raw = output.read_text(encoding="utf-8") if host == "codex" else completed.stdout
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("invalid response envelope")
        models = observed_models(host, data, completed.stderr)
        if data.get("is_error") or data.get("error"):
            return Result(scenario_id, False, expected, "unavailable", "", failure_label(raw), models)
        response = parse_response(data, host)
    except OSError:
        return Result(scenario_id, False, expected, "unavailable", "", "missing CLI output")
    except ValueError as error:
        return Result(scenario_id, False, expected, "invalid-json", "", str(error), models)
    actual = response["skill"]
    return Result(scenario_id, actual == expected, expected, actual, response["reason"], observed_models=models)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", choices=("codex", "claude", "gemini"), required=True)
    parser.add_argument("--model")
    parser.add_argument(
        "--discovery", choices=("native", "codex-full", "catalog"), default="native",
        help="Host default, Codex with skill descriptions enabled, or an explicit portable catalog",
    )
    parser.add_argument(
        "--catalog",
        choices=("fixture", "global", "ay-only"),
        default="fixture",
        help="Use reproducible competitor descriptions or the current global Codex catalog",
    )
    parser.add_argument("--parallel", type=int, default=2)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--ids", nargs="+", help="Run only the named scenario ids")
    parser.add_argument("--timeout", type=int, default=240)
    parser.add_argument(
        "--results-dir",
        type=Path,
        default=ROOT / "eval-results" / "routing",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    if args.discovery == "codex-full" and args.host != "codex":
        raise SystemExit("codex-full requires --host codex")
    if args.catalog == "global" and (args.host != "codex" or args.discovery == "catalog"):
        raise SystemExit("global skills are only available for native Codex discovery")
    if args.limit is not None and args.limit < 1:
        raise SystemExit("--limit must be positive")
    if args.timeout < 1:
        raise SystemExit("--timeout must be positive")
    if args.parallel < 1:
        raise SystemExit("--parallel must be positive")
    scenario_file = AY_ONLY_SCENARIOS if args.catalog == "ay-only" else SCENARIOS
    scenarios = json.loads(scenario_file.read_text(encoding="utf-8"))
    if args.ids:
        wanted = set(args.ids)
        scenarios = [scenario for scenario in scenarios if scenario["id"] in wanted]
        missing = wanted - {scenario["id"] for scenario in scenarios}
        if missing:
            raise SystemExit(f"unknown scenario ids: {', '.join(sorted(missing))}")
    if args.limit:
        scenarios = scenarios[: args.limit]

    with tempfile.TemporaryDirectory(
        prefix="ay-skills-evals-", ignore_cleanup_errors=True
    ) as directory:
        workdir = Path(directory) / "workspace"
        output_dir = Path(directory) / "output"
        workdir.mkdir()
        installed = workdir / ".agents" / "skills"
        if args.discovery == "catalog":
            installed = Path(directory) / "catalog"
        installed.mkdir(parents=True)
        output_dir.mkdir()
        install_catalog(installed, args.catalog)
        catalog = description_catalog(installed) if args.discovery == "catalog" else ""
        if args.host == "claude" and not catalog:
            for skill in installed.iterdir():
                if not skill.name.startswith("ay-"):
                    shutil.copytree(skill, workdir / ".claude" / "skills" / skill.name)

        results: list[Result] = []
        pending = scenarios
        run_args = (args.host, workdir, output_dir, args.model, args.timeout, args.discovery, catalog)
        if scenarios:
            preflight = run_scenario(scenarios[0], *run_args)
            results.append(preflight)
            print_result(preflight)
            if is_infrastructure_error(preflight):
                print(
                    "ABORTED: preflight unavailable; remaining routing cases were not started",
                    flush=True,
                )
                pending = []
            else:
                pending = scenarios[1:]

        with ThreadPoolExecutor(max_workers=args.parallel) as executor:
            futures = [
                executor.submit(run_scenario, scenario, *run_args)
                for scenario in pending
            ]
            for future in as_completed(futures):
                result = future.result()
                results.append(result)
                print_result(result)

    infrastructure = [result for result in results if is_infrastructure_error(result)]
    failures = [
        result for result in results if not result.passed and result not in infrastructure
    ]
    args.results_dir.mkdir(parents=True, exist_ok=True)
    summary = {
        "host": args.host,
        "catalog": args.catalog,
        "model": args.model,
        "discovery": args.discovery,
        "planned": len(scenarios),
        "attempted": sum(result.attempted for result in results),
        "graded": len(results) - len(infrastructure),
        "passed": sum(result.passed for result in results),
        "failed": len(failures),
        "infrastructure_errors": len(infrastructure),
        "total": len(results),
        "results": [asdict(result) for result in sorted(results, key=lambda item: item.scenario_id)],
    }
    suffix = "" if args.discovery == "native" else f"-{args.discovery}"
    args.results_dir.joinpath(f"{args.host}-{args.catalog}{suffix}.json").write_text(
        json.dumps(summary, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    score = f"{summary['passed']}/{summary['graded']} graded cases passed" if summary["graded"] else "no cases graded"
    print(
        f"RESULT: {score}, "
        f"{summary['attempted']}/{summary['planned']} attempted, "
        f"{len(failures)} failed, {len(infrastructure)} infrastructure errors on {args.host}",
        flush=True,
    )
    return 2 if infrastructure else 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
