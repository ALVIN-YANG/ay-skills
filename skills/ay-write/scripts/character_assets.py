#!/usr/bin/env python3
"""Resolve selected AY Write portrait references without modifying the skill."""

from __future__ import annotations

import argparse
from hashlib import sha256
from http.client import HTTPException
import os
from pathlib import Path
import tempfile
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
REVISION = "8cd7f15fc01cb5710eaf3240d90e50d183fb48f5"
SOURCE = (
    f"https://raw.githubusercontent.com/ALVIN-YANG/ay-skills/{REVISION}"
    "/skills/ay-write/assets/characters"
)
ASSETS = {
    "chatgpt.png": (2061125, "505eaa29ef9849d87aadd85c0b653a7534b9c3b10ca466ec17e5243e175dfbc4"),
    "claude.png": (2253138, "8bc29a6bb1d800d9ad315fe0b086baef28b547f25b20ab249e4d6a524dd90308"),
    "deepseek.png": (2004490, "cf51edcfd172b8a04a8b0748cea307b665333237c40f410968c0341a0f49f8ca"),
    "gemini.png": (2064572, "fe251660bb837db2bf3faeea373415fa644436d3c23bb59db273b060d3de6e4e"),
    "glm.png": (2215474, "5d5df20add6678d3c85d27ec1ca1a147cc06b65e15e61d7eba6fae556f00355b"),
    "grok.png": (2300040, "c6e7c263bac87cc9c204219046b9e39d7be8ac83dec4cfa472dcbbef9f9ef0c5"),
    "kimi.png": (1958764, "91b5e2434ac23433a3879ba842bb05cef8e2692bf093891d2042f1b5d77d9e42"),
    "qwen.png": (2305564, "56b570d82fb33c883ea7642efb0c612873034af9e99edec341a0957547872175"),
}


def cache_dir() -> Path:
    default = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "ay-skills"
    root = Path(os.environ.get("AY_SKILLS_CACHE_DIR") or default).expanduser()
    directory = (root / "ay-write" / "characters" / REVISION).resolve()
    if directory.is_relative_to(ROOT):
        raise OSError("Choose a portrait cache outside the installed skill")
    return directory


def _valid(path: Path, size: int, digest: str) -> bool:
    if not path.is_file() or path.stat().st_size != size:
        return False
    return sha256(path.read_bytes()).hexdigest() == digest


def get_asset(filename: str, *, offline: bool = False) -> Path:
    """Return a verified local PNG. Only approved filenames can form a path or URL."""
    if filename not in ASSETS:
        raise ValueError(f"Unknown portrait {filename!r}")
    size, digest = ASSETS[filename]
    bundled = ROOT / "assets" / "characters" / filename
    if _valid(bundled, size, digest):
        return bundled
    cached = cache_dir() / filename
    if _valid(cached, size, digest):
        return cached
    if offline:
        raise FileNotFoundError(f"No verified offline copy of {filename}")
    try:
        with urlopen(f"{SOURCE}/{filename}", timeout=30) as response:
            data = response.read(size + 1)
    except (OSError, HTTPException) as exc:
        raise OSError(
            f"Cannot download {filename} ({type(exc).__name__}). "
            "Check connectivity or use the offline edition."
        ) from exc
    if len(data) != size or sha256(data).hexdigest() != digest:
        raise OSError(f"Downloaded {filename} failed size or SHA-256 verification")

    cached.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    temp = tempfile.NamedTemporaryFile(dir=cached.parent, delete=False)
    try:
        with temp:
            temp.write(data)
        Path(temp.name).replace(cached)
    finally:
        Path(temp.name).unlink(missing_ok=True)
    return cached


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline", action="store_true", help="never access the network")
    parser.add_argument("portraits", nargs="+", help="one or more names, e.g. kimi chatgpt.png")
    args = parser.parse_args()
    names = [name if name.endswith(".png") else name + ".png" for name in args.portraits]
    for name in names:
        if name not in ASSETS:
            parser.error(f"unknown portrait {name!r}. Choose from {', '.join(ASSETS)}")
    for name in dict.fromkeys(names):
        try:
            print(get_asset(name, offline=args.offline))
        except OSError as exc:
            parser.exit(1, f"{exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
