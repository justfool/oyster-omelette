"""已登錄卡的具名效果函式。對照表在 effects.py。"""

import random

from oyster_omelette.farmyard import (
    CellKind,
    first_legal_stable,
    place_field,
    plow_first_legal,
)
from oyster_omelette.majors import bake_best
from oyster_omelette.pastures import enclose_one_pasture, pasture_cells

BUILDING_RESOURCES = frozenset({"wood", "clay", "reed", "stone"})
BUILDING_ACCUM = frozenset(
    {
        "forest",
        "clay_pit",
        "reed_bank",
        "western_quarry",
        "eastern_quarry",
        "grove_3p",
        "grove_4p",
        "copse_4p",
        "hollow_3p",
        "hollow_4p",
    }
)


def _skipped(game, card_id: str) -> bool:
    return game is not None and card_id in getattr(game, "skip_cards", set())


def note_gained_building(player, resource: str, amount: int) -> None:
    if amount <= 0 or resource not in BUILDING_RESOURCES:
        return
    game = getattr(player, "_game", None)
    if game is None or not getattr(game, "work_phase", False):
        return
    player.gained_building = getattr(player, "gained_building", 0) + amount


def _note_plow(player, ok: bool) -> bool:
    if ok:
        from oyster_omelette.effects import after_plow

        after_plow(getattr(player, "_game", None), player)
    return ok


def _pop_plow_cell(game, player) -> tuple[int, int] | None:
    from oyster_omelette.farmyard import can_place_field

    cells = list(getattr(game, "effect_plow_cells", None) or []) if game is not None else []
    while cells:
        row, col = cells.pop(0)
        if game is not None:
            game.effect_plow_cells = cells
        if can_place_field(player.farm, row, col):
            return (row, col)
    return None


def _plow_effect(game, player) -> bool:
    """有指定格就犁那格，否則代打第一塊合法空地。"""
    cell = _pop_plow_cell(game, player)
    if cell is not None:
        return _note_plow(player, place_field(player.farm, cell[0], cell[1]))
    return _note_plow(player, plow_first_legal(player.farm))


def _pop_stable_cell(game) -> tuple[int, int] | None:
    cells = list(getattr(game, "effect_stable_cells", None) or []) if game is not None else []
    if not cells:
        return None
    cell = cells.pop(0)
    if game is not None:
        game.effect_stable_cells = cells
    return cell


def _place_empty_stable(player, row: int, col: int) -> bool:
    try:
        cell = player.farm.cell(row, col)
    except IndexError:
        return False
    if cell.kind != CellKind.EMPTY or cell.stable:
        return False
    count = sum(1 for line in player.farm.cells for item in line if item.stable)
    if count >= 4:
        return False
    cell.stable = True
    return True


def _stable_effect(game, player) -> bool:
    cell = _pop_stable_cell(game)
    if cell is not None and _place_empty_stable(player, cell[0], cell[1]):
        return True
    spot = first_legal_stable(player.farm)
    if spot is None:
        return False
    player.farm.cell(spot[0], spot[1]).stable = True
    return True


def _feed_plow_from_picks(game) -> None:
    from oyster_omelette.picks import CardPicks

    if game is None:
        return
    plan = getattr(game, "space_plan", None)
    extra: list[tuple[int, int]] = []
    if isinstance(plan, CardPicks):
        if plan.plow_cells:
            extra.extend(plan.plow_cells)
        elif plan.plow_cell is not None:
            extra.append(plan.plow_cell)
        if plan.stable_cell is not None:
            game.effect_stable_cells = list(game.effect_stable_cells or []) + [plan.stable_cell]
    if extra:
        game.effect_plow_cells = list(game.effect_plow_cells or []) + extra


def grant(player, resource: str, amount: int) -> None:
    if amount:
        if resource in {"sheep", "wild_boar", "cattle"}:
            from oyster_omelette.animals import house_animals

            house_animals(player, resource, amount)
        else:
            setattr(player, resource, getattr(player, resource) + amount)
        note_gained_building(player, resource, amount)
        from oyster_omelette.effects import after_gain

        after_gain(player, resource, amount)


def remaining_rounds(game) -> int:
    if game is None:
        return 0
    return max(0, 14 - game.round)


def schedule(player, round_no: int, resource: str, amount: int) -> None:
    if amount <= 0 or round_no < 1 or round_no > 14:
        return
    bag = player.round_goods.setdefault(round_no, {})
    bag[resource] = bag.get(resource, 0) + amount


def schedule_next(game, player, count: int, resource: str, amount: int) -> None:
    if game is None:
        return
    for offset in range(1, count + 1):
        schedule(player, game.round + offset, resource, amount)


def collect_round_goods(player, round_no: int) -> None:
    for resource, amount in player.round_goods.pop(round_no, {}).items():
        if resource == "stable":
            game = getattr(player, "_game", None)
            if _skipped(game, "ROUND_STABLE"):
                continue
            for _ in range(amount):
                if not _stable_effect(game, player):
                    break
            continue
        if resource == "field":
            game = getattr(player, "_game", None)
            if _skipped(game, "A019"):
                continue
            for _ in range(amount):
                _plow_effect(game, player)
            continue
        if resource == "worker":
            player.unplaced_workers += amount
            continue
        grant(player, resource, amount)


def veg_fields(player) -> int:
    total = 0
    for row in player.farm.cells:
        for cell in row:
            if cell.kind == CellKind.FIELD and cell.crop == "vegetable":
                total += 1
    for field in getattr(player, "card_fields", []):
        if field.get("only") == "vegetable" or field.get("crop") == "vegetable":
            total += 1
    return total


def grain_fields(player) -> int:
    total = 0
    for row in player.farm.cells:
        for cell in row:
            if cell.kind == CellKind.FIELD and cell.crop == "grain":
                total += 1
    return total


def empty_fields(player) -> int:
    total = 0
    for row in player.farm.cells:
        for cell in row:
            if cell.kind == CellKind.FIELD and not cell.crop:
                total += 1
    return total


def unfenced_stables(player) -> int:
    fenced = pasture_cells(player.farm)
    total = 0
    for row, line in enumerate(player.farm.cells):
        for col, cell in enumerate(line):
            if cell.stable and (row, col) not in fenced:
                total += 1
    return total


def improvements_in_front(player) -> int:
    return len(player.majors) + len(player.minors_played)


def _has(player, card_id: str) -> bool:
    return card_id in player.occupations_played or card_id in player.minors_played


# --- after_play ---


def A001_after_play(game, player) -> None:
    from oyster_omelette.pastures import find_pastures

    _feed_plow_from_picks(game)
    count = sum(1 for row in player.farm.cells for cell in row if cell.stable)
    if count >= 4:
        return
    chosen = _pop_stable_cell(game)
    if chosen is not None:
        # 指定格在 place_worker 已驗過；這裡只防繞過驗證的直接呼叫炸例外。
        if _place_empty_stable(player, chosen[0], chosen[1]):
            return
    for group in find_pastures(player.farm):
        if len(group) != 1:
            continue
        row, col = next(iter(group))
        cell = player.farm.cell(row, col)
        if not cell.stable:
            cell.stable = True
            return


def A002_after_play(game, player) -> None:
    _feed_plow_from_picks(game)
    _plow_effect(game, player)


def A020_after_play(game, player) -> None:
    from oyster_omelette.picks import CardPicks

    _feed_plow_from_picks(game)
    plan = getattr(game, "space_plan", None) if game is not None else None
    if isinstance(plan, CardPicks) and (plan.plow_cells is not None or plan.plow_cell is not None):
        n = len(plan.plow_cells or ([plan.plow_cell] if plan.plow_cell else []))
    else:
        n = 2
    for _ in range(n):
        _plow_effect(game, player)


def A020_cost(player, _card) -> dict[str, int]:
    game = getattr(player, "_game", None)
    if game is not None and game.round >= 4:
        return {"grain": 1, "food": 1}
    return {"grain": 1}


def A030_after_bake(game, player) -> None:
    if _skipped(game, "A030") or player.grain < 1:
        return
    player.grain -= 1
    grant(player, "food", 2)
    player.bonus_points += 1


def A037_after_renovate(game, player, _before) -> None:
    if _skipped(game, "A037") or player.wood < 1:
        return
    player.wood -= 1
    player.bonus_points += 1
    grant(player, "grain", 1)


def A041_after_improvement(_game, player) -> None:
    if "upgraded_hearth" not in player.flags:
        return
    player.flags.discard("upgraded_hearth")
    grant(player, "wood", 2)
    grant(player, "vegetable", 1)


def A043_after_stables(game, player, count: int) -> None:
    if count >= 1:
        schedule_next(game, player, 3, "food", 1)


def A045_after_renovate(game, player, before) -> None:
    if before == CellKind.WOOD_ROOM and "A045_fired" not in player.flags:
        player.flags.add("A045_fired")
        schedule_next(game, player, 6, "food", 1)


def A046_after_space(game, player, space_id: str) -> None:
    if space_id == "sheep":
        schedule_next(game, player, 2, "food", 1)


def A047_after_play(game, player) -> None:
    n = player.farm.fences.used()
    schedule_next(game, player, n, "food", 1)


