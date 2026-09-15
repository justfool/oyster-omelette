"""修訂版 10 張主要改良。效果用普通函式，自動選付得起的下一張。"""

from dataclasses import dataclass

ALL_MAJORS: tuple[str, ...] = (
    "fireplace_2",
    "fireplace_3",
    "hearth_4",
    "hearth_5",
    "clay_oven",
    "stone_oven",
    "joinery",
    "pottery",
    "basketmaker",
    "well",
)

# 蓋牌費用；灶也可以退回壁爐不另外付錢。
COSTS: dict[str, dict[str, int]] = {
    "fireplace_2": {"clay": 2},
    "fireplace_3": {"clay": 3},
    "hearth_4": {"clay": 4},
    "hearth_5": {"clay": 5},
    "clay_oven": {"clay": 3, "stone": 1},
    "stone_oven": {"clay": 3, "stone": 1},
    "joinery": {"wood": 2, "stone": 2},
    "pottery": {"clay": 2, "stone": 2},
    "basketmaker": {"reed": 2, "stone": 2},
    "well": {"wood": 1, "stone": 3},
}

POINTS: dict[str, int] = {
    "fireplace_2": 1,
    "fireplace_3": 1,
    "hearth_4": 1,
    "hearth_5": 1,
    "clay_oven": 2,
    "stone_oven": 3,
    "joinery": 2,
    "pottery": 2,
    "basketmaker": 2,
    "well": 4,
}

# 數字以主要改良卡文為準：壁爐羊／豬 2、牛 3、蔬菜 2；灶羊 2、豬 3、牛 4、蔬菜 3。
COOK_FOOD = {
    "sheep": 2,
    "wild_boar": 2,
    "cattle": 3,
    "vegetable": 2,
}
HEARTH_COOK = {
    "sheep": 2,
    "wild_boar": 3,
    "cattle": 4,
    "vegetable": 3,
}

# 自動挑選順序：先便宜的烹飪，再爐、工坊、井。
PREFERENCE: tuple[str, ...] = ALL_MAJORS


def starting_supply() -> list[str]:
    return list(ALL_MAJORS)


def owns(player, prefix: str) -> bool:
    return any(card.startswith(prefix) for card in player.majors)


def has_oven(player) -> bool:
    return any(card.endswith("oven") for card in player.majors)


def can_bake_bread(player) -> bool:
    """有壁爐／灶／烤爐就能烤麵包。東方壁爐（A060）不算在這裡。"""
    return (
        owns(player, "fireplace") or owns(player, "hearth") or player.has_fireplace or has_oven(player)
    )


def can_cook(player) -> bool:
    return (
        owns(player, "fireplace")
        or owns(player, "hearth")
        or player.has_fireplace
        or "A060" in player.minors_played
    )


ORIENTAL_COOK = {
    "sheep": 3,
    "wild_boar": 3,
    "cattle": 5,
    "vegetable": 4,
}


def cook_table(player) -> dict[str, int]:
    if "A060" in player.minors_played:
        return ORIENTAL_COOK
    if owns(player, "hearth"):
        return HEARTH_COOK
    return COOK_FOOD


def _discounted_costs(player, major_id: str) -> dict[str, int]:
    from oyster_omelette.effects import stone_discount, wood_discount_on_improvement

    costs = dict(COSTS[major_id])
    if "wood" in costs:
        costs["wood"] = max(0, costs["wood"] - wood_discount_on_improvement(player))
    if "stone" in costs:
        costs["stone"] = max(0, costs["stone"] - stone_discount(player, "major"))
    return costs


def _can_pay(player, major_id: str) -> bool:
    costs = _discounted_costs(player, major_id)
    for resource, amount in costs.items():
        if getattr(player, resource) < amount:
            return False
    return True


def _will_return_fireplace(player, major_id: str, return_fireplace: bool | None) -> bool:
    """壁爐：None 跟現在一樣，有火爐就歸還；True 強制歸還；False 改付磚。"""
    if not major_id.startswith("hearth"):
        return False
    if return_fireplace is False:
        return False
    return owns(player, "fireplace")


def _can_take(
    player, supply: list[str], major_id: str, return_fireplace: bool | None = None
) -> bool:
    if major_id not in supply:
        return False
    if _will_return_fireplace(player, major_id, return_fireplace):
        return True
    if return_fireplace is True:
        return False
    return _can_pay(player, major_id)


def can_take_major(
    player, supply: list[str], major_id: str, return_fireplace: bool | None = None
) -> bool:
    return _can_take(player, supply, major_id, return_fireplace)


def choose_major(player, supply: list[str]) -> str | None:
    for major_id in PREFERENCE:
        if can_take_major(player, supply, major_id):
            return major_id
    return None


def _pay(player, major_id: str) -> None:
    costs = _discounted_costs(player, major_id)
    for resource, amount in costs.items():
        setattr(player, resource, getattr(player, resource) - amount)


