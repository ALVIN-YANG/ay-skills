from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch, Mock


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


import eval_catalog
import run_journey_evals
import run_product_evals


class CodexSkillIsolationTests(unittest.TestCase):
    def test_global_paths_are_disabled_without_disabling_workspace_copies(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            home = root / "home"
            configured = root / "custom codex"
            global_skill = home / ".agents/skills/retired/SKILL.md"
            legacy_skill = configured / "skills/legacy/SKILL.md"
            nested_skill = home / ".agents/skills/parent/modes/child/SKILL.md"
            workspace_skill = root / "workspace/.agents/skills/retired/SKILL.md"
            for path in (global_skill, legacy_skill, nested_skill, workspace_skill):
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("original content\n")
            (configured / "skills/alias").symlink_to(global_skill.parent, target_is_directory=True)

            with (
                patch.object(Path, "home", return_value=home),
                patch.dict(eval_catalog.os.environ, {"CODEX_HOME": str(configured)}),
            ):
                args = eval_catalog.codex_skill_isolation_args()
                self.assertEqual(args[0], "-c")
                entries = tomllib.loads(args[1])["skills"]["config"]
                paths = [entry["path"] for entry in entries]
                for path in (global_skill, legacy_skill, nested_skill):
                    self.assertEqual(paths.count(str(path.resolve())), 1)
                    self.assertEqual(path.read_text(), "original content\n")
                self.assertNotIn(str(workspace_skill.resolve()), paths)
                self.assertTrue(all(entry["enabled"] is False for entry in entries))

    def test_journey_and_product_baseline_disable_global_skills(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            configured = root / "home"
            global_skill = configured / "skills/ay-product/SKILL.md"
            global_skill.parent.mkdir(parents=True)
            global_skill.write_text("global material")
            output = root / "out"
            output.write_text("result")
            with (
                patch.object(Path, "home", return_value=configured),
                patch.dict(eval_catalog.os.environ, {"CODEX_HOME": str(configured)}),
                patch("subprocess.run", return_value=Mock(returncode=0)) as run,
            ):
                run_journey_evals.run_prompt(root, root / "a", "test", output, None, 5)
                run_product_evals.run_codex(root, output, "test", root / "b", None, 5)
            self.assertEqual(run.call_count, 2)
            for call in run.call_args_list:
                command = call.args[0]
                settings = tomllib.loads(command[command.index("-c") + 1])
                self.assertIn({"path": str(global_skill.resolve()), "enabled": False},
                              settings["skills"]["config"])


if __name__ == "__main__":
    unittest.main()
