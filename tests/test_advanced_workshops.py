import io
import json
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from html.parser import HTMLParser
from pathlib import Path
from unittest.mock import patch

from practice.advanced.__main__ import make_workshop

ROOT = Path(__file__).resolve().parents[1]
STAGES = ("time", "shop", "explore", "personality", "api", "release")


class AdvancedWorkshopTests(unittest.TestCase):
    def test_each_generated_workshop_is_independent_and_solvable(self):
        # Work in a throwaway project directory, never in the learner's exercises.
        for stage in STAGES:
            with self.subTest(stage=stage), tempfile.TemporaryDirectory() as directory:
                cwd = Path(directory)
                with patch("pathlib.Path.cwd", return_value=cwd), redirect_stdout(io.StringIO()):
                    make_workshop(stage)
                    with self.assertRaises(ValueError):
                        make_workshop(stage)
                package = cwd / "exercises" / ("advanced_" + stage)
                command = [sys.executable, "-B", "-m", "unittest", f"exercises.advanced_{stage}.test_{stage}", "-v"]
                first = subprocess.run(command, cwd=cwd, capture_output=True, timeout=30)
                if stage != "release":
                    self.assertNotEqual(first.returncode, 0)
                    self.assertIn(b"NotImplementedError", first.stderr)
                else:
                    self.assertEqual(first.returncode, 0, first.stderr)
                # Apply the matching complete reference, then validate the entire copied app.
                filename = "server.py" if stage == "api" else "rules.py"
                (package / filename).write_text((ROOT / "practice/advanced" / filename).read_text(encoding="utf-8"), encoding="utf-8")
                command = [sys.executable, "-B", "-m", "unittest", "discover", "-s", f"exercises/advanced_{stage}", "-t", "."]
                passed = subprocess.run(command, cwd=cwd, capture_output=True, timeout=30)
                self.assertEqual(passed.returncode, 0, passed.stderr)
                help_result = subprocess.run([sys.executable, "-B", "-m", f"exercises.advanced_{stage}", "--help"], cwd=cwd, capture_output=True, timeout=10)
                self.assertEqual(help_result.returncode, 0, help_result.stderr)

    def test_online_and_offline_guides_have_targets_commands_and_answers(self):
        class Guide(HTMLParser):
            def __init__(self):
                super().__init__()
                self.ids, self.anchors, self.icons = set(), [], []
            def handle_starttag(self, tag, attrs):
                values = dict(attrs)
                if "id" in values:
                    self.ids.add(values["id"])
                if tag == "a":
                    self.anchors.append(values.get("href", ""))
                if tag == "link" and values.get("rel") == "icon":
                    self.icons.append(values["href"])
        for filename in ("web/advanced.html", "practice/ADVANCED.html"):
            text = (ROOT / filename).read_text(encoding="utf-8")
            guide = Guide()
            guide.feed(text)
            self.assertTrue(set(STAGES) <= guide.ids)
            self.assertEqual(len(guide.icons), 1)
            for href in guide.anchors:
                if href.startswith("#"):
                    self.assertIn(href[1:], guide.ids)
            for stage in STAGES:
                self.assertIn(f"workshop --stage {stage}", text)
                self.assertIn(f"exercises.advanced_{stage}.test_{stage}", text)
            self.assertIn("python-pet-lab.advanced.v1", text)
            self.assertNotIn('href="DOWNLOAD"', text)
            self.assertNotIn("python-pet-lab.save.v1", text)


if __name__ == "__main__":
    unittest.main()
