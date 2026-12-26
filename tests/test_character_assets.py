from __future__ import annotations

from hashlib import sha256
import importlib.util
import io
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "skills/ay-write/scripts/character_assets.py"
SPEC = importlib.util.spec_from_file_location("character_assets", SCRIPT)
assert SPEC and SPEC.loader
portraits = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(portraits)


class CharacterAssetsTests(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        root = Path(directory.name).resolve()
        self.skill = root / "ay-write"
        self.skill.mkdir()
        self.enterContext(patch.object(portraits, "ROOT", self.skill))
        self.enterContext(patch.dict(os.environ, AY_SKILLS_CACHE_DIR=str(root / "cache")))
        self.download = self.enterContext(patch.object(portraits, "urlopen"))
        self.data = b"test portrait"
        expected = (len(self.data), sha256(self.data).hexdigest())
        self.enterContext(patch.dict(portraits.ASSETS, {"kimi.png": expected}))
        self.bundled = self.skill / "assets/characters/kimi.png"
        self.cached = portraits.cache_dir() / "kimi.png"

    def test_only_requested_portrait_downloads_then_works_offline(self) -> None:
        self.download.return_value = io.BytesIO(self.data)
        with (
            patch.object(sys, "argv", ["resolver", "kimi", "kimi.png"]),
            patch("sys.stdout", new_callable=io.StringIO) as out,
        ):
            self.assertEqual(portraits.main(), 0)
            self.assertEqual(out.getvalue().splitlines(), [str(self.cached)])
        self.assertEqual(portraits.get_asset("kimi.png", offline=True), self.cached)
        self.assertEqual(portraits.get_asset("kimi.png"), self.cached)
        self.download.assert_called_once_with(f"{portraits.SOURCE}/kimi.png", timeout=30)
        self.assertEqual(self.cached.read_bytes(), self.data)
        self.assertEqual(list(self.skill.iterdir()), [])

    def test_offline_edition_uses_bundled_copy_first(self) -> None:
        self.bundled.parent.mkdir(parents=True)
        self.bundled.write_bytes(self.data)
        self.assertEqual(portraits.get_asset("kimi.png"), self.bundled)
        self.assertFalse(self.cached.parent.exists())
        self.bundled.write_bytes(b"x" * len(self.data))
        with self.assertRaises(FileNotFoundError):
            portraits.get_asset("kimi.png", offline=True)
        self.download.assert_not_called()

    def test_corrupt_cache_is_replaced_only_after_verification(self) -> None:
        self.cached.parent.mkdir(parents=True)
        bad = b"x" * len(self.data)
        self.cached.write_bytes(bad)
        for response in (bad, self.data[:-1], self.data + b"x"):
            self.download.return_value = io.BytesIO(response)
            with self.assertRaisesRegex(OSError, "verification"):
                portraits.get_asset("kimi.png")
            self.assertEqual(self.cached.read_bytes(), bad)
        self.download.return_value = io.BytesIO(self.data)
        self.assertEqual(portraits.get_asset("kimi.png").read_bytes(), self.data)
        self.assertEqual(list(self.cached.parent.iterdir()), [self.cached])

    def test_timeout_creates_no_partial_files(self) -> None:
        self.download.side_effect = TimeoutError("private connection details")
        with self.assertRaisesRegex(OSError, "kimi.png") as failure:
            portraits.get_asset("kimi.png")
        self.assertNotIn("private connection details", str(failure.exception))
        self.assertFalse(self.cached.exists())

    def test_paths_and_unknown_names_are_rejected_before_network_use(self) -> None:
        for name in ("../kimi.png", "/tmp/kimi.png", "invented.png"):
            with self.assertRaises(ValueError):
                portraits.get_asset(name)
        with patch.dict(os.environ, AY_SKILLS_CACHE_DIR=str(self.skill / "cache")):
            with self.assertRaisesRegex(OSError, "outside"):
                portraits.get_asset("kimi.png")
        self.download.assert_not_called()


if __name__ == "__main__":
    unittest.main()