def A049_after_round_start(game, player) -> None:
    if game is not None and getattr(game, "reed_was_stocked", False):
        grant(player, "food", 1)


def A052_after_space(game, player, space_id: str) -> None:
    if space_id not in WOOD_SPACES or game is None:
        return
    pigs = game.space("wild_boar")
    if pigs is not None and pigs.accumulated >= 1:
        grant(player, "food", 2)


def A060_after_play(game, player) -> None:
    supply = game.major_supply if game is not None else []
    from oyster_omelette.majors import _return_fireplace, owns

    if owns(player, "fireplace"):
        _return_fireplace(player, supply)
        return
    for card in list(player.majors):
        if card.startswith("hearth"):
            player.majors.remove(card)
            supply.append(card)
            return


def A068_after_fence(game, player, _cells) -> None:
    if game is None or getattr(player, "a068_done", False):
        return
    if getattr(player, "last_fence_cost", 0) >= game.round:
        grant(player, "vegetable", 1)
        player.a068_done = True


def A074_after_stables(game, player, count: int) -> None:
    if count >= 1:
        schedule_next(game, player, 3, "wood", 1)


def A076_after_round_start(game, player) -> None:
    if _skipped(game, "A076") or player.clay < 1 or player.grain < 1:
        return
    player.grain -= 1
    grant(player, "clay", 2)
    grant(player, "food", 1)


def A089_after_play(game, player) -> None:
    if game is None:
        return
    for offset in (3, 6, 9):
        schedule(player, game.round + offset, "stable", 1)


def A091_after_space(game, player, space_id: str) -> None:
    if space_id not in WOOD_SPACES or _skipped(game, "A091") or player.food < 3:
        return
    player.food -= 3
    _plow_effect(game, player)


def A004_after_play(_game, player) -> None:
    rooms = player.farm.room_count()
    extra = 1 if rooms > player.family_size() else 0
    grant(player, "wood", rooms + extra)


def A005_after_play(_game, player) -> None:
    grant(player, "clay", player.clay // 2)


def A007_after_play(_game, player) -> None:
    grant(player, "food", grain_fields(player))
    grant(player, "grain", veg_fields(player))


def A006_after_play(_game, player) -> None:
    if "well" in player.majors:
        grant(player, "stone", 1)
    if "joinery" in player.majors:
        grant(player, "wood", 1)
    if "pottery" in player.majors:
        grant(player, "clay", 1)
    if "basketmaker" in player.majors:
        grant(player, "reed", 1)


def A008_after_play(_game, player) -> None:
    grant(player, "grain", 1)
    grant(player, "vegetable", 1)


def A009_after_play(_game, player) -> None:
    grant(player, "cattle", 1)


def A033_after_play(game, player) -> None:
    left = remaining_rounds(game)
    player.bonus_points += left
    grant(player, "food", 2 * left)


def A044_after_play(game, player) -> None:
    schedule_next(game, player, 3, "food", 1)


def A069_after_play(game, player) -> None:
    if game is None:
        return
    for offset in (4, 7, 9):
        schedule(player, game.round + offset, "vegetable", 1)


def A125_after_play(_game, player) -> None:
    if player.farm.house_material() == CellKind.CLAY_ROOM and player.farm.room_count() == 2:
        grant(player, "clay", 3)
        grant(player, "reed", 2)
        grant(player, "stone", 2)


def B045_after_play(game, player) -> None:
    schedule_next(game, player, 3, "food", 1)


def B066_after_play(game, player) -> None:
    if game is None:
        return
    for round_no in (5, 8, 11, 14):
        if round_no > game.round:
            schedule(player, round_no, "grain", 1)


def B074_after_play(game, player) -> None:
    if game is None:
        return
    for round_no in range(game.round + 1, 15):
        if round_no % 2 == 0:
            schedule(player, round_no, "wood", 1)


def A055_after_improvement(_game, player) -> None:
    grant(player, "food", 1)


def A112_after_play(_game, player) -> None:
    grant(player, "grain", 1)


def A057_after_play(_game, player) -> None:
    if player.sheep >= 4:
        grant(player, "food", 4)
    elif player.sheep >= 3:
        grant(player, "food", 3)
    elif player.sheep >= 1:
        grant(player, "food", 2)
    if player.cattle >= 3:
        grant(player, "food", 4)
    elif player.cattle >= 2:
        grant(player, "food", 3)
    elif player.cattle >= 1:
        grant(player, "food", 2)


def A117_after_play(_game, player) -> None:
    grant(player, "wood", improvements_in_front(player))


def A121_after_play(_game, player) -> None:
    grant(player, "clay", 1)


def A134_after_play(_game, player) -> None:
    grant(player, "wood", 1)
    grant(player, "clay", 1)


def B002_after_play(_game, player) -> None:
    enclose_one_pasture(player.farm)


def B008_after_play(_game, player) -> None:
    grant(player, "vegetable", 1)


def B016_after_play(_game, player) -> None:
    grant(player, "food", 1)


def B025_after_play(_game, player) -> None:
    grant(player, "food", 1)


def B025_after_occupation(game, player, card_id: str) -> None:
    if card_id != "B025":
        bake_best(player)


def B033_after_play(game, player) -> None:
    player.bonus_points += remaining_rounds(game)
    player.cannot_renovate = True


def B089_after_play(_game, player) -> None:
    grant(player, "wood", 1)


def B102_after_play(game, player) -> None:
    count = game.player_count if game is not None else 1
    if count <= 1:
        grant(player, "grain", 2)
    elif count == 2:
        grant(player, "clay", 3)
    elif count == 3:
        grant(player, "reed", 2)
    else:
        grant(player, "sheep", 2)


def B123_after_play(_game, player) -> None:
    if player.food < 1:
        return
    player.food -= 1
    grant(player, "stone", player.farm.room_count())


# --- after_space / take ---


def A067_after_space(_game, player, space_id: str) -> None:
    if space_id == "grain_seeds":
        grant(player, "grain", 1)


def A042_after_space(_game, player, space_id: str) -> None:
    if space_id == "fishing":
        grant(player, "wood", 1)
    elif space_id == "forest":
        grant(player, "food", 1)


def A051_after_space(_game, player, space_id: str) -> None:
    if space_id == "fishing":
        grant(player, "food", 2)


def A066_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"sheep", "wild_boar", "cattle"}:
        return
    if getattr(player, "take_had", 0) >= 1:
        grant(player, "grain", 1)


def A103_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"fishing", "traveling_players"}:
        return
    amount = getattr(player, "take_amount", 0)
    if amount >= 3:
        grant(player, "reed", 1)
    elif amount == 2:
        grant(player, "grain", 1)
    elif amount == 1:
        grant(player, "vegetable", 1)


def A109_after_space(game, player, space_id: str) -> None:
    if space_id != "major_or_minor":
        return
    if getattr(player, "just_played_minor", False):
        grant(player, "food", 3)
        player.just_played_minor = False


def A121_after_space(_game, player, space_id: str) -> None:
    if space_id in {"lessons", "lessons_3p", "lessons_4p", "clay_pit"}:
        grant(player, "clay", 1)


def A122_after_space(_game, player, space_id: str) -> None:
    if space_id == "sow_and_or_bake":
        grant(player, "clay", 2)
        grant(player, "wood", 1)


def A065_before_sow(_game, player, space_id: str) -> None:
    if space_id in {"sow_and_or_bake", "plow_and_or_sow"}:
        grant(player, "grain", 1)


def A079_after_sow(_game, player, planted: dict[str, int]) -> None:
    if planted.get("vegetable", 0) > 0:
        grant(player, "clay", 1)
        grant(player, "stone", 1)


def A105_after_plow(_game, player) -> None:
    grant(player, "clay", 1)
    grant(player, "food", 1)


def A124_before_space(game, player, space_id: str) -> None:
    if game is None:
        return
    round_spaces = game.board.revealed_round_cards[4:7]
    if space_id in round_spaces:
        grant(player, "stone", 1)


def A064_after_harvest(_game, player) -> None:
    from oyster_omelette.farmyard import CellKind

    n = 0
    for row in player.farm.cells:
        for cell in row:
            if cell.kind == CellKind.FIELD and cell.crop == "grain" and cell.crop_count > 0:
                n += 1
    grant(player, "food", n)


def A104_after_harvest(game, player) -> None:
    if game is None:
        return
    for space_id in WOOD_SPACES:
        space = game.space(space_id)
        if space is None:
            continue
        if space.accumulated == 2:
            grant(player, "wood", 1)
        elif space.accumulated >= 3:
            grant(player, "food", 1)


def A107_after_space(_game, player, space_id: str) -> None:
    if space_id not in BUILDING_ACCUM:
        return
    n = getattr(player, "placed_this_round", 0)
    amount = getattr(player, "take_amount", 0)
    if (n, amount) in {(1, 5), (2, 4), (3, 3)}:
        grant(player, "food", 1)


def A115_after_space(game, player, space_id: str) -> None:
    if space_id not in WOOD_SPACES:
        return
    from oyster_omelette.farmyard import apply_sow, default_sow_plan

    plants = default_sow_plan(player)[:1]
    if plants:
        apply_sow(player, plants)


