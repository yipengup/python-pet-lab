"""Pure rules. Time and randomness are inputs so tests never need to wait."""
from copy import deepcopy
from dataclasses import dataclass

TICK_SECONDS = 1800
MAX_OFFLINE_TICKS = 48
ITEMS = {
    "berry": {"label": "莓果", "price": 2},
    "mushroom": {"label": "月光菇", "price": 4},
}


class RuleError(ValueError):
    """An expected, user-facing game rule failure."""


@dataclass(frozen=True)
class Personality:
    key: str
    label: str
    hunger_per_tick: int
    explore_energy: int


PERSONALITIES = {
    "gentle": Personality("gentle", "温柔", 5, 10),
    "curious": Personality("curious", "好奇", 5, 8),
    "sleepy": Personality("sleepy", "悠闲", 3, 12),
}


def exploration_cost(personality: str) -> int:
    # workshop:personality:start
    if personality not in PERSONALITIES:
        raise RuleError("未知性格")
    return PERSONALITIES[personality].explore_energy
    # workshop:personality:end


def new_pet(name: str, now: int, personality: str = "gentle") -> dict:
    if not isinstance(name, str) or not name.strip() or len(name) > 40:
        raise RuleError("名字需要 1～40 个字符")
    if personality not in PERSONALITIES:
        raise RuleError("未知性格")
    if type(now) is not int or now < 0:
        raise RuleError("时间必须是非负整数秒")
    return dict(name=name.strip(), energy=50, hunger=60, coins=10,
                mood="期待下一次冒险", personality=personality,
                inventory={"berry": 2, "mushroom": 0}, last_tick=now)


def advance_time(pet: dict, now: int) -> dict:
    # workshop:time:start
    if type(now) is not int or now < 0:
        raise RuleError("时间必须是非负整数秒")
    result = deepcopy(pet)
    elapsed = max(0, now - result["last_tick"])
    full_ticks = elapsed // TICK_SECONDS
    if full_ticks == 0:
        return result
    ticks = min(full_ticks, MAX_OFFLINE_TICKS)
    hunger_step = PERSONALITIES[result["personality"]].hunger_per_tick
    result["hunger"] = min(100, result["hunger"] + ticks * hunger_step)
    result["energy"] = max(0, result["energy"] - ticks * 2)
    # Consume ALL elapsed whole intervals, including those beyond the cap.
    # Keep the remainder: refreshing every few minutes must not reset the clock.
    result["last_tick"] += full_ticks * TICK_SECONDS
    return result
    # workshop:time:end


def buy_item(pet: dict, item: str) -> dict:
    # workshop:shop:start
    if item not in ITEMS:
        raise RuleError("未知商品")
    result = deepcopy(pet)
    price = ITEMS[item]["price"]
    if result["coins"] < price:
        raise RuleError("金币不足，去玩耍或探索吧")
    if result["inventory"][item] >= 20:
        raise RuleError("该道具已达到背包上限 20")
    result["coins"] -= price
    result["inventory"][item] += 1
    result["mood"] = "买到了" + ITEMS[item]["label"]
    return result
    # workshop:shop:end


def use_item(pet: dict, item: str) -> dict:
    # workshop:shop:start
    if item not in ITEMS:
        raise RuleError("未知道具")
    result = deepcopy(pet)
    if result["inventory"][item] < 1:
        raise RuleError("背包里没有这件道具")
    result["inventory"][item] -= 1
    if item == "berry":
        result["hunger"] = max(0, result["hunger"] - 20)
    else:
        result["energy"] = min(100, result["energy"] + 15)
    result["mood"] = "享用了" + ITEMS[item]["label"]
    return result
    # workshop:shop:end


def explore(pet: dict, roll: float) -> dict:
    # workshop:explore:start
    if type(roll) not in (float, int) or not 0 <= roll < 1:
        raise RuleError("随机值必须在 [0, 1) 之间")
    result = deepcopy(pet)
    cost = exploration_cost(result["personality"])
    if result["energy"] < cost:
        raise RuleError("探索体力不足，先休息")
    result["energy"] -= cost
    result["hunger"] = min(100, result["hunger"] + 5)
    if roll < 0.5:
        result["coins"] = min(999, result["coins"] + 3)
        result["mood"] = "在溪边找到了 3 枚金币"
    elif roll < 0.8:
        result["inventory"]["mushroom"] = min(20, result["inventory"]["mushroom"] + 1)
        result["mood"] = "发现了一朵月光菇"
    else:
        result["mood"] = "听了一会儿风声，今天也很美好"
    return result
    # workshop:explore:end


def apply_action(pet: dict, action: str, item=None, roll=0.0) -> dict:
    if action == "buy":
        return buy_item(pet, item)
    if action == "use":
        return use_item(pet, item)
    if action == "explore":
        return explore(pet, roll)
    result = deepcopy(pet)
    if action == "rest":
        result["energy"] = min(100, result["energy"] + 20)
        result["mood"] = "在树荫下睡了一个好觉"
    elif action == "play":
        if result["energy"] < 10:
            raise RuleError("体力不足，先休息")
        result["energy"] -= 10
        result["hunger"] = min(100, result["hunger"] + 5)
        result["coins"] = min(999, result["coins"] + 1)
        result["mood"] = "完成了小游戏，获得 1 枚金币"
    else:
        raise RuleError("未知行动")
    return result
