importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");
let runtime;
self.onmessage = async ({data}) => {
  try {
    runtime ??= await loadPyodide({indexURL: "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/"});
    const response = await fetch("checker.py");
    if (!response.ok) throw new Error("无法加载关卡检查器");
    const checker = await response.text();
    self.postMessage({type:"ready"});
    runtime.globals.set("source_text", data.code);
    runtime.globals.set("lesson_id", data.id);
    runtime.globals.set("checker_text", checker);
    runtime.globals.set("answers_json", JSON.stringify(data.answers || []));
    const raw = await runtime.runPythonAsync(`
import io, json, traceback, sys
from contextlib import redirect_stdout, redirect_stderr
class LimitedOutput(io.StringIO):
    def write(self, value):
        if self.tell() + len(value) > 12000:
            raise RuntimeError("输出超过 12000 字符，请减少输出次数")
        return super().write(value)
buffer = LimitedOutput()
scope = {"__name__": "__main__"}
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
    passed = checks["check"](lesson_id, source_text, scope, buffer.getvalue(), answers)
except BaseException:
    error = traceback.format_exc(limit=3)
finally:
    sys.stdin = previous_stdin
json.dumps({"output": buffer.getvalue(), "error": error, "passed": passed,
            "name": checks["scene_state"](scope).get("name", ""),
            "pet": checks["scene_state"](scope) if not error else {}})
`);
    self.postMessage({type:"result", ...JSON.parse(raw)});
  } catch (error) { self.postMessage({type:"failure", error:String(error)}); }
};