def A118_after_harvest(game, player) -> None:
    grant(player, "wood", 1)
    if _skipped(game, "A118"):
        return
    bought = 0
    while bought < 2 and player.food >= 1:
        player.food -= 1
        grant(player, "wood", 1)
        bought += 1


def A126_before_space(game, player, space_id: str) -> None:
    if game is None:
        return
    goods = ("wood", "clay", "reed", "stone")
    revealed = game.board.revealed_round_cards[:4]
    if space_id in revealed:
        grant(player, goods[revealed.index(space_id)], 1)


def A139_after_play(game, player) -> None:
    if game is None:
        return
    from oyster_omelette.majors import can_take_major, take_major

    for major_id in ("fireplace_2", "fireplace_3"):
        if can_take_major(player, game.major_supply, major_id):
            take_major(player, game.major_supply, major_id, game)
            return


def A139_after_space(_game, player, space_id: str) -> None:
    if space_id in {"hollow_3p", "hollow_4p"}:
        grant(player, "food", 1)


def A141_before_return_home(game, player) -> None:
    if game is None:
        return
    labor = game.space("day_laborer")
    grain = game.space("grain_seeds")
    if (
        labor is not None
        and grain is not None
        and labor.occupant is not None
        and grain.occupant is not None
    ):
        grant(player, "vegetable", 1)


def A146_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"fishing", "traveling_players"}:
        return
    amount = getattr(player, "take_amount", 0)
    extra = {2: "stone", 3: "reed", 4: "clay", 5: "wood"}.get(amount)
    if extra:
        grant(player, extra, 1)


def A163_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"resource_market_3p", "resource_market_4p"}:
        return
    n = getattr(player, "placed_this_round", 0)
    extra = {1: "wood", 2: "clay", 3: "reed", 4: "stone", 5: "stone"}.get(n)
    if extra:
        grant(player, extra, 1)


def A168_after_space(game, player, space_id: str) -> None:
    if space_id not in {"lessons", "lessons_3p", "lessons_4p"}:
        return
    if _skipped(game, "A168"):
        return
    from oyster_omelette.animals import house_animals
    from oyster_omelette.picks import CardPicks

    kind = "sheep"
    plan = getattr(game, "space_plan", None) if game is not None else None
    if isinstance(plan, CardPicks) and plan.buy_animal:
        kind = plan.buy_animal
    costs = {"sheep": 0, "wild_boar": 1, "cattle": 2}
    if kind not in costs:
        return
    cost = costs[kind]
    if player.food < cost:
        return
    player.food -= cost
    house_animals(player, kind, 1)


def A106_after_harvest(_game, player) -> None:
    food = 0
    for row in player.farm.cells:
        for cell in row:
            if cell.crop_count != 1:
                continue
            if cell.crop == "grain":
                food += 2
            elif cell.crop == "vegetable":
                food += 1
    grant(player, "food", food)


def A145_after_harvest_end(_game, player) -> None:
    grant(player, "reed", 1)


def A157_before_return_home(game, player) -> None:
    if game is None:
        return
    lesson_ids = ("lessons", "lessons_3p", "lessons_4p")
    found = False
    empty = False
    for space_id in lesson_ids:
        space = game.space(space_id)
        if space is None:
            continue
        found = True
        if space.occupant is None:
            empty = True
            break
    if found and empty:
        grant(player, "food", 1)


def A031_on_score(player) -> int:
    from oyster_omelette.scoring import unused_spaces

    return min(len(player.majors), unused_spaces(player))


def A099_on_score(player) -> int:
    from oyster_omelette.pastures import find_pastures

    return 2 * sum(1 for group in find_pastures(player.farm) if len(group) >= 3)


COOKING_MAJORS = frozenset(
    {"fireplace_2", "fireplace_3", "hearth_4", "hearth_5", "clay_oven", "stone_oven"}
)


def A101_on_score(player) -> int:
    return sum(1 for major_id in player.majors if major_id in COOKING_MAJORS)


def A134_on_score(player) -> int:
    from oyster_omelette.animals import _pasture_units

    total = 0
    for group, cap in _pasture_units(player):
        held = sum(player.farm.cell(row, col).animal_count for row, col in group)
        if cap > 0 and held >= cap:
            total += 1
    return total


def A153_after_animals(player) -> None:
    if player.wild_boar < 5:
        return
    if "A153_pigs" in player.flags:
        return
    player.flags.add("A153_pigs")
    player.bonus_points += 3


def A078_after_space(_game, player, space_id: str) -> None:
    if space_id == "fishing":
        grant(player, "food", 1)
        grant(player, "reed", 1)


def A080_on_take(_player, resource: str, _space_id: str) -> int:
    return 1 if resource == "stone" else 0


def A114_after_space(game, player, space_id: str) -> None:
    if space_id != "day_laborer":
        return
    if game is not None and game.round >= 6 and player.prefer_vegetable:
        grant(player, "vegetable", 1)
    else:
        grant(player, "grain", 1)


def A119_after_space(_game, player, space_id: str) -> None:
    if space_id in {"farmland", "grain_seeds", "sow_and_or_bake", "plow_and_or_sow"}:
        grant(player, "wood", 1)


def A138_after_space(_game, player, space_id: str) -> None:
    if space_id != "fishing" or player.wood < 1:
        return
    player.wood -= 1
    grant(player, "food", player.family_size())
    grant(player, "reed", 1)


def A155_after_space(_game, player, space_id: str) -> None:
    if space_id == "traveling_players":
        grant(player, "wood", 1)
        grant(player, "grain", 1)


def B047_after_space(game, player, space_id: str) -> None:
    if space_id == "fishing":
        schedule_next(game, player, 3, "food", 1)


def B056_after_space(_game, player, space_id: str) -> None:
    if space_id in {"day_laborer", "forest", "clay_pit", "reed_bank"}:
        grant(player, "food", 1)


def B062_after_space(game, player, space_id: str) -> None:
    if space_id != "grain_seeds" or game is None:
        return
    farmland = game.space("farmland")
    if farmland is not None and farmland.occupant is not None:
        grant(player, "food", 3)


def B077_after_space(_game, player, space_id: str) -> None:
    if space_id == "day_laborer":
        grant(player, "clay", 3)


def B091_after_space(game, player, space_id: str) -> None:
    if space_id != "day_laborer":
        return
    from oyster_omelette.picks import FieldPicks

    plan = getattr(game, "space_plan", None)
    if isinstance(plan, FieldPicks) and plan.plow is False:
        return
    cell = plan.plow_cell if isinstance(plan, FieldPicks) else None
    if cell is not None:
        _note_plow(player, place_field(player.farm, cell[0], cell[1]))
        return
    _note_plow(player, plow_first_legal(player.farm))


def B108_after_space(_game, player, space_id: str) -> None:
    if space_id in {"forest", "grove_3p", "grove_4p", "copse_4p"}:
        bake_best(player)


def B121_after_space(game, player, space_id: str) -> None:
    if space_id in {"forest", "reed_bank"}:
        grant(player, "clay", 1)
    elif space_id == "clay_pit" and game is not None and game.player_count >= 3:
        grant(player, "clay", 1)


def B142_after_space(_game, player, space_id: str) -> None:
    if space_id == "grain_seeds":
        grant(player, "vegetable", 1)


def B156_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"resource_market_3p", "resource_market_4p"}:
        return
    if player.prefer_vegetable:
        grant(player, "grain", 1)
    else:
        grant(player, "clay", 1)


def B166_after_space(_game, player, space_id: str) -> None:
    if space_id == "grain_seeds" and player.food >= 1:
        player.food -= 1
        grant(player, "cattle", 1)


# --- score ---


def A038_on_score(player) -> int:
    material = player.farm.house_material()
    if material == CellKind.WOOD_ROOM:
        return 3
    if material == CellKind.CLAY_ROOM:
        return 2
    return 0


def A098_on_score(player) -> int:
    return unfenced_stables(player)


def A133_on_score(player) -> int:
    n = improvements_in_front(player)
    for need, pts in ((10, 9), (9, 7), (8, 5), (7, 4), (6, 3), (5, 2)):
        if n >= need:
            return pts
    return 0


def B039_on_score(player) -> int:
    return player.sheep // 3


def B099_on_score(player) -> int:
    if "B099" not in player.occupations_played:
        return 0
    index = player.occupations_played.index("B099")
    return len(player.occupations_played) - index - 1


# --- round start / harvest ---


def B057_after_round_start(_game, player) -> None:
    if player.farm.house_material() == CellKind.WOOD_ROOM:
        grant(player, "food", 1)


def B114_after_round_start(_game, player) -> None:
    if player.farm.room_count() >= 3 and player.family_size() == 2:
        grant(player, "food", 1)
        grant(player, "vegetable" if player.prefer_vegetable else "grain", 1)


def B118_after_round_start(_game, player) -> None:
    if player.farm.room_count() == 2:
        grant(player, "wood", 1)


def B089_after_round_start(_game, player) -> None:
    if player.farm.house_material() != CellKind.STONE_ROOM:
        return
    if player.wood < 1 or first_legal_stable(player.farm) is None:
        return
    player.wood -= 1
    _stable_effect(_game, player)


