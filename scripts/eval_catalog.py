"""Catalog isolation and observations for the local evaluation runners only."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil


def codex_model(stderr: str) -> str | None:
    header = re.search(
        r"(?m)^OpenAI Codex v[0-9][\w.+-]*\n--------\nworkdir: [^\n]+\n"
        r"model: ([\w./:-]+)\nprovider: ",
        re.split(r"(?m)^user$", stderr, maxsplit=1)[0],
    )
    return header[1] if header else None


def is_infrastructure_error_text(text: str) -> bool:
    lowered = text.lower()
    return any(
        marker in lowered
        for marker in (
            "connectionrefused",
            "unable to connect to api",
            "failed to lookup address information",
            "stream disconnected before completion",
            "error sending request for url",
            "model is not supported when using codex with a chatgpt account",
        )
    )


def codex_skill_isolation_args() -> list[str]:
    """Keep global skill discovery from leaking into the installed eval catalog."""
    source_home = Path(os.environ.get("CODEX_HOME", Path.home() / ".codex")).expanduser()
    roots = (Path.home() / ".agents" / "skills", source_home / "skills", Path("/etc/codex/skills"))
    paths: set[Path] = set()
    for root in roots:
        if root.is_dir():
            paths.update(path.resolve() for path in root.rglob("SKILL.md"))
            paths.update(path.resolve() for path in root.glob("*/SKILL.md"))
    if not paths:
        return []
    entries = ",".join(
        "{path=" + json.dumps(str(path)) + ",enabled=false}" for path in sorted(paths)
    )
    return ["-c", "skills.config=[" + entries + "]"]


def isolated_codex_env(root: Path) -> dict[str, str]:
    env = os.environ.copy()
    source_home = Path(env.get("CODEX_HOME", Path.home() / ".codex")).expanduser().resolve()
    isolated_home = root / "codex-home"
    isolated_home.mkdir(mode=0o700, parents=True)
    auth = source_home / "auth.json"
    if auth.is_file():
        isolated_auth = isolated_home / "auth.json"
        shutil.copy2(auth, isolated_auth)
        isolated_auth.chmod(0o600)
    env["CODEX_HOME"] = str(isolated_home)
    return env


def install_skill_stub(installed: Path, skill: dict[str, str | bool]) -> None:
    skill_root = installed / str(skill["name"])
    if skill_root.exists():
        return
    skill_root.mkdir()
    skill_root.joinpath("SKILL.md").write_text(
        "---\n"
        f"name: {skill['name']}\n"
        f"description: {skill['description']}\n"
        "---\n\n"
        f"Use this skill for {skill['name']} tasks.\n",
        encoding="utf-8",
    )
    if skill.get("allow_implicit_invocation") is False:
        agents = skill_root / "agents"
        agents.mkdir()
        agents.joinpath("openai.yaml").write_text(
            "policy:\n  allow_implicit_invocation: false\n", encoding="utf-8"
        )
