"""Behavior-based lesson checks, executed inside the learner's disposable worker."""
import ast
import copy
import io
import os
import sys
import tempfile
import types
from contextlib import redirect_stdout, redirect_stderr
from itertools import islice
from pathlib import Path


def plain(value):
    if type(value) in (str, int, float, bool, type(None)):
        return (type(value).__name__, value)
    if type(value) in (list, tuple):
        return [plain(item) for item in value]
    if type(value) is dict:
        return {key: plain(item) for key, item in value.items()}
    if isinstance(value, types.GeneratorType):
        items = list(islice(value, 1001))
        if len(items) > 1000:
            raise ValueError("Generator produced too many values")
        return [plain(item) for item in items]
    raise ValueError("Expected a plain result")


def call_result(function, args):
    try:
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            return ("value", plain(function(*copy.deepcopy(args))))
    except (ValueError, TypeError, KeyError, IndexError) as error:
        return ("error", type(error).__name__)


def check_advanced(source, state, output, answers, spec):
    if not spec or not output.strip():
        return False
    tree = ast.parse(source)
    node_names = {type(node).__name__ for node in ast.walk(tree)}
    calls = {node.func.id if isinstance(node.func, ast.Name) else node.func.attr
             for node in ast.walk(tree) if isinstance(node, ast.Call)
             and isinstance(node.func, (ast.Name, ast.Attribute))}
    if not set(spec.get("nodes", [])) <= node_names or not set(spec.get("calls", [])) <= calls:
        return False
    previous_cwd, previous_stdin = os.getcwd(), sys.stdin
    reference = {"__name__": "lesson_reference"}
    workspace = tempfile.TemporaryDirectory(prefix="pet-reference-")
    try:
        # The reference starts with the same fixtures, never the learner's modified files.
        directory = workspace.name
        os.chdir(directory)
        for name, content in spec.get("files", {}).items():
            Path(name).parent.mkdir(parents=True, exist_ok=True)
            Path(name).write_text(content, encoding="utf-8")
        sys.stdin = io.StringIO("\n".join(answers) + ("\n" if answers else ""))
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            exec(compile(spec["solution"], "reference.py", "exec"), reference)
        for key in spec.get("variables", []):
            if key not in state or plain(state[key]) != plain(reference[key]):
                return False
        for name, cases in spec.get("functions", {}).items():
            if not callable(state.get(name)):
                return False
            for args in cases:
                if call_result(state[name], args) != call_result(reference[name], args):
                    return False
        for scenario in spec.get("objects", []):
            name, args = scenario["class_name"], scenario["args"]
            if not isinstance(state.get(name), type):
                return False
            actual = state[name](*copy.deepcopy(args))
            expected = reference[name](*copy.deepcopy(args))
            untouched = state[name](*copy.deepcopy(args))
            # Check that mutating one instance does not mutate another.
            baseline = {key: plain(getattr(untouched, key)) for key in scenario["attributes"]}
            for method, parameters in scenario["methods"]:
                if call_result(getattr(actual, method), parameters) != call_result(getattr(expected, method), parameters):
                    return False
            for key in scenario["attributes"]:
                if plain(getattr(actual, key)) != plain(getattr(expected, key)):
                    return False
                if plain(getattr(untouched, key)) != baseline[key]:
                    return False
        return True
    except (Exception, SystemExit):
        return False
    finally:
        os.chdir(previous_cwd)
        sys.stdin = previous_stdin
        workspace.cleanup()