def A112_after_harvest(game, player) -> None:
    if _skipped(game, "A112"):
        return
    extra = 0
    for row in player.farm.cells:
        for cell in row:
            if cell.kind != CellKind.FIELD or cell.crop != "grain":
                continue
            if cell.crop_count <= 0:
                continue
            extra += 1
            cell.crop_count -= 1
            if cell.crop_count == 0:
                cell.crop = None
    if extra:
        grant(player, "grain", extra)


def B039_after_harvest(_game, player) -> None:
    sheep = player.sheep
    if sheep >= 7:
        grant(player, "food", 3)
    elif sheep >= 4:
        grant(player, "food", 2)
    elif sheep >= 1:
        grant(player, "food", 1)


def B050_after_harvest(_game, player) -> None:
    grant(player, "food", player.sheep // 3 + player.cattle // 2)


def B061_after_harvest(_game, player) -> None:
    if grain_fields(player) >= 1 and veg_fields(player) >= 1 and empty_fields(player) >= 1:
        grant(player, "food", 3)


def A063_on_bake(player, _grain_used: int) -> int:
    game = getattr(player, "_game", None)
    if game is None:
        return 0
    if game.last_harvest_round > 0 and game.round == game.last_harvest_round + 1:
        return 3
    return 0


# --- rooms / renovate ---


def A110_after_rooms(_game, player, _count: int) -> None:
    if player.farm.house_material() == CellKind.CLAY_ROOM:
        grant(player, "food", 3)


def A111_after_rooms(game, player, count: int) -> None:
    if count >= 1:
        schedule_next(game, player, 4, "food", 1)


def A110_after_renovate(_game, player, before) -> None:
    if before == CellKind.CLAY_ROOM:
        grant(player, "food", 3)


def A120_after_renovate(game, player, before) -> None:
    if before == CellKind.WOOD_ROOM and "A120_fired" not in player.flags:
        player.flags.add("A120_fired")
        schedule_next(game, player, 5, "clay", 2)


def B016_after_renovate(_game, player, _before) -> None:
    _stable_effect(_game, player)


def B107_after_renovate(game, player, _before) -> None:
    if player.farm.house_material() != CellKind.STONE_ROOM:
        return
    if "B107_fired" in player.flags or game is None:
        return
    player.flags.add("B107_fired")
    for round_no in range(game.round + 1, 15):
        schedule(player, round_no, "food", 3)


def B109_before_occupation(_game, player) -> None:
    if player.wood < 1:
        return
    player.wood -= 1
    grant(player, "food", len(player.occupations_played))


# --- costs / capacity / anytime ---


def A012_pasture_capacity(_player) -> int:
    return 2


def A088_fence_discount(_player) -> int:
    return 3


def use_B080(player, clay_paid: int) -> bool:
    table = {2: 1, 3: 2, 4: 3}
    if clay_paid not in table or player.clay < clay_paid:
        return False
    player.clay -= clay_paid
    grant(player, "stone", table[clay_paid])
    return True


WOOD_SPACES = frozenset({"forest", "grove_3p", "grove_4p", "copse_4p"})
ANIMAL_MARKETS = {
    "sheep": "sheep",
    "wild_boar": "wild_boar",
    "cattle": "cattle",
}


def A016_after_play(_game, player) -> None:
    grant(player, "clay", 1)


def A016_fence_budget(player) -> int:
    plan = getattr(getattr(player, "_game", None), "space_plan", None)
    if getattr(plan, "use_clay", None) is False:
        return 0
    return player.clay


def A016_pay_fence(player, amount: int) -> bool:
    plan = getattr(getattr(player, "_game", None), "space_plan", None)
    use_clay = getattr(plan, "use_clay", None)
    if use_clay is False:
        return False
    if use_clay is True:
        if player.clay >= amount:
            player.clay -= amount
            return True
        return False
    if player.wood >= amount:
        player.wood -= amount
        return True
    need = amount - player.wood
    if player.clay >= need:
        player.clay -= need
        player.wood = 0
        return True
    return False


def A024_after_space(game, player, space_id: str) -> None:
    if space_id not in {"farmland", "plow_and_or_sow"}:
        return
    if _skipped(game, "A024"):
        return
    bake_best(player)


def A032_on_score(player) -> int:
    covered = len(pasture_cells(player.farm))
    if covered >= 10:
        return 4
    if covered >= 8:
        return 3
    if covered >= 7:
        return 2
    if covered >= 6:
        return 1
    return 0


def A050_after_any(game, holder, actor, space_id: str) -> None:
    if space_id != "cattle" or game is None:
        return
    grant(holder, "food", 3)
    for other in game.players:
        if other is not holder:
            grant(other, "food", 1)


def A056_after_space(game, player, space_id: str) -> None:
    if space_id not in WOOD_SPACES or player.wood < 2 or game is None:
        return
    player.wood -= 2
    grant(player, "food", 3)
    space = game.space(space_id)
    if space is not None:
        space.accumulated += 2


def A090_after_round_start(_game, player) -> None:
    if player.farm.house_material() != CellKind.STONE_ROOM or player.food < 1:
        return
    player.food -= 1
    _plow_effect(_game, player)


def A092_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"family_growth", "family_growth_without_room"}:
        return
    if player.food < 1 or player.newborns_this_round < 1:
        return
    player.food -= 1
    player.newborns_this_round -= 1
    player.unplaced_workers += 1


def A108_after_space(game, player, space_id: str) -> None:
    if space_id not in WOOD_SPACES or player.wood < 1 or game is None:
        return
    player.wood -= 1
    grant(player, "food", 2)
    space = game.space(space_id)
    if space is not None:
        space.accumulated += 1


def A147_after_space(_game, player, space_id: str) -> None:
    kind = ANIMAL_MARKETS.get(space_id)
    if kind is None or player.food < 1:
        return
    player.food -= 1
    from oyster_omelette.animals import house_animals

    house_animals(player, kind, 1)


def A165_after_play(_game, player) -> None:
    grant(player, "wild_boar", 1)


def A165_after_return_home(game, player) -> None:
    from oyster_omelette.animals import animal_total
    from oyster_omelette.pastures import capacity_for

    if game is None or game.round != 12:
        return
    if player.wild_boar >= 2 and animal_total(player) < capacity_for(player):
        player.wild_boar += 1


def A160_after_any(_game, holder, actor, space_id: str) -> None:
    if space_id != "traveling_players" or holder is actor:
        return
    grant(holder, "food", 1)
    grant(holder, "wood", 1)
    if holder.food >= 2:
        holder.food -= 2
        grant(holder, "vegetable", 1)


def B036_cost(player, _card) -> dict[str, int]:
    n = player.family_size()
    return {"clay": n, "food": n}


def B084_after_play(game, player) -> None:
    schedule_next(game, player, 2, "wild_boar", 1)


def use_B104(player, want: str) -> bool:
    if want not in {"wild_boar", "vegetable", "stone"} or player.sheep < 1:
        return False
    player.sheep -= 1
    grant(player, want, 1)
    return True


# --- remaining base-box cards ---


def A019_after_play(game, player) -> None:
    if game is None:
        return
    schedule(player, game.round + 5, "field", 1)


def A026_share(_player, space) -> bool:
    return space.id in {"family_growth", "family_growth_without_room"}


def A053_after_return_home(_game, player) -> None:
    if getattr(player, "gained_building", 0) >= 7:
        grant(player, "food", 2)


def use_A071(
    player, source: tuple[int, int] | None = None, dest: tuple[int, int] | None = None
) -> bool:
    src_cell = None
    empty = None
    if source is not None:
        src_cell = player.farm.cell(source[0], source[1])
        if src_cell.kind != CellKind.FIELD or not src_cell.crop or src_cell.crop_count < 2:
            return False
    if dest is not None:
        empty = player.farm.cell(dest[0], dest[1])
        if empty.kind != CellKind.FIELD or empty.crop:
            return False
    if src_cell is None or empty is None:
        for row in player.farm.cells:
            for cell in row:
                if cell.kind != CellKind.FIELD:
                    continue
                if src_cell is None and cell.crop and cell.crop_count >= 2:
                    src_cell = cell
                elif empty is None and not cell.crop:
                    empty = cell
    if src_cell is None or empty is None:
        return False
    empty.crop = src_cell.crop
    empty.crop_count = 1
    src_cell.crop_count -= 1
    if src_cell.crop_count == 0:
        src_cell.crop = None
    return True


def A083_after_fence(_game, player, cells) -> None:
    if cells is None or len(cells) < 4:
        return
    from oyster_omelette.animals import house_animals

    house_animals(player, "sheep", 2)


def A086_after_play(_game, player) -> None:
    grant(player, "grain" if player.prefer_vegetable else "wood", 1)


def A086_house(player) -> int:
    return max(0, player.farm.room_count() - 1)


def A102_after_play(_game, player) -> None:
    player.goods_piles["A102"] = [
        "wood",
        "grain",
        "reed",
        "stone",
        "vegetable",
        "clay",
        "reed",
        "vegetable",
    ]


def use_A102(player) -> bool:
    pile = player.goods_piles.get("A102")
    if not pile or player.food < 1:
        return False
    player.food -= 1
    grant(player, pile.pop(0), 1)
    return True


def B010_family(_player) -> int:
    return 1


def B019_after_play(_game, player) -> None:
    player.tokens["B019"] = 2


