"""Pure game rules: no files, HTTP or database access."""


def apply_action(pet, action):
    result = dict(pet)
    if action == "feed":
        if result["berries"] < 1:
            raise ValueError("莓果不足，先休息获得一颗莓果")
        result["berries"] -= 1
        result["hunger"] = max(0, result["hunger"] - 20)
        result["mood"] = "吃饱很开心"
    elif action == "play":
        if result["energy"] < 10:
            raise ValueError("体力不足，先休息")
        result["energy"] -= 10
        result["hunger"] = min(100, result["hunger"] + 5)
        result["mood"] = "和你玩真开心"
    elif action == "rest":
        result["energy"] = min(100, result["energy"] + 20)
        result["berries"] = min(999, result["berries"] + 1)
        result["mood"] = "精神饱满"
    else:
        raise ValueError("未知行动")
    return result
