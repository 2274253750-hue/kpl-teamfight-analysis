import json
import tempfile
import unittest
from pathlib import Path

from local_harness.extensions import Registry, load_plugin, load_skill


EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class ExtensionTests(unittest.TestCase):
    def test_tools_are_opt_in(self):
        registry = Registry()
        self.assertEqual(registry.schemas(), [])
        load_plugin(EXAMPLES / "plugins" / "text_stats.py", registry)
        self.assertEqual(registry.schemas()[0]["function"]["name"], "text_stats")
        self.assertEqual(
            json.loads(registry.invoke("text_stats", {"text": "甲\n🙂"})),
            {"characters": 3, "lines": 2},
        )
        with self.assertRaisesRegex(ValueError, "text must be a string"):
            registry.invoke("text_stats", {"text": 123})

    def test_failed_load_restores_registry(self):
        registry = Registry()
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "broken.py"
            path.write_text(
                'def register(r):\n'
                '    r.add_tool("temp", "temporary", {"type": "object"}, str)\n'
                '    raise ValueError("bad manifest")\n',
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "bad manifest"):
                load_plugin(path, registry)
        self.assertEqual(registry.schemas(), [])

    def test_skill_directory_file_and_plain_markdown(self):
        directory = EXAMPLES / "skills" / "summary"
        instructions = load_skill(directory)
        self.assertEqual(instructions, load_skill(directory / "SKILL.md"))
        self.assertTrue(instructions.startswith("当用户要求总结"))
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "plain.md"
            path.write_text("# Guidance\n\nUse bullets.", encoding="utf-8-sig")
            self.assertEqual(load_skill(path), "# Guidance\n\nUse bullets.")
