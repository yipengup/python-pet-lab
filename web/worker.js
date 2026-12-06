importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");
let runtime;
self.onmessage = async ({data}) => {
  try {
    runtime ??= await loadPyodide({indexURL: "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"});
    const response = await fetch("checker.py");
    if (!response.ok) throw new Error("无法加载关卡检查器");
    const checker = await response.text();
    const assessmentResponse = await fetch("assessment.py");
    if(!assessmentResponse.ok) throw new Error("无法加载课程验收器");
    runtime.FS.writeFile("assessment.py", await assessmentResponse.text());
    // Load supported stdlib extensions (not arbitrary PyPI packages) before the execution timer starts.
    try { await runtime.loadPackagesFromImports(data.code); }
    catch(error) { if(!String(error).includes("SyntaxError") && !String(error).includes("IndentationError")) throw error; }
    self.postMessage({type:"ready"});
    runtime.globals.set("source_text", data.code);
    runtime.globals.set("lesson_id", data.id);
    runtime.globals.set("checker_text", checker);
    runtime.globals.set("answers_json", JSON.stringify(data.answers || []));
    runtime.globals.set("fixtures_json", JSON.stringify(data.files || {}));
    runtime.globals.set("assessment_json", JSON.stringify(data.assessment || null));
    const raw = await runtime.runPythonAsync(`
import io, json, traceback, sys, os, tempfile
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
class LimitedOutput(io.StringIO):
    def write(self, value):
        if self.tell() + len(value) > 12000:
            raise RuntimeError("输出超过 12000 字符，请减少输出次数")
        return super().write(value)
buffer = LimitedOutput()
scope = {"__name__": "__main__"}
fixtures = json.loads(fixtures_json)
assessment_spec = json.loads(assessment_json)
work = tempfile.TemporaryDirectory(prefix="pet-work-")
original_cwd = os.getcwd()
os.chdir(work.name)
for filename, content in fixtures.items():
    Path(filename).parent.mkdir(parents=True, exist_ok=True)
    Path(filename).write_text(content, encoding="utf-8")
sys.path.insert(0, work.name)
sys.path.insert(1, original_cwd)
error = ""
passed = False
checks = {}
exec(checker_text, checks)
answers = json.loads(answers_json)
previous_stdin = sys.stdin
sys.stdin = io.StringIO("\\n".join(answers) + ("\\n" if answers else ""))
try:
    with redirect_stdout(buffer), redirect_stderr(buffer):
        exec(compile(source_text, "adventure.py", "exec"), scope)
    passed = checks["check"](lesson_id, source_text, scope, buffer.getvalue(), answers, assessment_spec)
except BaseException:
    error = traceback.format_exc(limit=3)
finally:
    sys.stdin = previous_stdin
    os.chdir(original_cwd)
json.dumps({"output": buffer.getvalue(), "error": error, "passed": passed,
            "name": checks["scene_state"](scope, lesson_id).get("name", ""),
            "pet": checks["scene_state"](scope, lesson_id) if not error else {}})
`);
    self.postMessage({type:"result", ...JSON.parse(raw)});
  } catch (error) { self.postMessage({type:"failure", error:String(error)}); }
};
