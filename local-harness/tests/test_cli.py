import io
import json
import shutil
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from local_harness.cli import main


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


def run_cli(*args, stdin=""):
    stdout, stderr = io.StringIO(), io.StringIO()
    with redirect_stdout(stdout), redirect_stderr(stderr), patch("sys.stdin", io.StringIO(stdin)):
        code = main(list(args))
    return code, stdout.getvalue(), stderr.getvalue()


class CliTests(unittest.TestCase):
    def setUp(self):
        self.factory = self.enterContext(patch("local_harness.cli.OpenAIProvider"))
        self.provider = self.factory.return_value
        self.provider.complete.return_value = {"role": "assistant", "content": "ok"}
        self.config = Path(self.enterContext(TemporaryDirectory())) / "harness.toml"

    def test_config_relative_skills_plugins_and_piped_input(self):
        skill = self.config.parent / "summary"
        skill.mkdir()
        (skill / "SKILL.md").write_text("Summarize the input.", encoding="utf-8")
        shutil.copyfile(EXAMPLES / "plugins" / "text_stats.py", self.config.parent / "text_stats.py")
        self.config.write_text(
            'model = "configured"\nskills = ["summary"]\nplugins = ["text_stats.py"]\n',
            encoding="utf-8",
        )
        self.provider.complete.side_effect = [
            {"role": "assistant", "content": None, "tool_calls": [{
                "id": "count", "type": "function",
                "function": {"name": "text_stats", "arguments": '{"text":"abc"}'},
            }]},
            {"role": "assistant", "content": "three"},
        ]
        code, output, errors = run_cli(
            "run", "--config", str(self.config), "--model", "override", "--show-tools", "-",
            stdin="first line\nsecond line",
        )
        self.assertEqual(code, 0, errors)
        self.assertEqual(output, "three\n")
        self.assertIn("[tool] text_stats", errors)
        self.assertEqual(self.factory.call_args.args[1], "override")
        self.provider.list_models.assert_not_called()
        messages, tools = self.provider.complete.call_args.args
        self.assertEqual(messages[0], {"role": "system", "content": "Summarize the input."})
        self.assertEqual(messages[1], {"role": "user", "content": "first line\nsecond line"})
        self.assertEqual([item["function"]["name"] for item in tools], ["text_stats"])
        tool_result = next(message for message in messages if message["role"] == "tool")
        self.assertEqual(json.loads(tool_result["content"]), {"characters": 3, "lines": 1})

    def test_models_command_ignores_configured_plugins(self):
        self.config.write_text('plugins = ["broken.py"]', encoding="utf-8")
        (self.config.parent / "broken.py").write_text('raise RuntimeError("imported")', encoding="utf-8")
        self.provider.list_models.return_value = ["one", "two"]
        code, output, errors = run_cli("models", "--config", str(self.config))
        self.assertEqual(code, 0, errors)
        self.assertEqual(output.splitlines(), ["one", "two"])
        self.provider.complete.assert_not_called()

    def test_auto_selects_only_single_model(self):
        for candidates in ([], ["one", "two"]):
            with self.subTest(candidates=candidates):
                self.provider.list_models.return_value = candidates
                code, output, errors = run_cli("run", "hello")
                self.assertEqual(code, 1)
                self.assertFalse(output)
                self.assertIn("--model", errors)
                self.provider.complete.assert_not_called()
        self.provider.list_models.return_value = ["one"]
        code, output, errors = run_cli("run", "hello")
        self.assertEqual(code, 0, errors)
        self.assertEqual(output, "ok\n")
        self.assertEqual(self.factory.call_args.args[1], "one")

    def test_chat_reset_starts_a_new_history(self):
        code, output, errors = run_cli(
            "chat", "--model", "local", stdin="one\ntwo\n/reset\nthree\n/exit\n",
        )
        self.assertEqual(code, 0, errors)
        self.assertEqual(output.splitlines(), ["ok", "ok", "ok"])
        prompts = [
            [message["content"] for message in call.args[0] if message["role"] == "user"]
            for call in self.provider.complete.call_args_list
        ]
        self.assertEqual(prompts, [["one"], ["one", "two"], ["three"]])
