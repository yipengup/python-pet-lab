import importlib.util
import io
import json
from contextlib import redirect_stdout
from functools import partial
from http.server import ThreadingHTTPServer
from pathlib import Path
from threading import Thread
import unittest
import os
import sys
import tempfile
import subprocess
import zipfile
from html.parser import HTMLParser
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "web"))


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


checker = load("checker", ROOT / "web/checker.py")
app = load("app", ROOT / "app.py")
lessons = json.loads((ROOT / "web/lessons.json").read_text(encoding="utf-8"))


class CurriculumTests(unittest.TestCase):
    def test_reference_solutions(self):
        for lesson in lessons:
            with self.subTest(lesson=lesson["id"]):
                state, output = {"__name__":"lesson_test"}, io.StringIO()
                answers = [item["value"] for item in lesson.get("inputs", [])]
                spec = {**lesson.get("assessment", {}), "solution": lesson["solution"], "files": lesson.get("files", {})} if "assessment" in lesson else None
                previous = os.getcwd()
                try:
                    with tempfile.TemporaryDirectory() as directory:
                        os.chdir(directory)
                        for name, content in lesson.get("files", {}).items():
                            Path(name).write_text(content, encoding="utf-8")
                        sys.path.insert(0,directory)
                        try:
                            with redirect_stdout(output), patch("sys.stdin", io.StringIO("\n".join(answers) + "\n")):
                                exec(lesson["solution"], state)
                            self.assertTrue(checker.check(lesson["id"], lesson["solution"], state, output.getvalue(), answers, spec))
                        finally:
                            sys.path.remove(directory)
                            sys.modules.pop("pet_tools", None)
                            os.chdir(previous)
                finally:
                    os.chdir(previous)

    def test_empty_and_incomplete_work_rejected(self):
        for lesson in lessons:
            self.assertFalse(checker.check(lesson["id"], "", {}, ""))
        self.assertFalse(checker.check("name", 'print("name")', {"name": "布丁"}, "name"))
        self.assertFalse(checker.check("food", 'berries = 5; print(berries)', {"berries": 5}, "5"))

    def test_alternative_solution(self):
        self.assertTrue(checker.check("name", "name='小龙'; print(name)", {"name": "小龙"}, "小龙"))

    def test_scene_state_accepts_only_bounded_plain_data(self):
        self.assertEqual(checker.scene_state({"name": "团子", "mood": "开心", "berries": 7}),
                         {"name": "团子", "mood": "开心", "berries": 7})
        for invalid in (True, -1, 1.5, "5", 10**30):
            self.assertNotIn("berries", checker.scene_state({"berries": invalid}))
        self.assertEqual(checker.scene_state({"berries": 0}), {"berries": 0})
        class Untrusted:
            def __str__(self):
                raise AssertionError("Must not stringify learner objects")
        self.assertEqual(checker.scene_state({"name": Untrusted()}), {})
        self.assertEqual(len(checker.scene_state({"mood": "好" * 100})["mood"]), 60)

    def test_chapter_two_handles_changed_answers(self):
        cases = {"owner": ["阿明"], "greeting": ["另一个人"], "count": ["4", "7"],
                 "juice": ["2.5"], "picnic": ["小叶", "2", "9"]}
        for lesson in lessons:
            if lesson["id"] not in cases:
                continue
            answers = cases[lesson["id"]]
            state, output = {}, io.StringIO()
            with redirect_stdout(output), patch("sys.stdin", io.StringIO("\n".join(answers) + "\n")):
                exec(lesson["solution"], state)
            self.assertTrue(checker.check(lesson["id"], lesson["solution"], state, output.getvalue(), answers))

    def test_chapter_two_rejects_hardcoded_and_string_counts(self):
        self.assertFalse(checker.check("owner", 'owner="旅行者"; print(owner)',
                                       {"owner": "旅行者"}, "旅行者", ["旅行者"]))
        source = 'left=input(); right=input(); berries=left+right; print(berries)'
        self.assertFalse(checker.check("count", source,
                         {"left":"3", "right":"2", "berries":"32"}, "32", ["3","2"]))

    def test_all_advanced_input_variants(self):
        for lesson in lessons:
            for answers in lesson.get("variants", []):
                with self.subTest(lesson=lesson["id"], answers=answers):
                    state, output = {"__name__":"lesson_test"}, io.StringIO()
                    with redirect_stdout(output), patch("sys.stdin", io.StringIO("\n".join(answers)+"\n")):
                        exec(lesson["solution"],state)
                    spec = {**lesson["assessment"], "solution":lesson["solution"], "files":lesson.get("files",{})}
                    self.assertTrue(checker.check(lesson["id"],lesson["solution"],state,output.getvalue(),answers,spec))

    def test_function_checks_reject_constant_return(self):
        lesson = next(item for item in lessons if item["id"] == "feed_skill")
        source = "def feed(hunger): return 45\nremaining=45\nprint(remaining)"
        state = {}
        with redirect_stdout(io.StringIO()):
            exec(source,state)
        spec = {**lesson["assessment"], "solution":lesson["solution"]}
        self.assertFalse(checker.check(lesson["id"],source,state,"45",[],spec))

    def test_scene_does_not_confuse_totals_with_juice(self):
        self.assertEqual(checker.scene_state({"total":6},"inventory_total"), {})
        self.assertEqual(checker.scene_state({"total":2.5},"juice"), {"juice":2.5})
        self.assertEqual(checker.scene_state({"energy":90,"hunger":0}), {"energy":90,"hunger":0})

    def test_unique_ids_and_required_fields(self):
        self.assertEqual(len(lessons), len({x["id"] for x in lessons}))
        for lesson in lessons:
            for field in ("story", "goal", "knowledge", "starter", "hints", "solution", "challenge"):
                self.assertTrue(lesson[field])


class ServerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), partial(app.Handler, directory=str(app.WEB_ROOT)))
        cls.thread = Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
        cls.base = f"http://127.0.0.1:{cls.server.server_port}"

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join()

    def test_assets(self):
        for path in ("/", "/lessons.json", "/app.js", "/worker.js", "/checker.py", "/style.css", "/stage.mjs", "/world.svg", "/world-wide.svg", "/course.mjs", "/assessment.py", "/practice-guide.html"):
            with urlopen(self.base + path) as response:
                self.assertEqual(response.status, 200)
                self.assertTrue(response.read())

    def test_practice_download_is_standalone_and_excludes_data(self):
        with urlopen(self.base + "/downloads/practice.zip") as response:
            archive = zipfile.ZipFile(io.BytesIO(response.read()))
        names = archive.namelist()
        self.assertIn("practice/petworld/__main__.py", names)
        self.assertIn("environment.yml", names)
        self.assertIn("README.md", names)
        self.assertIn("practice/START_HERE.html", names)
        self.assertIn("practice/ADVANCED.html", names)
        self.assertIn("practice/advanced/__main__.py", names)
        self.assertIn("practice/advanced/test_time.py", names)
        self.assertIn("practice/examples/save_demo.py", names)
        self.assertFalse(any("/data/" in name or "__pycache__" in name or name.endswith(".sqlite3") for name in names))
        with tempfile.TemporaryDirectory() as directory:
            archive.extractall(directory)
            result = subprocess.run([sys.executable,"-B","-m","unittest","discover","-s","practice/tests"],cwd=directory,capture_output=True,text=True,timeout=30)
            self.assertEqual(result.returncode,0,result.stderr)
            advanced = subprocess.run([sys.executable,"-B","-m","unittest","discover","-s","practice/advanced","-t","."],cwd=directory,capture_output=True,timeout=30)
            self.assertEqual(advanced.returncode,0,advanced.stderr)
            generated = subprocess.run([sys.executable,"-B","-m","practice.advanced","workshop","--stage","time"],cwd=directory,capture_output=True,timeout=10)
            self.assertEqual(generated.returncode,0,generated.stderr)
            pending = subprocess.run([sys.executable,"-B","-m","unittest","exercises.advanced_time.test_time"],cwd=directory,capture_output=True,timeout=10)
            self.assertNotEqual(pending.returncode,0)
            self.assertIn(b"NotImplementedError",pending.stderr)
            offline = (Path(directory)/"practice/START_HERE.html").read_text(encoding="utf-8")
            class GuideParser(HTMLParser):
                def __init__(self):
                    super().__init__()
                    self.ids, self.links, self.blocks, self.buffer = set(), [], [], None
                def handle_starttag(self, tag, attrs):
                    attrs = dict(attrs)
                    if "id" in attrs: self.ids.add(attrs["id"])
                    if tag == "a": self.links.append(attrs.get("href", ""))
                    if tag == "pre": self.buffer = []
                def handle_data(self, data):
                    if self.buffer is not None: self.buffer.append(data)
                def handle_endtag(self, tag):
                    if tag == "pre" and self.buffer is not None:
                        self.blocks.append("".join(self.buffer)); self.buffer = None
            guide = GuideParser()
            guide.feed(offline)
            for href in guide.links:
                if href.startswith("#"): self.assertIn(href[1:], guide.ids)
            self.assertTrue({"start","files","first-change","database"} <= guide.ids)
            exercises = Path(directory)/"exercises"
            exercises.mkdir(exist_ok=True)
            example = Path(directory)/"practice/examples/save_demo.py"
            source = example.read_text(encoding="utf-8")
            self.assertIn(source.rstrip(), guide.blocks)
            script = exercises/"save_demo.py"
            script.write_text(source,encoding="utf-8")
            for expected in (60,70):
                completed = subprocess.run([sys.executable,"-B",str(script)],cwd=exercises,capture_output=True,timeout=10)
                self.assertEqual(completed.returncode,0,completed.stderr)
                self.assertEqual(json.loads((exercises/"my_pet.json").read_text(encoding="utf-8"))["energy"],expected)
            (exercises/"my_pet.json").write_text("损坏的 JSON",encoding="utf-8")
            subprocess.run([sys.executable,"-B",str(script)],cwd=exercises,capture_output=True,timeout=10,check=True)
            self.assertEqual(json.loads((exercises/"my_pet.json").read_text(encoding="utf-8"))["energy"],60)
            (exercises/"my_pet.json").unlink()
            subprocess.run([sys.executable,"-B",str(script)],cwd=exercises,capture_output=True,timeout=10,check=True)
            self.assertEqual(json.loads((exercises/"my_pet.json").read_text(encoding="utf-8"))["energy"],60)
            # Execute exactly the test method shown in the handbook, in the extracted project.
            method = next(block for block in guide.blocks if "def test_feed_reduces_hunger_by_ten" in block)
            self.assertTrue(method.startswith("    def "))
            test_file = Path(directory)/"practice/tests/test_petworld.py"
            text = test_file.read_text(encoding="utf-8")
            test_file.write_text(text.replace("class RuleTests(unittest.TestCase):", "class RuleTests(unittest.TestCase):\n"+method+"\n"),encoding="utf-8")
            command = [sys.executable,"-B","-m","unittest","discover","-s","practice/tests"]
            failed = subprocess.run(command,cwd=directory,capture_output=True,timeout=30)
            self.assertNotEqual(failed.returncode,0)
            self.assertIn(b"40 != 50",failed.stderr)
            rules = Path(directory)/"practice/petworld/rules.py"
            rules.write_text(rules.read_text(encoding="utf-8").replace('result["hunger"] - 20','result["hunger"] - 10'),encoding="utf-8")
            passed = subprocess.run(command,cwd=directory,capture_output=True,timeout=30)
            self.assertEqual(passed.returncode,0,passed.stderr)

    def test_project_files_not_served(self):
        for path in ("/environment.yml", "/README.md", "/../environment.yml"):
            with self.assertRaises(HTTPError) as error:
                urlopen(self.base + path)
            self.assertEqual(error.exception.code, 404)


if __name__ == "__main__":
    unittest.main()
