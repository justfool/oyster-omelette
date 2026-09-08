"""收成：收田、餵食、繁殖。餵食可傳方案；不傳就用自動代打。"""

from dataclasses import dataclass

from oyster_omelette.game_log import (
    RESOURCE_NAMES,
    animal_cell_gains,
    describe_animal_gains,
    describe_goods,
    farm_animal_map,
    record_log,
)

HARVEST_ROUNDS = (4, 7, 9, 11, 13, 14)
ANIMAL_KINDS = ("sheep", "wild_boar", "cattle")


@dataclass
class FeedPlan:
    """餵食用掉的數量。None 表示這項跟自動預設。0 表示不換。"""

    food: int | None = None
    grain: int | None = None
    vegetable: int | None = None
    sheep: int | None = None
    wild_boar: int | None = None
    cattle: int | None = None


def is_harvest_round(round_number: int) -> bool:
    return round_number in HARVEST_ROUNDS


def normal_harvest_error(game) -> str:
    """正常流程才擋。Game.harvest 維持寬鬆給情境與既有規格。"""
    if game.work_phase:
        return "not_work_phase"
    if game.harvested:
        return "already_harvested"
    if not is_harvest_round(game.round):
        return "not_harvest_round"
    return ""


def normal_prepare_error(game) -> str:
    """正常流程才擋。Game.prepare_round 維持寬鬆給情境與既有規格。"""
    if game.work_phase:
        return "not_work_phase"
    if game.round >= 14:
        return "game_over"
    if is_harvest_round(game.round) and not game.harvested:
        return "need_harvest"
    return ""


def take_crops(player) -> None:
    veg_before = player.vegetable
    for row in player.farm.cells:
        for cell in row:
            if cell.crop_count <= 0 or cell.crop is None:
                continue
            if cell.crop == "grain":
                player.grain += 1
            elif cell.crop == "vegetable":
                player.vegetable += 1
            cell.crop_count -= 1
            if cell.crop_count == 0:
                cell.crop = None
    for field in getattr(player, "card_fields", []):
        if field.get("crop_count", 0) <= 0 or not field.get("crop"):
            continue
        crop = field["crop"]
        if crop == "grain":
            player.grain += 1
        elif crop == "vegetable":
            player.vegetable += 1
        field["crop_count"] -= 1
        if field["crop_count"] == 0:
            field["crop"] = None
    player.harvested_veg = player.vegetable - veg_before


def food_need(player) -> int:
    newborns = max(0, min(player.newborns_this_round, player.family_size()))
    adults = player.family_size() - newborns
    adult_cost = getattr(player, "food_per_adult", 2)
    return adults * adult_cost + newborns


def default_feed_plan(player) -> FeedPlan:
    """現在的代打：食物→小麥(1)→蔬菜→羊→豬→牛。"""
    from oyster_omelette.majors import can_cook, cook_table

    need = food_need(player)
    food = min(player.food, need)
    need -= food
    grain = min(player.grain, need)
    need -= grain
    veg_food = cook_table(player)["vegetable"] if can_cook(player) else 1
    vegetable = 0
    while need > 0 and vegetable < player.vegetable:
        vegetable += 1
        need = max(0, need - veg_food)
    sheep = wild_boar = cattle = 0
    if can_cook(player):
        table = cook_table(player)
        counts = {"sheep": 0, "wild_boar": 0, "cattle": 0}
        for kind in ("sheep", "wild_boar", "cattle"):
            while need > 0 and counts[kind] < getattr(player, kind):
                counts[kind] += 1
                need = max(0, need - table[kind])
        sheep, wild_boar, cattle = counts["sheep"], counts["wild_boar"], counts["cattle"]
    return FeedPlan(
        food=food,
        grain=grain,
        vegetable=vegetable,
        sheep=sheep,
        wild_boar=wild_boar,
        cattle=cattle,
    )


def _merge_feed_plan(player, plan: FeedPlan) -> FeedPlan:
    auto = default_feed_plan(player)
    return FeedPlan(
        food=auto.food if plan.food is None else plan.food,
        grain=auto.grain if plan.grain is None else plan.grain,
        vegetable=auto.vegetable if plan.vegetable is None else plan.vegetable,
        sheep=auto.sheep if plan.sheep is None else plan.sheep,
        wild_boar=auto.wild_boar if plan.wild_boar is None else plan.wild_boar,
        cattle=auto.cattle if plan.cattle is None else plan.cattle,
    )