def B019_after_space(_game, player, space_id: str) -> None:
    if space_id != "farmland":
        return
    left = player.tokens.get("B019", 0)
    if left <= 0:
        return
    if _plow_effect(_game, player):
        player.tokens["B019"] = left - 1


def B024_keep_turn(_game, player, space_id: str) -> bool:
    if "B024_combo" in player.flags:
        player.flags.discard("B024_combo")
        return False
    if space_id in {"sheep", "wild_boar", "cattle"}:
        player.flags.add("B024_combo")
        return True
    return False


def B068_after_play(_game, player) -> None:
    player.card_fields.append({"only": "vegetable", "crop": None, "crop_count": 0})


def B087_after_space(game, player, space_id: str) -> None:
    if space_id != "day_laborer":
        return
    from oyster_omelette.effects import (
        after_renovate,
        after_rooms_built,
        can_afford_renovate,
        can_afford_room,
        can_skip_to_stone,
        pay_for_renovate,
        pay_for_room,
    )
    from oyster_omelette.farmyard import build_one_room, first_legal_room, renovate_house

    if can_afford_room(player) and first_legal_room(player.farm) is not None:
        pay_for_room(player)
        build_one_room(player.farm)
        after_rooms_built(game, player, 1)
        return
    if can_afford_renovate(player):
        before = player.farm.house_material()
        pay_for_renovate(player)
        if before == CellKind.WOOD_ROOM and can_skip_to_stone(player):
            renovate_house(player.farm)
            renovate_house(player.farm)
        else:
            renovate_house(player.farm)
        after_renovate(game, player, before)


def B097_after_round_start(game, player) -> None:
    if player.farm.house_material() != CellKind.STONE_ROOM:
        return
    from oyster_omelette.cards import can_play_minor, play_minor, play_occupation

    if player.occupations_hand and player.food >= 1:
        player.food -= 1
        play_occupation(player, player.occupations_hand[0], game)
        return
    for card_id in list(player.minors_hand):
        if can_play_minor(player, card_id, game):
            play_minor(player, card_id, game)
            return


def B098_on_score(player) -> int:
    from oyster_omelette.effects import extra_house_capacity, extra_pasture_capacity
    from oyster_omelette.pastures import find_pastures, pasture_cells

    extra = extra_pasture_capacity(player)
    caps = []
    for group in find_pastures(player.farm):
        cap = 2 * len(group)
        for row, col in group:
            if player.farm.cell(row, col).stable:
                cap *= 2
        cap += extra
        caps.append(cap)
    if not caps:
        return 0
    animals = player.sheep + player.wild_boar + player.cattle
    fenced = pasture_cells(player.farm)
    unfenced = 0
    for row_index, row in enumerate(player.farm.cells):
        for col_index, cell in enumerate(row):
            if cell.stable and (row_index, col_index) not in fenced:
                unfenced += 1
    absorb = 1 + extra_house_capacity(player) + unfenced
    spacious = [cap for cap in caps if cap >= 4]
    placed = min(len(spacious), animals)
    if placed == 0:
        return 0
    remaining = animals - placed
    small = sum(cap for cap in caps if cap < 4)
    overflow = max(0, remaining - absorb - small)
    slack = sum(cap - 4 for cap in spacious[:placed])
    leftover = max(0, overflow - slack)
    ruined = 0
    while leftover > 0 and ruined < placed:
        ruined += 1
        leftover = max(0, leftover - 3)
    return placed - ruined


def B136_after_play(game, player) -> None:
    left = remaining_rounds(game)
    if left >= 9:
        grant(player, "wood", 4)
    elif left >= 6:
        grant(player, "wood", 3)
    elif left >= 3:
        grant(player, "wood", 2)
    elif left >= 1:
        grant(player, "wood", 1)


def B136_shared_score(player) -> int:
    game = getattr(player, "_game", None)
    players = game.players if game is not None else [player]
    most = max(holder.farm.room_count() for holder in players)
    return 3 if player.farm.room_count() == most else 0


def B163_try(game, player) -> None:
    if "B163_fired" in player.flags or game is None:
        return
    if player.farm.room_count() != 2:
        return
    if any(other is not player and other.farm.room_count() == 2 for other in game.players):
        return
    player.flags.add("B163_fired")
    grant(player, "wood", 3)
    grant(player, "clay", 2)
    grant(player, "reed", 1)
    grant(player, "stone", 1)


def B163_after_play(game, player) -> None:
    B163_try(game, player)


def B163_after_round_start(game, player) -> None:
    B163_try(game, player)


def B163_after_any_rooms(game, holder, _builder, _count: int) -> None:
    B163_try(game, holder)


def B164_after_play(game, player) -> None:
    if game is None:
        return
    for offset in (2, 5, 8, 10):
        schedule(player, game.round + offset, "sheep", 1)


# --- Artifex 難度 5 ---

ACCUM_KIND = {
    "forest": "wood",
    "grove_3p": "wood",
    "grove_4p": "wood",
    "copse_4p": "wood",
    "clay_pit": "clay",
    "hollow_3p": "clay",
    "hollow_4p": "clay",
    "reed_bank": "reed",
    "western_quarry": "stone",
    "eastern_quarry": "stone",
    "fishing": "food",
    "traveling_players": "food",
    "sheep": "sheep",
    "wild_boar": "wild_boar",
    "cattle": "cattle",
}


def _play_free_occupation(game, player) -> bool:
    from oyster_omelette.cards import play_occupation

    if not player.occupations_hand:
        return False
    specified = list(getattr(game, "effect_occupations", None) or []) if game is not None else []
    card_id = next((item for item in specified if item in player.occupations_hand), "")
    if not card_id:
        card_id = player.occupations_hand[0]
    play_occupation(player, card_id, game)
    return True


def _play_free_minor(game, player) -> None:
    from oyster_omelette.cards import play_minor
    from oyster_omelette.picks import first_playable_minor

    minor = first_playable_minor(player, game)
    if minor:
        play_minor(player, minor, game)


def A003_after_play(game, player) -> None:
    if _skipped(game, "A003"):
        return
    specified = list(getattr(game, "effect_occupations", None) or []) if game is not None else []
    if specified:
        pool = [card_id for card_id in specified if card_id in player.occupations_hand]
    else:
        pool = list(player.occupations_hand[:3])
    if not pool:
        return
    from oyster_omelette.cards import play_occupation

    play_occupation(player, random.choice(pool), game)


def A013_after_play(game, player) -> None:
    from oyster_omelette.effects import after_renovate
    from oyster_omelette.farmyard import renovate_house

    grant(player, "clay", 3)
    if _skipped(game, "A013"):
        return
    before = player.farm.house_material()
    if before == CellKind.STONE_ROOM:
        return
    renovate_house(player.farm)
    after_renovate(game, player, before)


def A014_after_rooms(_game, player, count: int) -> None:
    if count < 2:
        return
    grant(player, "reed", 2)
    material = player.farm.house_material()
    if material == CellKind.STONE_ROOM:
        grant(player, "stone", 4)
    elif material == CellKind.CLAY_ROOM:
        grant(player, "clay", 3)
    else:
        grant(player, "wood", 2)


def A015_after_space(game, player, space_id: str) -> None:
    if space_id not in WOOD_SPACES or player.wood < 7:
        return
    if first_legal_stable(player.farm) is None:
        return
    player.wood -= 1
    _stable_effect(game, player)
    from oyster_omelette.effects import after_stables

    after_stables(game, player, 1)


def A017_after_space(_game, player, space_id: str) -> None:
    if space_id not in ANIMAL_MARKETS:
        return
    if "A017_done" in player.flags:
        return
    if getattr(player, "take_amount", 0) < 1:
        return
    if not getattr(player, "last_housed_all", False):
        return
    player.flags.add("A017_done")
    _plow_effect(_game, player)


def A027_after_play(game, player) -> None:
    grant(player, "wood", 2)
    if _skipped(game, "A027"):
        return
    if game is None or player.clay < 1 or player.stone < 1:
        return
    wanted = getattr(game, "effect_major", "") or ""
    ovens = ("clay_oven", "stone_oven")
    if wanted in ovens and wanted in game.major_supply:
        order = (wanted,)
    else:
        order = ovens
    for oven in order:
        if oven not in game.major_supply:
            continue
        player.clay -= 1
        player.stone -= 1
        game.major_supply.remove(oven)
        player.majors.append(oven)
        from oyster_omelette.effects import after_improvement
        from oyster_omelette.majors import after_taken_major

        player.just_major = oven
        after_improvement(game, player)
        player.just_major = ""
        bake = getattr(game, "effect_bake_grain", None)
        after_taken_major(player, oven, game, bake_grain=bake)
        return


def A034_after_fence(game, player, _cells) -> None:
    from oyster_omelette.pastures import MAX_FENCES

    if player.wood < 1 or player.farm.fences.used() >= MAX_FENCES:
        return
    if _skipped(game, "A034"):
        return
    player.wood -= 1
    player.farm.fences.spent += 1
    grant(player, "food", 2)
    player.bonus_points += 1