def _return_fireplace(player, supply: list[str]) -> None:
    for card in list(player.majors):
        if card.startswith("fireplace"):
            player.majors.remove(card)
            supply.append(card)
            return


def take_major(
    player, supply: list[str], major_id: str, game=None, return_fireplace: bool | None = None
) -> None:
    if not can_take_major(player, supply, major_id, return_fireplace):
        return
    supply.remove(major_id)
    if _will_return_fireplace(player, major_id, return_fireplace):
        player.flags.add("upgraded_hearth")
        _return_fireplace(player, supply)
    else:
        _pay(player, major_id)
    player.majors.append(major_id)
    if major_id.startswith("fireplace") or major_id.startswith("hearth"):
        player.has_fireplace = True
    if game is not None:
        from oyster_omelette.game_log import player_index_of, record_log
        from oyster_omelette.theme import MAJOR_NAMES

        record_log(
            game,
            player_index_of(game, player),
            f"蓋了主要發展：{MAJOR_NAMES.get(major_id, major_id)}",
        )
    from oyster_omelette.effects import after_improvement

    player.just_major = major_id
    after_improvement(game, player)
    player.just_major = ""


def after_taken_major(player, major_id: str, game=None, bake_grain: int | None = None) -> None:
    """蓋主發後：烤爐立刻烤、井開始每回合給食。"""
    if major_id in {"clay_oven", "stone_oven"}:
        bake_best(player, bake_grain)
    if major_id == "well" and game is not None:
        player.well_food_left = well_food_rounds(game.round)


def bake_best(player, grain: int | None = None) -> int:
    """選一種烤法，回傳得到的食物。grain 為 None 時把能烤的小麥烤光。"""
    from oyster_omelette.effects import replace_bake_action

    if replace_bake_action(getattr(player, "_game", None), player):
        return 0
    available = player.grain if grain is None else min(max(0, grain), player.grain)
    if available <= 0:
        from oyster_omelette.effects import after_bake

        after_bake(getattr(player, "_game", None), player)
        return 0
    options: list[tuple[int, int]] = []
    if "clay_oven" in player.majors:
        used = min(1, available)
        options.append((5, used))
    if "stone_oven" in player.majors:
        used = min(2, available)
        options.append((used * 4, used))
    if owns(player, "hearth"):
        options.append((available * 3, available))
    if owns(player, "fireplace") or player.has_fireplace or "A060" in player.minors_played:
        options.append((available * 2, available))
    if not options:
        from oyster_omelette.effects import after_bake

        after_bake(getattr(player, "_game", None), player)
        return 0
    food, used = max(options, key=lambda item: item[0])
    from oyster_omelette.effects import after_bake, bonus_on_bake
    from oyster_omelette.game_log import RESOURCE_NAMES, player_index_of, record_log

    food += bonus_on_bake(player, used)
    player.grain -= used
    player.food += food
    after_bake(getattr(player, "_game", None), player)
    if player._game is not None:
        record_log(
            player._game,
            player_index_of(player._game, player),
            f"烤麵包：{RESOURCE_NAMES['grain']}×{used}",
        )
    return food


@dataclass
class CraftPlan:
    """收成工坊要不要換。None 表示這項跟自動預設。False 表示跳過。"""

    joinery: bool | None = None
    pottery: bool | None = None
    basketmaker: bool | None = None


def convert_crafts(player, plan: CraftPlan | None = None) -> None:
    """收成時各工坊最多換 1 份。不傳 plan 時有材料就換。"""
    use_joinery = True if plan is None or plan.joinery is None else plan.joinery
    use_pottery = True if plan is None or plan.pottery is None else plan.pottery
    use_basket = True if plan is None or plan.basketmaker is None else plan.basketmaker
    if use_joinery and "joinery" in player.majors and player.wood >= 1:
        player.wood -= 1
        player.food += 2
    if use_pottery and "pottery" in player.majors and player.clay >= 1:
        player.clay -= 1
        player.food += 2
    if use_basket and "basketmaker" in player.majors and player.reed >= 1:
        player.reed -= 1
        player.food += 3


def craft_bonus(player) -> int:
    extra = 0
    if "joinery" in player.majors:
        extra += _band(player.wood, (3, 5, 7))
    if "pottery" in player.majors:
        extra += _band(player.clay, (3, 5, 7))
    if "basketmaker" in player.majors:
        extra += _band(player.reed, (2, 4, 5))
    return extra


def _band(count: int, marks: tuple[int, int, int]) -> int:
    if count >= marks[2]:
        return 3
    if count >= marks[1]:
        return 2
    if count >= marks[0]:
        return 1
    return 0


def major_points(player) -> int:
    return sum(POINTS[card] for card in player.majors) + craft_bonus(player)


def well_food_rounds(current_round: int) -> int:
    remaining = max(0, 14 - current_round)
    return min(5, remaining)
