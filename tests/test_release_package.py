from __future__ import annotations

import hashlib
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "package_release", ROOT / "scripts" / "package_release.py"
)
assert SPEC and SPEC.loader
package_release = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = package_release
SPEC.loader.exec_module(package_release)


class ReleasePackageTests(unittest.TestCase):
    def test_archive_matches_checkout_and_contains_every_skill(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "ay-skills.tar.gz"
            package_release.build_archive(archive, ROOT)
            self.assertEqual(package_release.verify_archive(archive, ROOT), [])
            packaged = package_release.manifest(ROOT)["files"]
            self.assertIn("CONTRIBUTING.md", packaged)
            self.assertIn("docs/choosing-a-skill.md", packaged)
            self.assertIn("docs/choosing-a-skill.zh-CN.md", packaged)
            self.assertIn("docs/influences.md", packaged)
            self.assertIn("skills/ay-write/scripts/character_assets.py", packaged)
            self.assertFalse(any(name.startswith("skills/ay-write/assets/characters/") for name in packaged))

    def test_lightweight_archive_ignores_local_portraits(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            portrait = root / package_release.CHARACTER_DIR / "kimi.png"
            portrait.parent.mkdir(parents=True)
            portrait.write_bytes(b"left over from an offline installation")
            self.assertNotIn(portrait, package_release.release_files(root))

    def test_editions_are_distinct_and_verification_never_fetches_portraits(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            light = root / "light.tar.gz"
            full = root / "offline.tar.gz"
            assets = {}
            for name in package_release.characters.ASSETS:
                data = name.encode()
                assets[name] = (len(data), hashlib.sha256(data).hexdigest())
                (root / name).write_bytes(data)
            self.assertEqual(len(assets), 8)
            with patch.object(package_release.characters, "ASSETS", assets), patch.object(
                package_release.characters, "get_asset", side_effect=lambda name: root / name
            ) as resolve:
                package_release.build_archive(light)
                resolve.assert_not_called()
                package_release.build_archive(full, offline=True)
                self.assertEqual(resolve.call_count, len(assets))
                resolve.reset_mock()
                self.assertEqual(package_release.verify_archive(full, offline=True), [])
                self.assertTrue(package_release.verify_archive(full))
                self.assertTrue(package_release.verify_archive(light, offline=True))
                resolve.assert_not_called()
                damaged = {"skills/ay-write/assets/characters/kimi.png": b"changed"}
                package_release.build_archive(full, content_overrides=damaged, offline=True)
                errors = package_release.verify_archive(full, offline=True)
                self.assertTrue(any("hash mismatch" in error and "kimi.png" in error for error in errors))

    def test_failed_portrait_check_preserves_existing_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "previous.tar.gz"
            output.write_bytes(b"previous")
            with patch.object(package_release.characters, "get_asset", return_value=output):
                with self.assertRaisesRegex(ValueError, "invalid offline asset"):
                    package_release.build_archive(output, offline=True)
            self.assertEqual(output.read_bytes(), b"previous")

    def test_verifier_rejects_unreadable_archive(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "broken.tar.gz"
            archive.write_text("not an archive", encoding="utf-8")
            errors = package_release.verify_archive(archive, ROOT)
            self.assertTrue(any("could not be read" in error for error in errors))

    def test_verifier_rejects_tampered_member_content(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            archive = Path(directory) / "tampered.tar.gz"
            package_release.build_archive(
                archive,
                ROOT,
                {"skills/ay-product/SKILL.md": b"tampered\n"},
            )
            errors = package_release.verify_archive(archive, ROOT)
            self.assertTrue(any("hash mismatch" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