def A036_after_play(game, player) -> None:
    if _skipped(game, "A036"):
        return
    from oyster_omelette.harvest import HARVEST_ROUNDS

    done = 0
    if game is not None:
        done = sum(1 for round_no in HARVEST_ROUNDS if round_no <= game.last_harvest_round)
    pay = min(done, player.food)
    if pay <= 0:
        return
    player.food -= pay
    player.bonus_points += pay


def A048_after_gain(game, player, resource: str, _amount: int) -> None:
    if resource != "wood":
        return
    if player.wood >= 7:
        player.wood -= 1
        grant(player, "food", 3)
    elif player.wood >= 5 and not _skipped(game, "A048"):
        player.wood -= 1
        grant(player, "food", 3)


def A054_after_play(_game, player) -> None:
    grant(player, "food", 5)


def A054_after_return_home(game, player) -> None:
    from oyster_omelette.harvest import is_harvest_round

    if game is None or is_harvest_round(game.round):
        return
    if player.food >= 1:
        player.food -= 1
    else:
        player.begging += 1


def A059_after_harvest_crops(game, player) -> None:
    if getattr(player, "harvested_veg", 0) < 1:
        return
    if player.vegetable >= 4:
        player.vegetable -= 1
        grant(player, "food", 6)
    elif player.vegetable >= 3 and not _skipped(game, "A059"):
        player.vegetable -= 1
        grant(player, "food", 6)


def A061_after_harvest_crops(_game, player) -> None:
    from oyster_omelette.majors import owns

    if player.grain < 1:
        return
    food = 0
    if "clay_oven" in player.majors:
        food = 5
    elif "stone_oven" in player.majors:
        food = 4
    elif owns(player, "hearth"):
        food = 3
    elif owns(player, "fireplace") or player.has_fireplace or "A060" in player.minors_played:
        food = 2
    if food <= 0:
        return
    player.grain -= 1
    grant(player, "food", food)


def A062_after_harvest_feed(_game, player) -> None:
    used = min(3, player.grain)
    if used < 1:
        return
    player.grain -= used
    grant(player, "food", 3)
    player.bonus_points += used - 1


def A070_after_return_home(game, player) -> None:
    from oyster_omelette.harvest import is_harvest_round

    if game is None or is_harvest_round(game.round):
        return
    for row in player.farm.cells:
        for cell in row:
            if cell.crop != "vegetable" or cell.crop_count <= 0:
                continue
            cell.crop_count -= 1
            if cell.crop_count == 0:
                cell.crop = None
            grant(player, "vegetable", 1)
            return


def A072_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"western_quarry", "eastern_quarry"}:
        return
    for row in player.farm.cells:
        for cell in row:
            if cell.kind == CellKind.FIELD and cell.crop and cell.crop_count > 0:
                cell.crop_count += 1


def A073_after_used(game, player, _count: int) -> None:
    from oyster_omelette.effects import after_sow, before_sow
    from oyster_omelette.farmyard import sow_fields

    before_sow(game, player, "")
    before = {"grain": player.grain, "vegetable": player.vegetable}
    sow_fields(player, None)
    planted = {
        "grain": before["grain"] - player.grain,
        "vegetable": before["vegetable"] - player.vegetable,
    }
    after_sow(game, player, planted)


def A077_after_play(_game, player) -> None:
    grant(player, "clay", 1)


def A077_after_any(_game, holder, _actor, space_id: str) -> None:
    if space_id == "wild_boar":
        grant(holder, "clay", 2)


def A093_after_rooms(_game, player, _count: int) -> None:
    from oyster_omelette.effects import family_room_capacity

    if player.wood < 1 or player.grain < 1:
        return
    if player.family_size() >= 5:
        return
    if family_room_capacity(player) <= player.family_size():
        return
    player.wood -= 1
    player.grain -= 1
    player.family_members += 1
    player.newborns_this_round += 1


def A095_after_space(game, player, space_id: str) -> None:
    if space_id != "fishing" or getattr(player, "take_amount", 99) > 2:
        return
    from oyster_omelette.cards import can_play_minor, play_minor
    from oyster_omelette.majors import (
        after_taken_major,
        can_take_major,
        choose_major,
        take_major,
    )
    from oyster_omelette.picks import first_playable_minor

    supply = game.major_supply if game is not None else []
    major = getattr(game, "effect_major", "") or "" if game is not None else ""
    minor = getattr(game, "effect_minor", "") or "" if game is not None else ""
    if major and can_take_major(player, supply, major):
        take_major(player, supply, major, game)
        after_taken_major(player, major, game)
        return
    if minor and can_play_minor(player, minor, game):
        play_minor(player, minor, game)
        return
    auto_major = choose_major(player, supply)
    if auto_major:
        take_major(player, supply, auto_major, game)
        after_taken_major(player, auto_major, game)
        return
    auto_minor = first_playable_minor(player, game)
    if auto_minor:
        play_minor(player, auto_minor, game)


def A096_wood_and_minor(game, player) -> None:
    grant(player, "wood", 1)
    _play_free_minor(game, player)


def A096_after_play(game, player) -> None:
    A096_wood_and_minor(game, player)


def A096_after_round_start(game, player) -> None:
    if game is not None and getattr(game, "stone_space_appeared", False):
        A096_wood_and_minor(game, player)


def A097_replace_bake(game, player) -> bool:
    return _play_free_occupation(game, player)


def _accum_people_returning(game, player) -> int:
    index = game.players.index(player)
    total = 0
    for space in game.board.spaces.values():
        if space.resource is None:
            continue
        if space.occupant == index:
            total += 1
        if getattr(space, "shared_occupant", None) == index:
            total += 1
    return total


def A100_before_return_home(game, player) -> None:
    if game is None or player.food < 1:
        return
    if _accum_people_returning(game, player) < 3:
        return
    player.food -= 1
    player.bonus_points += 1


def A131_after_improvement(game, player) -> None:
    if getattr(player, "just_major", "") not in {"joinery", "pottery", "basketmaker"}:
        return
    for _ in range(2):
        if not _play_free_occupation(game, player):
            return


def A137_after_space(game, player, space_id: str) -> None:
    if game is None:
        return
    other_id = {"sheep": "reed_bank", "reed_bank": "sheep"}.get(space_id)
    if other_id is None:
        return
    other = game.space(other_id)
    if other is None or other.accumulated < 1:
        return
    other.accumulated -= 1
    resource = "reed" if other_id == "reed_bank" else "sheep"
    grant(player, resource, 1)


def A140_after_space(game, player, space_id: str) -> None:
    if game is None:
        return
    others = {
        "clay_pit": ("hollow_3p", "hollow_4p"),
        "hollow_3p": ("clay_pit",),
        "hollow_4p": ("clay_pit",),
    }.get(space_id)
    if others is None:
        return
    clay = 0
    for sid in others:
        space = game.space(sid)
        if space is not None:
            clay += space.accumulated
    grant(player, "food", clay)


def A142_after_any(_game, holder, actor, space_id: str) -> None:
    if space_id != "reed_bank":
        return
    if getattr(actor, "take_amount", 0) < 2:
        return
    grant(holder, "grain", 1)


def A149_after_space(game, player, space_id: str) -> None:
    if space_id != "traveling_players":
        return
    from oyster_omelette.effects import (
        after_rooms_built,
        can_afford_room_with,
        pay_for_room_with,
    )
    from oyster_omelette.farmyard import (
        build_one_room,
        can_place_room,
        first_legal_room,
        place_room,
    )

    cell = getattr(game, "effect_build_cell", None) if game is not None else None
    rooms = 0
    if cell is not None:
        if can_place_room(player.farm, *cell) and can_afford_room_with(player, reed_discount=1):
            pay_for_room_with(player, reed_discount=1)
            place_room(player.farm, *cell)
            rooms = 1
    else:
        while can_afford_room_with(player, reed_discount=1) and first_legal_room(player.farm) is not None:
            pay_for_room_with(player, reed_discount=1)
            build_one_room(player.farm)
            rooms += 1
    if rooms:
        after_rooms_built(game, player, rooms)


def _lessons_used(game) -> bool:
    for sid in ("lessons", "lessons_3p", "lessons_4p"):
        space = game.space(sid)
        if space is not None and space.occupant is not None:
            return True
    return False


def A152_before_return_home(game, player) -> None:
    if game is None or _lessons_used(game):
        return
    if player.food < 1 or not player.occupations_hand:
        return
    player.food -= 1
    _play_free_occupation(game, player)


def A158_after_any(_game, holder, actor, space_id: str) -> None:
    if space_id != "traveling_players" or holder is actor:
        return
    if holder.grain >= 1:
        holder.grain -= 1
        grant(holder, "food", 4)
    elif holder.sheep >= 1:
        holder.sheep -= 1
        grant(holder, "food", 5)
    elif holder.vegetable >= 1:
        holder.vegetable -= 1
        grant(holder, "food", 7)


def A161_after_space(_game, player, space_id: str) -> None:
    kind = ACCUM_KIND.get(space_id)
    if not kind:
        return
    seen = player.accum_types_this_phase
    if kind in seen:
        grant(player, "vegetable", 1)
    seen.add(kind)


def A164_after_space(game, player, space_id: str) -> None:
    if space_id not in WOOD_SPACES or player.wood < 1 or game is None:
        return
    player.wood -= 1
    grant(player, "sheep", 1)
    space = game.space(space_id)
    if space is not None:
        space.accumulated += 1


