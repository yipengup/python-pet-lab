"""Pedagogical checks shared by browser and tests; not an anti-cheat boundary."""
import ast


def check(lesson, source, state, output, inputs=None, assessment=None):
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
    elif lesson in ("owner", "greeting", "count", "juice", "picnic"):
        inputs = inputs or []
        input_calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call)
                       and isinstance(n.func, ast.Name) and n.func.id == "input"]
        def assigned_from_input(key):
            return any(isinstance(node, ast.Assign)
                       and any(isinstance(t, ast.Name) and t.id == key for t in node.targets)
                       and any(isinstance(child, ast.Call) and isinstance(child.func, ast.Name)
                               and child.func.id == "input" for child in ast.walk(node.value))
                       for node in ast.walk(tree))
        ok = False
        if lesson in ("owner", "greeting") and len(inputs) == 1:
            ok = bool(inputs[0].strip() and state.get("owner") == inputs[0]
                      and assigned_from_input("owner"))
            if lesson == "owner":
                ok = ok and "owner" in printed and inputs[0] in output
            else:
                ok = (ok and text("greeting") and inputs[0] in state["greeting"]
                      and "你好" in state["greeting"] and "greeting" in printed
                      and state["greeting"] in output)
        elif lesson in ("count", "picnic") and len(inputs) == (3 if lesson == "picnic" else 2):
            try:
                left, right = int(inputs[-2]), int(inputs[-1])
                ok = (left >= 0 and right >= 0 and type(state.get("left")) is int
                      and type(state.get("right")) is int and type(state.get("berries")) is int
                      and state["left"] == left and state["right"] == right
                      and state["berries"] == left + right and "berries" in printed
                      and str(left + right) in output and len(input_calls) >= len(inputs)
                      and assigned_from_input("left") and assigned_from_input("right"))
                if lesson == "picnic":
                    ok = (ok and inputs[0].strip() and state.get("owner") == inputs[0]
                          and assigned_from_input("owner") and text("invitation")
                          and inputs[0] in state["invitation"] and "野餐" in state["invitation"]
                          and "invitation" in printed and state["invitation"] in output)
            except ValueError:
                ok = False
        elif lesson == "juice" and len(inputs) == 1:
            import math
            try:
                amount = float(inputs[0])
                ok = (math.isfinite(amount) and amount >= 0 and type(state.get("juice")) is float
                      and type(state.get("total")) is float and state["juice"] == amount
                      and math.isclose(state["total"], amount + 0.5)
                      and "total" in printed and str(state["total"]) in output
                      and assigned_from_input("juice"))
            except ValueError:
                ok = False
    else:
        from assessment import check_advanced
        return check_advanced(source, state, output, inputs or [], assessment)
    return bool(ok)


def scene_state(state, lesson=None):
    """Extract bounded plain data for the scene; never stringify arbitrary objects."""
    result = {}
    for key, limit in (("name", 40), ("mood", 60)):
        if type(state.get(key)) is str and state[key].strip():
            result[key] = state[key][:limit]
    berries = state.get("berries")
    if type(berries) is int and 0 <= berries <= 999999:
        result["berries"] = berries
    for key in ("energy", "hunger"):
        if type(state.get(key)) is int and 0 <= state[key] <= 100:
            result[key] = state[key]
    total = state.get("total")
    if lesson == "juice" and type(total) in (int, float) and 0 <= total <= 1000:
        result["juice"] = total
    return result
