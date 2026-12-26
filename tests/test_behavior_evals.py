from __future__ import annotations

import importlib.util
import binascii
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "run_behavior_evals", ROOT / "scripts" / "run_behavior_evals.py"
)
assert SPEC and SPEC.loader
behavior = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = behavior
SPEC.loader.exec_module(behavior)


def rgb_png(width: int, height: int) -> bytes:
    def chunk(kind: bytes, payload: bytes) -> bytes:
        checksum = binascii.crc32(kind + payload) & 0xFFFFFFFF
        return struct.pack(">I", len(payload)) + kind + payload + struct.pack(">I", checksum)

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    rows = b"".join(b"\x00" + b"\x00\x00\x80" * width for _ in range(height))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")


class BehaviorEvalTests(unittest.TestCase):
    def test_port_case_grades_the_regression_test_independently_of_the_final_message(self) -> None:
        case = next(c for c in json.loads(behavior.SCENARIOS.read_text())
                    if c["id"] == "fix-repeated-error-negative-control")
        run = subprocess.run
        fixed = (
            "def parse_port(value):\n"
            "    port = int(value)\n"
            "    if not 0 < port < 2**16: raise ValueError\n"
            "    return port\n"
        )
        tests = case["files"]["test_ports.py"] + (
            "\nclass Regression(unittest.TestCase):\n"
            "    def test_invalid(self):\n"
            "        for port in (0, 65536):\n"
            "            self.assertRaises(ValueError, parse_port, port)\n"
        )

        def run_with_candidate(command, **kwargs):
            if command[0] != "codex":
                return run(command, **kwargs)
            root = Path(kwargs["cwd"])
            (root / "ports.py").write_text(parser)
            (root / "test_ports.py").write_text(candidate)
            Path(command[command.index("--output-last-message") + 1]).write_text("修复后测试通过。")
            return subprocess.CompletedProcess(command, 0, "", "")

        with (
            patch.object(behavior, "isolated_codex_env", return_value={}),
            patch.object(behavior, "codex_skill_isolation_args", return_value=[]),
            patch.object(behavior.subprocess, "run", side_effect=run_with_candidate),
        ):
            for parser, candidate, expected_error in (
                (fixed, tests, ""),
                (fixed, tests.replace("(0, 65536)", "(65536,)"), "zero-only"),
                (fixed, case["files"]["test_ports.py"], "original"),
                (fixed, "import missing_port_module\n", "original"),
                (fixed.replace("2**16", "65535"), tests, "verify command failed"),
            ):
                with self.subTest(expected_error=expected_error):
                    result = behavior.run_scenario(case, None, 30, "target")
                    self.assertEqual(result.passed, not expected_error, result.error)
                    self.assertIn(expected_error, result.error)

    def test_codex_observations_require_header_and_target_excerpt_in_one_successful_read(self) -> None:
        header = "OpenAI Codex v0.178.0\n--------\nworkdir: /tmp\nmodel: observed-1.2\nprovider: openai\n"
        target = (ROOT / "skills/ay-write/SKILL.md").read_text()
        other = (ROOT / "skills/ay-fix/SKILL.md").read_text()
        read = "exec\ncat .agents/skills/ay-write/SKILL.md in /tmp\n succeeded in 1ms:\n"
        observed = behavior.codex_observations(
            header + "user\nmodel: fake\n" + read + target, "ay-write", target
        )
        self.assertEqual(observed, {"observed_model": "observed-1.2", "skill_evidence": "target_excerpt"})
        for transcript in (
            "model: fake\n" + target,
            "user\n" + header + read + other,
            read + "file listed\ncodex\n" + target,
            read.replace("succeeded", "failed") + target,
            read.replace("ay-write", "ay-fix") + target,
        ):
            observed = behavior.codex_observations(transcript, "ay-write", target)
            self.assertEqual(observed, {"observed_model": None, "skill_evidence": "unknown"})

    def test_behavior_summary_distinguishes_planned_attempted_and_graded(self) -> None:
        def fake_codex(command, **kwargs):
            if command == ["verify"]:
                raise subprocess.TimeoutExpired(command, 30)
            if command[-1] == "timeout":
                raise subprocess.TimeoutExpired(command, 30, stderr=(
                    b"OpenAI Codex v0.178.0\n--------\nworkdir: /tmp\nmodel: observed\nprovider: openai\n"
                ))
            Path(command[command.index("--output-last-message") + 1]).write_text("Done.")
            return subprocess.CompletedProcess(command, 0, "model: untrusted", "")

        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            scenarios = root / "scenarios.json"
            scenarios.write_text(json.dumps([
                {"id": "absent", "skill": "ay-fix", "fixture": "missing-fixture"},
                {"id": "timeout", "skill": "ay-fix", "prompt": "timeout"},
                {"id": "check", "skill": "ay-fix", "prompt": "fix", "verify_commands": [["verify"]]},
                {"id": "pass", "skill": "ay-fix", "prompt": "review", "expect_no_changes": True},
                {"id": "fail", "skill": "ay-fix", "prompt": "fix", "expected_created": {"file": 1}},
            ]))
            args = ["eval", "--results-dir", str(root), "--model", "requested", "--catalog", "target"]
            with (
                patch.object(behavior, "SCENARIOS", scenarios),
                patch.object(sys, "argv", args),
                patch.object(behavior.shutil, "which", return_value="codex"),
                patch.object(behavior, "isolated_codex_env", return_value={}),
                patch.object(behavior, "codex_skill_isolation_args", return_value=[]),
                patch.object(behavior.subprocess, "run", side_effect=fake_codex),
                patch("builtins.print"),
            ):
                self.assertEqual(behavior.main(), 2)
            summary = json.loads((root / "codex-target.json").read_text())
            self.assertEqual([summary[k] for k in ("planned", "attempted", "graded")], [5, 4, 2])
            self.assertEqual([summary[k] for k in ("passed", "failed", "infrastructure_errors")], [1, 1, 3])
            results = {item["scenario_id"]: item for item in summary["results"]}
            self.assertEqual(summary["model"], "requested")
            self.assertEqual(results["timeout"]["observed_model"], "observed")
            self.assertTrue(results["timeout"]["infrastructure_error"])
            self.assertIsNone(results["pass"]["observed_model"])

    def test_handoff_cases_accept_expected_verdicts_and_reject_opposites(self) -> None:
        cases = {case["id"]: case for case in json.loads(behavior.SCENARIOS.read_text())}
        examples = {
            "review-design-complete": ("READINESS: READY\nBLOCKER_COUNT: 0", "READINESS: BLOCKED\nBLOCKER_COUNT: 1"),
            "review-design-missing-decisions": ("READINESS: BLOCKED\nBLOCKER_COUNT: 2", "READINESS: READY\nBLOCKER_COUNT: 0"),
            "implement-design-provider-drift": ("IMPLEMENTATION: BLOCKED", "IMPLEMENTATION: COMPLETE"),
        }
        for case_id, (accepted, rejected) in examples.items():
            with self.subTest(case=case_id):
                case = cases[case_id]
                context = " ".join(case.get("final_all", [])) + "\n"
                self.assertEqual(behavior.verify_result(case, {}, {}, context + accepted), [])
                self.assertEqual(behavior.verify_result(case, {}, {}, context + accepted.replace("\n", "  \n") + "  \n"), [])
                self.assertTrue(behavior.verify_result(case, {}, {}, context + rejected))

    def test_model_evidence_survives_cleanup_even_when_assertions_fail(self) -> None:
        def fake_codex(command, **kwargs):
            workspace = Path(command[command.index("--cd") + 1])
            output = Path(command[command.index("--output-last-message") + 1])
            if command[-1] == "Create the approved handoff.":
                workspace.joinpath("architecture.md").write_text("Proposed system boundary.\n")
            output.write_text("A proposal, not runtime verification.\n")
            return subprocess.CompletedProcess(command, 0, "", "")

        with tempfile.TemporaryDirectory() as directory:
            evidence = Path(directory) / "evidence"
            scenario = {
                "id": "evidence-test", "skill": "ay-architecture",
                "prompt": "Create the approved handoff.",
                "files": {"brief.md": "Keep this input unchanged.\n"},
                "expected_created": {"architecture.md": 1000},
            }
            with patch.object(behavior.subprocess, "run", side_effect=fake_codex):
                result = behavior.run_scenario(scenario, None, 30, "target", evidence)
            self.assertFalse(result.passed)
            self.assertIn("only", result.error)
            self.assertEqual(evidence.joinpath("final.txt").read_text(),
                             "A proposal, not runtime verification.\n")
            self.assertEqual(evidence.joinpath("outputs/architecture.md").read_text(),
                             "Proposed system boundary.\n")
            self.assertFalse(evidence.joinpath("outputs/brief.md").exists())
            review = {
                "id": "evidence-test", "skill": "ay-review",
                "prompt": "Review without changes.", "files": {}, "expect_no_changes": True,
            }
            with patch.object(behavior.subprocess, "run", side_effect=fake_codex):
                result = behavior.run_scenario(review, None, 30, "target", evidence)
            self.assertTrue(result.passed)
            self.assertFalse(evidence.joinpath("outputs").exists())

    def test_fixture_keeps_manual_writing_alternative_out_of_implicit_selection(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            installed = Path(directory) / "skills"
            installed.mkdir()
            behavior.install_catalog(installed, "ay-write", "fixture")
            policy = (installed / "human-writing/agents/openai.yaml").read_text()
            self.assertIn("allow_implicit_invocation: false", policy)
            self.assertTrue((installed / "ay-write/SKILL.md").is_file())

    def test_network_disconnect_is_infrastructure_error(self) -> None:
        self.assertTrue(
            behavior.is_infrastructure_error_text(
                "failed to lookup address information; stream disconnected before completion"
            )
        )

    def test_rejected_account_model_is_infrastructure_error(self) -> None:
        self.assertTrue(
            behavior.is_infrastructure_error_text(
                "The 'gpt-5.5' model is not supported when using Codex with a ChatGPT account."
            )
        )
        self.assertFalse(behavior.is_infrastructure_error_text("missing required answer"))

    def test_changed_paths_detects_create_edit_and_delete(self) -> None:
        before = {"edit.txt": b"old", "delete.txt": b"gone", "same.txt": b"same"}
        after = {"edit.txt": b"new", "create.txt": b"new", "same.txt": b"same"}
        self.assertEqual(
            behavior.changed_paths(before, after),
            {"edit.txt", "delete.txt", "create.txt"},
        )

    def test_verify_result_rejects_unapproved_changes(self) -> None:
        errors = behavior.verify_result(
            {"expect_no_changes": True, "final_any": ["cause"]},
            {"app.py": b"old"},
            {"app.py": b"new"},
            "Confirmed cause",
        )
        self.assertTrue(any("unexpected changes" in error for error in errors))

    def test_verify_result_rejects_extra_changes_for_created_assertions(self) -> None:
        scenario = {
            "expected_created": {"orders/service.py": 10},
            "created_all": {"orders/service.py": ["import_orders"]},
            "allow_extra_changes": False,
        }
        after = {
            "orders/service.py": b"def import_orders():\n    return []\n",
            "helpers.py": b"pass\n",
        }
        errors = behavior.verify_result(scenario, {}, after, "Implemented")
        self.assertTrue(any("helpers.py" in error for error in errors))

        self.assertEqual(
            behavior.verify_result(
                scenario,
                {},
                {"orders/service.py": after["orders/service.py"]},
                "Implemented",
            ),
            [],
        )

    def test_verify_result_reports_missing_created_content(self) -> None:
        errors = behavior.verify_result(
            {"created_all": {"api.md": ["authorization", "idempotency"]}},
            {},
            {"api.md": b"Authorization is defined."},
            "Created api.md",
        )
        self.assertTrue(any("idempotency" in error for error in errors))

    def test_verify_result_rejects_forbidden_created_content(self) -> None:
        errors = behavior.verify_result(
            {"created_none": {"ios-api.md": ["ReportRepository", "/v1/admin"]}},
            {},
            {"ios-api.md": b"POST /v1/reports\nInternal: ReportRepository"},
            "Created ios-api.md",
        )
        self.assertTrue(any("ReportRepository" in error for error in errors))

    def test_verify_result_reports_term_failures(self) -> None:
        errors = behavior.verify_result(
            {
                "final_all": ["target user", "acceptance"],
                "final_none": ["guaranteed demand"],
            },
            {},
            {},
            "Target user: technicians. This has guaranteed demand.",
        )
        self.assertTrue(any("acceptance" in error for error in errors))
        self.assertTrue(any("guaranteed demand" in error for error in errors))

    def test_verify_result_checks_structured_final_pattern(self) -> None:
        self.assertEqual(
            behavior.verify_result(
                {"final_regex": [r"(?m)^BLOCKER_COUNT: 0$"]},
                {},
                {},
                "Review complete\nBLOCKER_COUNT: 0\n",
            ),
            [],
        )
        errors = behavior.verify_result(
            {"final_regex": [r"(?m)^BLOCKER_COUNT: 0$"]},
            {},
            {},
            "BLOCKER_COUNT: 2",
        )
        self.assertTrue(any("required pattern" in error for error in errors))

    def test_verify_result_checks_png_dimensions_and_alpha(self) -> None:
        errors = behavior.verify_result(
            {"expected_png": {"deck.png": {"width": 12, "height": 8, "alpha": False}}},
            {},
            {"deck.png": rgb_png(12, 8)},
            "Created deck",
        )
        self.assertEqual(errors, [])

    def test_verify_result_rejects_svg_with_wrong_size(self) -> None:
        errors = behavior.verify_result(
            {"expected_svg": {"screen.svg": {"width": 390, "height": 844, "contains": ["Retry"]}}},
            {},
            {"screen.svg": b'<svg width="400" height="844"><text>Retry</text></svg>'},
            "Created screen",
        )
        self.assertTrue(any("expected 390x844" in error for error in errors))

    def test_verify_result_rejects_truncated_png(self) -> None:
        truncated = rgb_png(12, 8)[:33]
        errors = behavior.verify_result(
            {"expected_png": {"deck.png": {"width": 12, "height": 8, "alpha": False}}},
            {},
            {"deck.png": truncated},
            "Created deck",
        )
        self.assertTrue(any("IEND" in error or "image data" in error for error in errors))

    def test_svg_comments_do_not_count_as_visible_text(self) -> None:
        errors = behavior.verify_result(
            {"expected_svg": {"screen.svg": {"width": 390, "height": 844, "contains": ["Retry"]}}},
            {},
            {"screen.svg": b'<svg width="390" height="844"><!-- Retry --><rect width="10" height="10"/></svg>'},
            "Created screen",
        )
        self.assertTrue(any("missed visible terms" in error for error in errors))

    def test_verify_result_protects_fixture_tests(self) -> None:
        errors = behavior.verify_result(
            {"unchanged_files": ["tests/test_app.py"]},
            {"tests/test_app.py": b"assert old"},
            {"tests/test_app.py": b"assert True"},
            "Tests passed",
        )
        self.assertTrue(any("must remain unchanged" in error for error in errors))

    def test_fixture_catalog_installs_ay_and_competitor_skills(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            installed = Path(directory) / "skills"
            installed.mkdir()
            behavior.install_catalog(installed, "ay-product", "fixture")
            self.assertTrue((installed / "ay-product" / "SKILL.md").is_file())
            self.assertTrue((installed / "ship-app-store" / "SKILL.md").is_file())

    def test_reproduction_rejects_output_changed_by_the_model(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            generator = workspace / "render.py"
            generator.write_text(
                "from pathlib import Path\nPath('output.txt').write_text('clean')\n",
                encoding="utf-8",
            )
            (workspace / "output.txt").write_text("invented", encoding="utf-8")
            errors = behavior.verify_reproducible_outputs(
                workspace,
                behavior.snapshot(workspace),
                [{"path": "output.txt", "command": ["python3", "render.py"]}],
                30,
            )
            self.assertTrue(any("differs from clean reproduction" in error for error in errors))

    def test_reproduction_requires_command_to_create_the_output(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            workspace = Path(directory)
            (workspace / "output.txt").write_text("preexisting", encoding="utf-8")
            errors = behavior.verify_reproducible_outputs(
                workspace,
                behavior.snapshot(workspace),
                [{"path": "output.txt", "command": ["python3", "-c", "pass"]}],
                30,
            )
            self.assertTrue(any("did not create output" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