def A166_before_harvest(_game, player) -> None:
    from oyster_omelette.pastures import pasture_count

    cost = max(0, 4 - pasture_count(player.farm))
    if player.food < cost:
        return
    player.food -= cost
    grant(player, "cattle", 1)


def A167_after_space(_game, player, _space_id: str) -> None:
    if getattr(player, "built_rooms_this_action", 0) < 1:
        return
    if getattr(player, "built_stables_this_action", 0) < 1:
        return
    material = player.farm.house_material()
    if material == CellKind.STONE_ROOM:
        grant(player, "cattle", 1)
    elif material == CellKind.CLAY_ROOM:
        grant(player, "wild_boar", 1)
    else:
        grant(player, "sheep", 1)


# --- Artifex 難度 6 ---


def _reeve_wood(game) -> int:
    left = remaining_rounds(game)
    if left >= 9:
        return 4
    if left >= 6:
        return 3
    if left >= 3:
        return 2
    if left >= 1:
        return 1
    return 0


def A018_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"farmland", "plow_and_or_sow"}:
        return
    if "A018_done" in player.flags:
        return
    if getattr(player, "placed_this_round", 0) != 1:
        return
    player.flags.add("A018_done")
    for _ in range(2):
        _plow_effect(_game, player)


def A021_after_rooms(_game, player, count: int) -> None:
    rooms_before = player.farm.room_count() - count
    if rooms_before <= player.family_size():
        return
    if player.family_size() >= 5:
        return
    player.family_members += 1
    player.newborns_this_round += 1
    grant(player, "food", 1)


def costs_at_least_one_stone(card_id: str) -> bool:
    from oyster_omelette.cards import CARDS
    from oyster_omelette.majors import COSTS

    if card_id in COSTS:
        return COSTS[card_id].get("stone", 0) >= 1
    card = CARDS.get(card_id)
    if card is None:
        return False
    return any(resource == "stone" and amount >= 1 for resource, amount in card.cost)


def A023_after_space(game, player, space_id: str) -> None:
    if space_id not in {"western_quarry", "eastern_quarry"} or game is None:
        return
    from oyster_omelette.cards import can_play_minor, play_minor
    from oyster_omelette.majors import (
        COSTS,
        PREFERENCE,
        after_taken_major,
        can_take_major,
        take_major,
    )

    major = getattr(game, "effect_major", "") or ""
    minor = getattr(game, "effect_minor", "") or ""
    if (
        major
        and costs_at_least_one_stone(major)
        and can_take_major(player, game.major_supply, major)
    ):
        take_major(player, game.major_supply, major, game)
        after_taken_major(player, major, game)
        return
    if minor and costs_at_least_one_stone(minor) and can_play_minor(player, minor, game):
        play_minor(player, minor, game)
        return
    for major_id in PREFERENCE:
        if "stone" not in COSTS.get(major_id, {}):
            continue
        if can_take_major(player, game.major_supply, major_id):
            take_major(player, game.major_supply, major_id, game)
            after_taken_major(player, major_id, game)
            return


def A029_after_return_home(game, player) -> None:
    if player.grain < 1:
        return
    player.grain -= 1
    player.bonus_points += 1
    if game is None:
        return
    for other in game.players:
        if other is not player:
            grant(other, "food", 1)


def A035_before_return_home(game, player) -> None:
    if game is None:
        return
    fishing = game.space("fishing")
    if fishing is None or fishing.occupant != game.players.index(player):
        return
    player.bonus_points += 2 * player.newborns_this_round


def A039_after_play(game, player) -> None:
    if game is None:
        return
    game.board.add_space("A039")
    game.chapel_owner = game.players.index(player)


def A039_use(game, player) -> None:
    owner_index = getattr(game, "chapel_owner", None) if game is not None else None
    if owner_index is not None and game.players[owner_index] is not player:
        if player.grain < 1:
            return
        player.grain -= 1
        grant(game.players[owner_index], "grain", 1)
    player.bonus_points += 3


def A040_after_play(_game, player) -> None:
    from oyster_omelette.scoring import unused_cells

    player.tokens["A040"] = unused_cells(player)


def A040_after_cells(game, player, cells: set[tuple[int, int]]) -> None:
    marked = player.tokens.get("A040")
    if not marked:
        return
    for spot in cells:
        if spot not in marked:
            continue
        marked.discard(spot)
        grant(player, "clay", 1)
        if _skipped(game, "A040"):
            continue
        if player.clay >= 1:
            player.clay -= 1
            grant(player, "food", 2)


def A058_after_return_home(game, player) -> None:
    if game is None or game.round not in {8, 10, 12}:
        return
    for row in player.farm.cells:
        for cell in row:
            if cell.crop != "vegetable" or cell.crop_count <= 0:
                continue
            cell.crop_count -= 1
            if cell.crop_count == 0:
                cell.crop = None
            grant(player, "food", 3)
            player.bonus_points += 1
            return


def A081_after_space(_game, player, space_id: str) -> None:
    stored = {
        "clay_pit": "wood",
        "hollow_3p": "wood",
        "hollow_4p": "wood",
        "reed_bank": "clay",
        "western_quarry": "reed",
        "eastern_quarry": "reed",
    }.get(space_id)
    if stored is None:
        return
    bag = player.goods_piles.setdefault("A081", {})
    bag[stored] = bag.get(stored, 0) + 1


def A081_after_round_start(game, player) -> None:
    if game is None or game.round not in {7, 11, 14}:
        return
    bag = player.goods_piles.pop("A081", {})
    for resource, amount in bag.items():
        grant(player, resource, amount)


def A082_after_space(game, player, _space_id: str) -> None:
    if game is None:
        return
    wanted = getattr(game, "effect_space", "") or ""
    order = list(BUILDING_ACCUM)
    if wanted in BUILDING_ACCUM:
        order = [wanted, *[sid for sid in order if sid != wanted]]
    for space_id in order:
        space = game.space(space_id)
        if space is None or space.accumulated < 4 or space.resource is None:
            continue
        if wanted and space_id != wanted:
            continue
        space.accumulated -= 1
        grant(player, space.resource, 1)
        return


def A113_after_space(_game, player, space_id: str) -> None:
    if space_id not in {"lessons", "lessons_3p", "lessons_4p"}:
        return
    for row in player.farm.cells:
        for cell in row:
            if cell.kind == CellKind.FIELD and cell.crop == "grain" and cell.crop_count >= 3:
                cell.under_veg += 1


def A128_after_any(game, holder, actor, space_id: str) -> None:
    if space_id != "reed_bank" or holder is actor:
        return
    from oyster_omelette.effects import (
        after_rooms_built,
        can_afford_room_with,
        pay_for_room_with,
    )
    from oyster_omelette.farmyard import can_place_room, first_legal_room, place_room

    material = holder.farm.house_material()
    if material == CellKind.CLAY_ROOM:
        clay_discount, stone_discount = 1, 0
    elif material == CellKind.STONE_ROOM:
        clay_discount, stone_discount = 0, 2
    else:
        clay_discount, stone_discount = 0, 0
    cell = getattr(game, "effect_build_cell", None) if game is not None else None
    spot = (
        cell
        if cell is not None and can_place_room(holder.farm, *cell)
        else first_legal_room(holder.farm)
    )
    if spot is not None and can_afford_room_with(
        holder, room_clay_discount=clay_discount, room_stone_discount=stone_discount
    ):
        pay_for_room_with(
            holder, room_clay_discount=clay_discount, room_stone_discount=stone_discount
        )
        place_room(holder.farm, *spot)
        after_rooms_built(game, holder, 1)


def A132_before_other_sow(_game, holder, actor, _space_id: str) -> None:
    if holder.grain < 1:
        return
    holder.grain -= 1
    grant(actor, "grain", 1)
    holder.bonus_points += 1


def A135_after_play(game, player) -> None:
    grant(player, "wood", _reeve_wood(game))


def A135_shared_score(player) -> int:
    n = min(player.sheep, player.wild_boar, player.cattle)
    if n >= 4:
        return 5
    if n >= 3:
        return 3
    if n >= 2:
        return 1
    return 0


def A136_after_play(game, player) -> None:
    grant(player, "wood", _reeve_wood(game))


def A136_shared_score(player) -> int:
    n = min(player.wood, player.clay, player.reed, player.stone)
    if n >= 3:
        return 5
    if n >= 2:
        return 3
    if n >= 1:
        return 1
    return 0


def A144_after_play(_game, player) -> None:
    player.goods_piles["A144"] = {"reed": 3, "clay": 4}


def A144_try(game, holder, actor) -> None:
    pile = holder.goods_piles.get("A144")
    if not pile:
        return
    from oyster_omelette.pastures import pasture_count

    if pile.get("reed") and pasture_count(actor.farm) >= 3:
        grant(actor, "reed", pile["reed"])
        pile["reed"] = 0
    if pile.get("clay") and actor.farm.field_count() >= 5:
        grant(actor, "clay", pile["clay"])
        pile["clay"] = 0


def A144_after_fence(game, holder, actor, _cells) -> None:
    A144_try(game, holder, actor)


