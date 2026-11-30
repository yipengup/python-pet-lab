"""Pedagogical checks shared by browser and tests; not an anti-cheat boundary."""
import ast


def check(lesson, source, state, output):
    tree = ast.parse(source)
    calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
             and isinstance(n.func, ast.Name) and n.func.id == "print"]
    printed = {a.id for call in calls for a in call.args if isinstance(a, ast.Name)}

    def text(key):
        return isinstance(state.get(key), str) and bool(state[key].strip())

    if lesson == "hello":
        ok = bool(calls and output.strip())
    elif lesson == "name":
        ok = text("name") and "name" in printed and state["name"] in output
    elif lesson == "food":
        addition = any(isinstance(n, ast.Assign)
                       and any(isinstance(t, ast.Name) and t.id == "berries" for t in n.targets)
                       and isinstance(n.value, ast.BinOp) and isinstance(n.value.op, ast.Add)
                       for n in ast.walk(tree))
        ok = addition and state.get("berries") == 5 and "berries" in printed and "5" in output
    elif lesson == "mood":
        ok = text("mood") and "mood" in printed and state["mood"] in output
    elif lesson == "graduate":
        ok = (text("name") and text("mood") and type(state.get("berries")) is int
              and state["berries"] > 0 and {"name", "mood", "berries"} <= printed
              and all(str(state[k]) in output for k in ("name", "mood", "berries")))
    else:
        raise ValueError("Unknown lesson")
    return bool(ok)


def scene_state(state):
    """Extract bounded plain data for the scene; never stringify arbitrary objects."""
    result = {}
    for key, limit in (("name", 40), ("mood", 60)):
        if type(state.get(key)) is str and state[key].strip():
            result[key] = state[key][:limit]
    berries = state.get("berries")
    if type(berries) is int and 0 <= berries <= 999999:
        result["berries"] = berries
    return result