def apply_feed(player, plan: FeedPlan) -> None:
    from oyster_omelette.majors import can_cook, cook_table

    need = food_need(player)
    food = min(max(0, plan.food or 0), player.food)
    player.food -= food
    need = max(0, need - food)
    grain = min(max(0, plan.grain or 0), player.grain)
    player.grain -= grain
    need = max(0, need - grain)
    veg_food = cook_table(player)["vegetable"] if can_cook(player) else 1
    vegetable = min(max(0, plan.vegetable or 0), player.vegetable)
    player.vegetable -= vegetable
    need = max(0, need - vegetable * veg_food)
    if can_cook(player):
        table = cook_table(player)
        for kind in ("sheep", "wild_boar", "cattle"):
            spend = min(max(0, getattr(plan, kind) or 0), getattr(player, kind))
            setattr(player, kind, getattr(player, kind) - spend)
            need = max(0, need - spend * table[kind])
    player.begging += need
    from oyster_omelette.animals import sync_animals

    sync_animals(player)


def feed_player(player, plan: FeedPlan | None = None) -> None:
    resolved = default_feed_plan(player) if plan is None else _merge_feed_plan(player, plan)
    apply_feed(player, resolved)


def breed_player(player, prefer: str | None = None) -> None:
    from oyster_omelette.animals import remaining_for, sync_animals

    kinds = ["sheep", "wild_boar", "cattle"]
    if prefer in kinds:
        kinds.remove(prefer)
        kinds.insert(0, prefer)
    for kind in kinds:
        if getattr(player, kind) < 2:
            continue
        if remaining_for(player, kind) <= 0:
            continue
        setattr(player, kind, getattr(player, kind) + 1)
    sync_animals(player)


def harvest(
    game,
    feed_plans: dict[int, FeedPlan] | None = None,
    craft_plans: dict | None = None,
    breed_prefers: dict | None = None,
) -> None:
    from oyster_omelette.effects import (
        after_harvest_crops,
        after_harvest_feed_option,
        after_harvest_fields,
        before_harvest,
    )
    from oyster_omelette.majors import convert_crafts

    plans = feed_plans or {}
    crafts = craft_plans or {}
    prefers = breed_prefers or {}
    record_log(game, -1, "—— 收成 ——")
    before_harvest(game)
    for index, player in enumerate(game.players):
        if game.skip_plans:
            game.skip_cards = set(game.skip_plans.get(index, ()))
        player._game = game
        crops_before = {"grain": player.grain, "vegetable": player.vegetable}
        after_harvest_fields(game, player)
        take_crops(player)
        crops_gained = {
            "grain": player.grain - crops_before["grain"],
            "vegetable": player.vegetable - crops_before["vegetable"],
        }
        if any(gained > 0 for gained in crops_gained.values()):
            record_log(game, index, f"收田：{describe_goods(crops_gained)}")
        after_harvest_crops(game, player)
        craft_before = {
            "wood": player.wood,
            "clay": player.clay,
            "reed": player.reed,
            "food": player.food,
        }
        convert_crafts(player, crafts.get(index))
        craft_paid = {
            "wood": craft_before["wood"] - player.wood,
            "clay": craft_before["clay"] - player.clay,
            "reed": craft_before["reed"] - player.reed,
        }
        craft_food = player.food - craft_before["food"]
        paid_text = describe_goods(craft_paid)
        if paid_text and craft_food > 0:
            record_log(game, index, f"工坊：{paid_text} → 食物×{craft_food}")
        after_harvest_feed_option(game, player)
        begging_before = player.begging
        fed_before = {"food": player.food, **{kind: getattr(player, kind) for kind in ANIMAL_KINDS}}
        feed_player(player, plans.get(index))
        used = {
            "food": fed_before["food"] - player.food,
            "grain": crops_before["grain"] + crops_gained["grain"] - player.grain,
            "vegetable": crops_before["vegetable"] + crops_gained["vegetable"] - player.vegetable,
            **{kind: fed_before[kind] - getattr(player, kind) for kind in ANIMAL_KINDS},
        }
        if any(amount > 0 for amount in used.values()):
            record_log(game, index, f"餵食：{describe_goods(used)}")
        # 繁殖要比餵食後的數量；拿餵食前淨差會把煮掉再生回當成沒生。
        animals_before = {kind: getattr(player, kind) for kind in ANIMAL_KINDS}
        cells_before = farm_animal_map(player.farm)
        breed_player(player, prefers.get(index))
        loc = describe_animal_gains(animal_cell_gains(cells_before, farm_animal_map(player.farm)))
        bred = [
            f"{RESOURCE_NAMES[kind]}+1"
            for kind in ANIMAL_KINDS
            if getattr(player, kind) - animals_before[kind] > 0
        ]
        if bred:
            extra = f"（{loc}）" if loc else ""
            record_log(game, index, f"繁殖：{'、'.join(bred)}{extra}")
        from oyster_omelette.effects import after_animals, after_harvest_end

        after_animals(player)
        after_harvest_end(game, player)
        short = player.begging - begging_before
        if short:
            record_log(game, index, f"餵不起，乞討 {short}")