def A144_after_plow(game, holder, actor) -> None:
    A144_try(game, holder, actor)


def A150_after_any(game, holder, actor, space_id: str) -> None:
    if space_id != "traveling_players" or holder is actor:
        return
    from oyster_omelette.actions import _do_fence, enclose_one_paid_pasture
    from oyster_omelette.effects import (
        after_rooms_built,
        can_afford_room,
        fence_discount,
        pay_for_room,
    )
    from oyster_omelette.farmyard import (
        build_one_room,
        can_place_room,
        can_place_stable,
        first_legal_room,
        first_legal_stable,
        place_room,
    )

    kind = getattr(game, "effect_build", "") or "" if game is not None else ""
    cell = getattr(game, "effect_build_cell", None) if game is not None else None
    if kind == "rooms":
        spot = (
            cell
            if cell is not None and can_place_room(holder.farm, *cell)
            else first_legal_room(holder.farm)
        )
        if spot is not None and can_afford_room(holder):
            pay_for_room(holder)
            place_room(holder.farm, *spot)
            after_rooms_built(game, holder, 1)
        return
    if kind == "stables":
        spot = (
            cell
            if cell is not None and can_place_stable(holder.farm, *cell)
            else first_legal_stable(holder.farm)
        )
        if spot is not None and holder.wood >= 2:
            holder.wood -= 2
            holder.farm.cell(spot[0], spot[1]).stable = True
        return
    if kind == "fences":
        if cell is not None:
            _do_fence(holder, target=cell, continue_fence=False, game=game)
            return
        enclose_one_paid_pasture(holder, game, fence_discount(holder))
        return
    if can_afford_room(holder) and first_legal_room(holder.farm) is not None:
        pay_for_room(holder)
        build_one_room(holder.farm)
        after_rooms_built(game, holder, 1)
        return
    if holder.wood >= 2 and first_legal_stable(holder.farm) is not None:
        holder.wood -= 2
        spot = first_legal_stable(holder.farm)
        holder.farm.cell(spot[0], spot[1]).stable = True
        return
    enclose_one_paid_pasture(holder, game, fence_discount(holder))


def A151_before_return_home(game, player) -> None:
    if game is None:
        return
    early = game.board.revealed_round_cards[:4]
    empty = []
    for space_id in early:
        space = game.space(space_id)
        if space is not None and space.occupant is None:
            empty.append(space)
    if len(empty) != 1:
        return
    from oyster_omelette.actions import resolve_space
    from oyster_omelette.picks import CardPicks

    space = empty[0]
    picks = getattr(game, "space_plan", None)
    major = getattr(game, "effect_major", "") or ""
    minor = getattr(game, "effect_minor", "") or ""
    occupations = list(getattr(game, "effect_occupations", None) or [])
    cell = getattr(game, "effect_build_cell", None)
    if picks is None and (major or minor):
        picks = CardPicks(major=major, minor=minor)
    elif picks is None and occupations:
        picks = CardPicks(occupation=occupations[0])
    resolve_space(game, player, space, target=cell, picks=picks)


def A154_after_any(_game, holder, actor, space_id: str) -> None:
    if space_id not in {"fishing", "traveling_players"} or holder is actor:
        return
    if holder.grain < 1:
        return
    holder.grain -= 1
    grant(actor, "grain", 1)
    holder.bonus_points += 1


def A156_after_any(_game, holder, actor, space_id: str) -> None:
    resource = {
        "reed_bank": "reed",
        "western_quarry": "stone",
        "eastern_quarry": "stone",
        "sheep": "sheep",
        "wild_boar": "wild_boar",
    }.get(space_id)
    if resource is None or holder is actor or holder.food < 1:
        return
    holder.food -= 1
    grant(actor, "food", 1)
    grant(holder, resource, 1)


def A159_after_any(_game, holder, actor, space_id: str) -> None:
    if holder is actor or holder.wood < 1:
        return
    if space_id == "fishing":
        holder.wood -= 1
        grant(holder, "food", 2)
    elif space_id == "reed_bank":
        holder.wood -= 1
        grant(holder, "food", 3)


# --- Artifex 難度 7 ---


def A010_after_play(_game, player) -> None:
    player.cannot_renovate = True


def A010_family(_player) -> int:
    return 1


def A011_after_play(_game, player) -> None:
    grant(player, "wild_boar", 1)


def A011_kind(player, kind: str) -> int:
    if kind != "wild_boar":
        return 0
    from oyster_omelette.farmyard import empty_fields

    return len(empty_fields(player.farm))


def A022_after_play(game, player) -> None:
    from oyster_omelette.pastures import MAX_FENCES

    if game is None:
        return
    leftover = MAX_FENCES - player.farm.fences.used()
    target = game.round + leftover
    if 1 <= target <= 14:
        schedule(player, target, "worker", 1)


def A025_reenter(player, space) -> bool:
    game = getattr(player, "_game", None)
    return game is not None and space.id == getattr(game, "first_non_accum", "")


def A028_share(_player, space) -> bool:
    return space.id in {"lessons", "lessons_3p", "lessons_4p"}


def A028_pay(player, cost: int, pay: bool = True) -> bool:
    if player.food >= cost:
        return False
    if player.wood < cost:
        return False
    if pay:
        player.wood -= cost
    return True


def A084_after_return_home(game, player) -> None:
    from oyster_omelette.harvest import breed_player, is_harvest_round

    if game is None or is_harvest_round(game.round):
        return
    paid = False
    if player.grain >= 1:
        player.grain -= 1
        paid = True
    else:
        for row in player.farm.cells:
            for cell in row:
                if cell.crop != "grain" or cell.crop_count <= 0:
                    continue
                cell.crop_count -= 1
                if cell.crop_count == 0:
                    cell.crop = None
                paid = True
                break
            if paid:
                break
    if paid:
        breed_player(player)


def A085_family(player) -> int:
    from oyster_omelette.pastures import pasture_cells

    fenced = pasture_cells(player.farm)
    rooms = []
    fields = set()
    for row in range(player.farm.rows):
        for col in range(player.farm.cols):
            cell = player.farm.cell(row, col)
            if cell.kind in {CellKind.CLAY_ROOM, CellKind.STONE_ROOM}:
                rooms.append((row, col))
            if cell.kind == CellKind.FIELD:
                fields.add((row, col))
    for row, col in rooms:
        neighbors = {(row - 1, col), (row + 1, col), (row, col - 1), (row, col + 1)}
        if neighbors & fields and neighbors & fenced:
            return 1
    return 0


def A094_after_space(game, player, space_id: str) -> None:
    if space_id in {"sow_and_or_bake", "plow_and_or_sow"}:
        plan = getattr(game, "space_plan", None) if game is not None else None
        if plan is not None and plan.sow is False:
            player.flags.add("A094_place")
            player.unplaced_workers += 1
            return
    player.flags.discard("A094_place")


def A094_keep_turn(_game, player, _space_id: str) -> bool:
    return "A094_place" in player.flags


def A094_share(player, _space) -> bool:
    return "A094_place" in player.flags


def A127_family(player) -> int:
    game = getattr(player, "_game", None)
    if game is None:
        return 1
    if game.round > 9:
        return 0
    if game.round == 9 and not game.work_phase:
        return 0
    return 1


def A127_before_return_home(game, player) -> None:
    if game is None or game.round != 9:
        return
    player.occupations_played = [cid for cid in player.occupations_played if cid != "A127"]
    if player.family_size() > player.farm.room_count():
        player.family_members = player.farm.room_count()


def A148_kind(player, kind: str) -> int:
    if kind != "sheep":
        return 0
    from oyster_omelette.harvest import HARVEST_ROUNDS

    game = getattr(player, "_game", None)
    last = getattr(game, "last_harvest_round", 0) if game is not None else 0
    return sum(1 for round_no in HARVEST_ROUNDS if round_no <= last)


def A162_after_any(game, holder, _actor, _space_id: str) -> None:
    if game is None:
        return
    forest = game.space("forest")
    clay = game.space("clay_pit")
    if forest is None or clay is None:
        return
    if forest.occupant is None or clay.occupant is None:
        return
    if game.space("A162") is None:
        game.board.add_space("A162")


def A162_use(_game, player) -> None:
    grant(player, "clay", 2)
    grant(player, "wood", 3)


def A129_after_space(game, player, space_id: str) -> None:
    other_id = {"farm_expansion": "grain_seeds", "grain_seeds": "farm_expansion"}.get(space_id)
    if other_id is None or game is None or "A129_combo" in player.flags:
        return
    other = game.space(other_id)
    if other is None:
        return
    from oyster_omelette.actions import cannot_use, resolve_space

    if cannot_use(player, other, game):
        return
    player.flags.add("A129_combo")
    try:
        resolve_space(game, player, other)
    finally:
        player.flags.discard("A129_combo")


def A130_reenter(player, space) -> bool:
    if "A130_used" in player.flags:
        return False
    if getattr(player, "placed_this_round", 0) < 2:
        return False
    return space.id == getattr(player, "second_space_this_round", "")


def A130_after_space(_game, player, space_id: str) -> None:
    if space_id != getattr(player, "second_space_this_round", ""):
        return
    if getattr(player, "placed_this_round", 0) >= 3:
        player.flags.add("A130_used")
