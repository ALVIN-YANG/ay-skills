from __future__ import annotations

import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
SPEC = importlib.util.spec_from_file_location(
    "run_routing_evals", ROOT / "scripts" / "run_routing_evals.py"
)
assert SPEC and SPEC.loader
routing = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = routing
SPEC.loader.exec_module(routing)


class RoutingEvalTests(unittest.TestCase):
    def test_connection_failure_is_infrastructure_error(self) -> None:
        result = routing.Result(
            "case", False, "", "error", "", "API Error: Unable to connect to API (ConnectionRefused)"
        )
        self.assertTrue(routing.is_infrastructure_error(result))

    def test_dns_failure_is_infrastructure_error(self) -> None:
        result = routing.Result(
            "case",
            False,
            "",
            "error",
            "",
            "failed to lookup address information; stream disconnected before completion",
        )
        self.assertTrue(routing.is_infrastructure_error(result))

    def test_wrong_route_is_not_infrastructure_error(self) -> None:
        result = routing.Result("case", False, "ay-ui", "ay-product", "wrong boundary")
        self.assertFalse(routing.is_infrastructure_error(result))

    def test_rejected_account_model_is_infrastructure_error(self) -> None:
        result = routing.Result(
            "case", False, "ay-write", "error", "",
            "The 'gpt-5.5' model is not supported when using Codex with a ChatGPT account.",
        )
        self.assertTrue(routing.is_infrastructure_error(result))

    def test_fixture_catalog_includes_real_overlap_cases(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            installed = Path(directory) / "skills"
            installed.mkdir()
            routing.install_catalog(installed, "fixture")
            self.assertTrue((installed / "ay-store-screenshots" / "SKILL.md").is_file())
            self.assertTrue((installed / "ay-write" / "references" / "integration-docs.md").is_file())
            self.assertFalse((installed / "ay-integration-docs").exists())
            self.assertTrue((installed / "ship-app-store" / "SKILL.md").is_file())
            self.assertTrue((installed / "app-icon-studio" / "SKILL.md").is_file())

    def test_ay_only_catalog_has_no_competitor_stubs(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            installed = Path(directory) / "skills"
            installed.mkdir()
            routing.install_catalog(installed, "ay-only")
            self.assertTrue((installed / "ay-store-screenshots" / "SKILL.md").is_file())
            self.assertFalse((installed / "ship-app-store").exists())

    def test_fixture_preserves_explicit_only_alternative(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            installed = Path(directory) / "skills"
            installed.mkdir()
            routing.install_catalog(installed, "fixture")
            policy = (installed / "human-writing/agents/openai.yaml").read_text()
            self.assertIn("allow_implicit_invocation: false", policy)
            primary = (installed / "ay-write/agents/openai.yaml").read_text()
            self.assertNotIn("allow_implicit_invocation: false", primary)

    def test_catalog_contains_ordered_descriptions_and_invocation_policy_only(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            installed = Path(directory)
            routing.install_skill_stub(installed, {
                "name": "zz-last", "description": "Manual choice", "allow_implicit_invocation": False,
            })
            routing.install_skill_stub(installed, {"name": "aa-first", "description": "Auto choice"})
            with (installed / "aa-first/SKILL.md").open("a") as file:
                file.write("private-body-marker\n")
            catalog = routing.description_catalog(installed)
            first, last = catalog.splitlines()
            self.assertIn("aa-first", first)
            self.assertIn("Auto choice", first)
            self.assertNotIn("explicit-only", first)
            self.assertIn("zz-last", last)
            self.assertIn("Manual choice", last)
            self.assertIn("explicit-only", last)
            prompt = routing.make_prompt({"prompt": "Review this", "expected_skill": "hidden-answer"}, catalog)
            self.assertNotIn("private-body-marker", prompt)
            self.assertNotIn("hidden-answer", prompt)

    def test_gemini_home_reuses_only_the_selected_login(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "custom" / ".gemini"
            (source / "skills").mkdir(parents=True)
            settings = {
                "security": {"auth": {"selectedType": "oauth-personal"}},
                "mcpServers": {"personal": {}}, "hooks": {"SessionStart": ["personal"]},
            }
            (source / "settings.json").write_text(json.dumps(settings))
            (source / "oauth_creds.json").write_text("{}")
            (source / "GEMINI.md").write_text("personal instructions")
            with patch.dict(os.environ, {"GEMINI_CLI_HOME": str(source.parent)}, clear=True):
                env = routing.isolated_gemini_env(root / "run")
            target = Path(env["HOME"]) / ".gemini"
            self.assertNotIn("GEMINI_CLI_HOME", env)
            self.assertTrue(target.is_relative_to(root / "run"))
            isolated = json.loads((target / "settings.json").read_text())
            self.assertEqual(isolated["security"]["auth"]["selectedType"], "oauth-personal")
            self.assertNotIn("personal", isolated.get("mcpServers", {}))
            self.assertNotIn("SessionStart", isolated.get("hooks", {}))
            self.assertFalse((target / "skills").exists())
            self.assertFalse((target / "GEMINI.md").exists())
            credentials = target / "oauth_creds.json"
            self.assertFalse(credentials.samefile(source / "oauth_creds.json"))
            self.assertEqual(credentials.stat().st_mode & 0o077, 0)
            self.assertEqual(json.loads((source / "settings.json").read_text()), settings)

    def test_route_schema_rejects_unusable_or_extra_output(self) -> None:
        choice = {"skill": "none", "reason": "No match"}
        self.assertEqual(routing.parse_response({"result": json.dumps(choice)}, "claude"), choice)
        for invalid in (
            {"skill": "none"}, {**choice, "extra": True}, {**choice, "skill": "bad name"},
            {**choice, "reason": " "}, {**choice, "reason": "x" * 241}, {**choice, "skill": 42},
        ):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                routing.parse_response({"response": json.dumps(invalid)}, "gemini")

    def test_model_strings_outside_codex_header_are_not_observations(self) -> None:
        header = "OpenAI Codex v0.178.0\n--------\nworkdir: /tmp\nmodel: claimed\nprovider: openai\n"
        for stderr in ("model: claimed\n", "user\n" + header, "warning\nuser\n" + header):
            with self.subTest(stderr=stderr):
                self.assertFalse(routing.observed_models("codex", {}, stderr))

    def run_cli(self, host, discovery, fake_cli, count=1):
        """Exercise the real runner with a synthetic catalog, home and CLI."""
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            cases = root / "cases.json"
            cases.write_text(json.dumps([
                {"id": f"case-{i}", "prompt": "Fix the bug", "expected_skill": "ay-fix"}
                for i in range(count)
            ]))
            args = ["eval", "--host", host, "--discovery", discovery, "--model", "requested",
                    "--results-dir", str(root / "reports")]

            def install(installed, catalog):
                routing.install_skill_stub(installed, {"name": "ay-fix", "description": "Sample repair"})

            with (
                patch.object(sys, "argv", args),
                patch.object(sys, "stdout", new_callable=io.StringIO) as captured,
                patch.dict(os.environ, {"HOME": str(root)}, clear=True),
                patch.object(routing, "SCENARIOS", cases),
                patch.object(routing, "install_catalog", side_effect=install),
                patch.object(routing, "codex_skill_isolation_args", return_value=[]),
                patch.object(routing.subprocess, "run", side_effect=fake_cli) as run,
            ):
                status = routing.main()
            report, = (root / "reports").glob("*.json")
            return status, json.loads(report.read_text()), captured.getvalue(), run.call_count

    def test_native_and_catalog_selection_record_actual_cli_models(self) -> None:
        def reply(command, **kwargs):
            self.assertEqual(command[0], host)
            self.assertEqual(command[command.index("--model") + 1], "requested")
            self.assertEqual("Sample repair" in command[-1], discovery == "catalog")
            installed = kwargs["cwd"] / ".agents/skills/ay-fix/SKILL.md"
            self.assertEqual(installed.is_file(), discovery != "catalog")
            choice = {"skill": "ay-fix", "reason": "Bug repair"}
            stderr = ""
            if host == "codex":
                self.assertEqual(Path(command[command.index("--output-schema") + 1]), routing.SCHEMA)
                self.assertEqual("omit_skill_descriptions" in command, discovery == "codex-full")
                output = Path(command[command.index("--output-last-message") + 1])
                output.write_text(json.dumps(choice))
                stderr = ("OpenAI Codex v0.178.0\n--------\nworkdir: /tmp\nmodel: observed\n"
                          "provider: openai\nuser\nmodel: untrusted\n")
                envelope = {}
            elif host == "claude":
                schema = json.loads(command[command.index("--json-schema") + 1])
                self.assertEqual(schema, json.loads(routing.SCHEMA.read_text()))
                self.assertEqual("--plugin-dir" in command, discovery == "native")
                self.assertEqual("--disable-slash-commands" in command, discovery == "catalog")
                envelope = {"structured_output": choice, "modelUsage": {"observed": {}}}
            else:
                self.assertNotEqual(kwargs["env"]["HOME"], os.environ["HOME"])
                trusted = Path(kwargs["env"]["HOME"]) / ".gemini/trustedFolders.json"
                self.assertEqual(trusted.exists(), discovery == "native")
                if trusted.exists():
                    self.assertEqual(json.loads(trusted.read_text()), {str(kwargs["cwd"].resolve()): "TRUST_FOLDER"})
                envelope = {"response": "```json\n" + json.dumps(choice) + "\n```",
                            "stats": {"models": {"observed": {}}}}
            return subprocess.CompletedProcess(command, 0, json.dumps(envelope), stderr)

        for host in ("codex", "claude", "gemini"):
            for discovery in (("native", "catalog", "codex-full") if host == "codex" else ("native", "catalog")):
                with self.subTest(host=host, discovery=discovery):
                    status, summary, _, _ = self.run_cli(host, discovery, reply)
                    self.assertEqual(status, 0)
                    self.assertEqual(summary["discovery"], discovery)
                    self.assertEqual(summary["model"], "requested")
                    self.assertEqual(summary["results"][0]["observed_models"], ["observed"])

    def test_unavailable_preflight_stops_without_leaking_diagnostics_or_losing_planned(self) -> None:
        for failure in (
            subprocess.TimeoutExpired(["gemini"], 30, stderr=b"private-marker"),
            subprocess.CompletedProcess([], 1, "", "404 model_not_found private-marker"),
            subprocess.CompletedProcess([], 0, '{"error":{"message":"403 private-marker"}}', ""),
        ):
            with self.subTest(failure=failure):
                status, summary, stdout, calls = self.run_cli("gemini", "catalog", [failure], count=3)
                self.assertEqual((status, calls), (2, 1))
                self.assertEqual([summary[k] for k in ("planned", "attempted", "graded")], [3, 1, 0])
                self.assertEqual([summary[k] for k in ("failed", "infrastructure_errors")], [0, 1])
                self.assertNotIn("private-marker", stdout + json.dumps(summary))

    def test_wrong_choice_is_graded_and_remaining_cases_still_run(self) -> None:
        replies = [subprocess.CompletedProcess([], 0, json.dumps({
            "structured_output": {"skill": name, "reason": "Choose this one"}
        }), "") for name in ("timeout", "ay-fix")]
        status, summary, _, calls = self.run_cli("claude", "catalog", replies, count=2)
        self.assertEqual((status, calls), (1, 2))
        self.assertEqual([summary[k] for k in ("graded", "passed", "failed", "infrastructure_errors")],
                         [2, 1, 1, 0])

    def test_unreadable_gemini_config_is_reported_before_launch(self) -> None:
        with patch.object(routing, "isolated_gemini_env", side_effect=PermissionError("private-marker")):
            status, summary, stdout, calls = self.run_cli("gemini", "native", [], count=3)
        self.assertEqual((status, calls), (2, 0))
        self.assertEqual(summary["planned"], 3)
        self.assertEqual(summary["attempted"], 0)
        self.assertEqual(summary["infrastructure_errors"], 1)
        self.assertNotIn("private-marker", stdout + json.dumps(summary))


if __name__ == "__main__":
    unittest.main()
