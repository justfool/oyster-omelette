"""行動格立刻結算。還沒做完的格子只佔格、不改農場。"""

from oyster_omelette.animals import house_animals
from oyster_omelette.card_effects import note_gained_building
from oyster_omelette.cards import (
    lessons_food_cost,
    play_minor,
    play_occupation,
)
from oyster_omelette.effects import (
    after_fence,
    after_plow,
    after_renovate,
    after_rooms_built,
    after_sow,
    after_space,
    after_stables,
    before_sow,
    before_space,
    bonus_on_take,
    can_afford_renovate,
    can_afford_room,
    can_skip_to_stone,
    family_room_capacity,
    fence_currency,
    fence_discount,
    pay_fence_cost,
    pay_for_renovate,
    pay_for_room,
)
from oyster_omelette.farmyard import (
    CellKind,
    build_one_room,
    build_one_stable,
    can_place_field,
    can_place_room,
    can_place_stable,
    empty_fields,
    first_legal_field,
    first_legal_room,
    first_legal_stable,
    place_field,
    place_room,
    plow_first_legal,
    renovate_house,
    sow_fields,
)
from oyster_omelette.game_log import describe_goods, player_index_of, record_log
from oyster_omelette.majors import (
    bake_best,
    choose_major,
    take_major,
    well_food_rounds,
)
from oyster_omelette.pastures import (
    enclose_one_pasture,
    enclose_pasture_at,
    enclose_shape,
    fence_cost_at,
    first_legal_pasture_cell,
    next_pasture_cost,
    pasture_cells,
    shape_block_reason,
    shape_cost,
)
from oyster_omelette.picks import CardPicks, ExpandPicks, PicksLike, resolve_picks


def _lessons_food_cost(player, space_id: str) -> int:
    return lessons_food_cost(player, space_id)


def add_resource(player, resource: str, amount: int) -> None:
    """只加資源、記本回合建材。bonus_on_take 只在累積格拿走時另呼，資源市場不加林務員那類加成。"""
    setattr(player, resource, getattr(player, resource) + amount)
    note_gained_building(player, resource, amount)
    from oyster_omelette.effects import after_gain

    after_gain(player, resource, amount)


def _can_build_room(player) -> bool:
    return can_afford_room(player) and first_legal_room(player.farm) is not None


def _can_sow(player) -> bool:
    from oyster_omelette.effects import extra_sow_grain

    if player.grain + extra_sow_grain(player) <= 0 and player.vegetable <= 0:
        return False
    if empty_fields(player.farm):
        return True
    for field in getattr(player, "card_fields", []):
        if field.get("crop_count", 0) == 0:
            return True
    return False


HOUSE_NAMES = {
    CellKind.WOOD_ROOM: "木屋",
    CellKind.CLAY_ROOM: "磚屋",
    CellKind.STONE_ROOM: "石屋",
}


def _stable_count(farm) -> int:
    return sum(1 for row in farm.cells for cell in row if cell.stable)


def _sow_and_log(game, player, plants: list[tuple[int, int, str]] | None, space_id: str) -> None:
    """播種成功才記，只列實際播下去的作物。"""
    before_sow(game, player, space_id)
    before = {"grain": player.grain, "vegetable": player.vegetable}
    sow_fields(player, plants)
    planted = {
        "grain": before["grain"] - player.grain,
        "vegetable": before["vegetable"] - player.vegetable,
    }
    after_sow(game, player, planted)
    if any(amount > 0 for amount in planted.values()):
        record_log(game, player_index_of(game, player), f"播種：{describe_goods(planted)}")


def _grow_family(player) -> None:
    player.family_members += 1
    player.newborns_this_round += 1


def _renovate_block_reason(player) -> str:
    if not can_afford_renovate(player):
        return "cannot_renovate"
    return ""


def _do_renovate(player, game=None) -> None:
    before = player.farm.house_material()
    if not pay_for_renovate(player):
        return
    skip = can_skip_to_stone(player)
    if before == CellKind.WOOD_ROOM and skip:
        renovate_house(player.farm)
        renovate_house(player.farm)
    else:
        renovate_house(player.farm)
    after_renovate(game, player, before)
    material = HOUSE_NAMES.get(player.farm.house_material(), "新房")
    record_log(game, player_index_of(game, player), f"翻修房屋成{material}")


def _fence_block_reason(player) -> str:
    cost = next_pasture_cost(player.farm)
    if cost is None:
        return "cannot_fence"
    if fence_currency(player) < max(0, cost - fence_discount(player)):
        return "cannot_fence"
    return ""


def _play_chosen_minor(player, game, minor: str, pay: str | None = None) -> None:
    from oyster_omelette.cards import can_play_minor

    if not minor:
        return
    if minor in player.minors_hand and can_play_minor(player, minor, game, pay):
        play_minor(player, minor, game, pay)


def _play_minor_plan(player, game, picks: CardPicks) -> None:
    from oyster_omelette.picks import first_playable_minor

    minor = first_playable_minor(player, game) if picks.minor is None else picks.minor
    _play_chosen_minor(player, game, minor, picks.minor_pay)


def _play_chosen_major_or_minor(game, player, picks: CardPicks) -> None:
    major = picks.major
    if major is None:
        major = choose_major(player, game.major_supply) or ""
    if major:
        take_major(player, game.major_supply, major, game, return_fireplace=picks.return_fireplace)
        if major in {"clay_oven", "stone_oven"}:
            bake_best(player, picks.bake_grain)
        if major == "well":
            player.well_food_left = well_food_rounds(game.round)
        return
    _play_minor_plan(player, game, picks)


def enclose_one_paid_pasture(player, game=None, discount: int = 0) -> int | None:
    """付費圍下一塊牧場。圍不了或付不起回傳 None；成功回傳這塊原價。"""
    spot = first_legal_pasture_cell(player.farm)
    cost = next_pasture_cost(player.farm)
    if cost is None:
        return None
    pay = max(0, cost - discount)
    if fence_currency(player) < pay:
        return None
    pay_fence_cost(player, pay)
    enclose_one_pasture(player.farm)
    if spot is not None:
        after_fence(game, player, {spot})
    return cost


def _do_fence(
    player,
    target: tuple[int, int] | None = None,
    cells: set[tuple[int, int]] | None = None,
    game=None,
    continue_fence: bool = True,
) -> None:
    free = fence_discount(player)
    fenced = 0
    player.last_fence_cost = 0
    player.a068_done = False
    if cells:
        cost = shape_cost(player.farm, cells)
        if cost is None:
            return
        pay = max(0, cost - free)
        pay_fence_cost(player, pay)
        player.last_fence_cost += cost or 0
        enclose_shape(player.farm, cells)
        after_fence(game, player, cells)
        fenced = len(cells)
    else:
        keep_going = continue_fence
        if target is not None:
            cost = enclose_pasture_at(player.farm, target[0], target[1])
            pay = max(0, cost - free)
            pay_fence_cost(player, pay)
            player.last_fence_cost += cost or 0
            free = max(0, free - cost)
            after_fence(game, player, {target})
            fenced += 1
            keep_going = continue_fence
        while keep_going:
            cost = enclose_one_paid_pasture(player, game, free)
            if cost is None:
                break
            player.last_fence_cost += cost
            free = max(0, free - cost)
            fenced += 1
    if fenced:
        record_log(game, player_index_of(game, player), f"圍了牧場（{fenced} 格）")


def target_error(
    player,
    space,
    target: tuple[int, int] | None,
    cells: set[tuple[int, int]] | None = None,
    picks: PicksLike | None = None,
) -> str:
    if space.id == "farm_expansion":
        plan = picks if isinstance(picks, ExpandPicks) else None
        if plan is not None and plan.stables and not plan.rooms:
            if _stable_count(player.farm) >= 4:
                return "cannot_build_room"
    if cells:
        if space.id == "farm_expansion":
            # 擴建的多格是馬廄位置：每格都得是空地且沒放過馬廄。
            for row, col in cells:
                try:
                    cell = player.farm.cell(row, col)
                except IndexError:
                    return "illegal_cell"
                if cell.kind != CellKind.EMPTY or cell.stable:
                    return "illegal_cell"
        elif space.id != "fences":
            return "illegal_cell"
        else:
            blocked = shape_block_reason(player.farm, cells)
            if blocked:
                return blocked
            cost = shape_cost(player.farm, cells) or 0
            if fence_currency(player) < max(0, cost - fence_discount(player)):
                return "cannot_fence"
            return ""
    if target is None:
        return ""
    row, col = target
    if space.id in {"farmland", "plow_and_or_sow"}:
        if not can_place_field(player.farm, row, col):
            return "illegal_cell"
    if space.id == "fences":
        cost = fence_cost_at(player.farm, row, col)
        if cost is None:
            return "illegal_cell"
        if fence_currency(player) < max(0, cost - fence_discount(player)):
            return "cannot_fence"
    if space.id == "farm_expansion":
        can_room = _can_build_room(player) and can_place_room(player.farm, row, col)
        try:
            cell = player.farm.cell(row, col)
            empty = cell.kind == CellKind.EMPTY and not cell.stable
        except IndexError:
            empty = False
        can_stable = player.wood >= 2 and empty
        if not can_room and not can_stable:
            return "illegal_cell"
        # 指定只蓋房時牧場格要整格拒絕，不能落到畜舍分支佔了工人卻沒蓋房。
        plan = picks if isinstance(picks, ExpandPicks) else None
        if plan is not None and plan.rooms and not plan.stables:
            if (row, col) in pasture_cells(player.farm):
                return "illegal_cell"
    return ""


def _build_marked_rooms(player, marks: list[tuple[int, int]]) -> None:
    """照標記順序蓋房；先蓋貼著既有房間的，新房會讓下一個標記變合法。"""
    remaining = list(marks)
    while remaining and _can_build_room(player):
        placed = False
        for index, (row, col) in enumerate(remaining):
            if can_place_room(player.farm, row, col):
                pay_for_room(player)
                place_room(player.farm, row, col)
                remaining.pop(index)
                placed = True
                break
        if not placed:
            break


def _resolve_expand_explicit(player, plan, target, cells) -> None:
    """明示方案：rooms／stables 照選的做，缺材不會偷換成另一種。"""
    room_marks = []
    if plan.rooms and not plan.stables:
        room_marks = sorted(set(cells or ()))
    if plan.rooms:
        if room_marks:
            _build_marked_rooms(player, room_marks)
        elif (
            target is not None and _can_build_room(player) and can_place_room(player.farm, *target)
        ):
            pay_for_room(player)
            place_room(player.farm, target[0], target[1])
        # 沒指定格＝連蓋到材料用完（跟其他沒指定目標的行動同慣例）。
        if not room_marks and (target is None or plan.continue_expand):
            while _can_build_room(player):
                pay_for_room(player)
                build_one_room(player.farm)
    if not plan.stables:
        return
    marks = sorted(set(cells or ()))
    if marks:
        for row, col in marks:
            if player.wood < 2:
                break
            if can_place_stable(player.farm, row, col):
                player.wood -= 2
                player.farm.cell(row, col).stable = True
        return
    if target is not None and not plan.continue_expand:
        if player.wood >= 2 and can_place_stable(player.farm, *target):
            player.wood -= 2
            player.farm.cell(target[0], target[1]).stable = True
        return
    while player.wood >= 2:
        spot = first_legal_stable(player.farm)
        if spot is None:
            break
        player.wood -= 2
        player.farm.cell(spot[0], spot[1]).stable = True


def cannot_use(player, space, game=None) -> str:
    """不能使用此格時回傳原因，否則空字串。"""
    if space.id == "farmland" and first_legal_field(player.farm) is None:
        return "no_field_space"
    if space.id == "farm_expansion":
        can_stable = player.wood >= 2 and first_legal_stable(player.farm) is not None
        if not _can_build_room(player) and not can_stable:
            return "cannot_build_room"
    if space.id == "renovation":
        return _renovate_block_reason(player) or ""
    if space.id == "renovation_and_fences":
        return _renovate_block_reason(player) or ""
    if space.id == "family_growth":
        if player.family_size() >= 5:
            return "family_full"
        if family_room_capacity(player) <= player.family_size():
            return "need_spare_room"
    if space.id == "family_growth_without_room":
        if player.family_size() >= 5:
            return "family_full"
    if space.id == "major_or_minor":
        supply = game.major_supply if game is not None else []
        if choose_major(player, supply) is None and not player.minors_hand:
            return "cannot_build_fireplace"
    if space.id == "fences":
        return _fence_block_reason(player) or ""
    if space.id in {"lessons", "lessons_3p", "lessons_4p"}:
        from oyster_omelette.effects import can_afford_occupation

        if not player.occupations_hand:
            return "cannot_play_occupation"
        if not can_afford_occupation(player, space.id):
            return "cannot_play_occupation"
    if space.id in {"sow_and_or_bake", "plow_and_or_sow"}:
        can_sow = _can_sow(player)
        can_plow = space.id == "plow_and_or_sow" and first_legal_field(player.farm) is not None
        can_bake = (
            space.id == "sow_and_or_bake"
            and player.grain > 0
            and (
                player.has_fireplace
                or any(
                    card.startswith("fireplace")
                    or card.startswith("hearth")
                    or card.endswith("oven")
                    for card in player.majors
                )
            )
        )
        if not can_sow and not can_plow and not can_bake:
            return "cannot_sow"
    return ""


def resolve_space(
    game,
    player,
    space,
    target: tuple[int, int] | None = None,
    cells: set[tuple[int, int]] | None = None,
    picks: PicksLike | None = None,
) -> None:
    plan = resolve_picks(player, space, game, target, cells, picks)
    prev_plan = None
    prev_acting = ""
    prev_rooms = getattr(player, "built_rooms_this_action", 0)
    prev_stables = getattr(player, "built_stables_this_action", 0)
    # 圍籬付費、B091 犁田格都要在結算時讀到這份方案。
    if game is not None:
        prev_plan = game.space_plan
        prev_acting = getattr(game, "acting_space_id", "")
        game.space_plan = plan
        player._game = game
    try:
        player.just_played_minor = False
        player.built_rooms_this_action = 0
        player.built_stables_this_action = 0
        if getattr(player, "placed_this_round", 0) == 2:
            player.second_space_this_round = space.id
        if game is not None:
            game.acting_space_id = space.id
            if space.resource is None and not getattr(game, "first_non_accum", ""):
                game.first_non_accum = space.id
        before_space(game, player, space.id)
        from oyster_omelette.scoring import unused_cells, unused_spaces

        unused_before = unused_spaces(player)
        unused_before_cells = unused_cells(player)
        _apply_space(game, player, space, target, cells, plan)
        newly_used = unused_before_cells - unused_cells(player)
        if newly_used:
            from oyster_omelette.effects import after_cells_used

            after_cells_used(game, player, newly_used)
        used = unused_before - unused_spaces(player)
        if used >= 2:
            from oyster_omelette.effects import after_used_cells

            after_used_cells(game, player, used)
        after_space(game, player, space.id)
    finally:
        # 巢狀結算（A129 連用另一格）結束後還原外層；最外層清掉暫存。
        if game is not None:
            game.space_plan = prev_plan if prev_acting else None
            game.acting_space_id = prev_acting
        player.built_rooms_this_action = prev_rooms
        player.built_stables_this_action = prev_stables


def _apply_space(
    game,
    player,
    space,
    target: tuple[int, int] | None,
    cells: set[tuple[int, int]] | None = None,
    picks: PicksLike | None = None,
) -> None:
    plan = picks
    if space.resource is not None:
        player.take_amount = space.accumulated
        player.take_had = getattr(player, space.resource, 0)
        if space.resource in {"sheep", "wild_boar", "cattle"}:
            house_animals(
                player,
                space.resource,
                space.accumulated,
                plan.cook_animals,
                place=plan.place_cell,
            )
        else:
            add_resource(player, space.resource, space.accumulated)
            extra = bonus_on_take(player, space.resource, space.id)
            if extra:
                add_resource(player, space.resource, extra)
        space.accumulated = 0
        return

    if space.id == "day_laborer":
        player.food += 2
        return

    if space.id == "grain_seeds":
        player.grain += 1
        return

    if space.id == "meeting_place":
        for other in game.players:
            other.is_start_player = False
        player.is_start_player = True
        _play_minor_plan(player, game, plan)
        return

    if space.id == "farm_expansion":
        rooms_before = player.farm.room_count()
        stables_before = _stable_count(player.farm)
        explicit = plan.rooms is not None or plan.stables is not None
        if explicit:
            _resolve_expand_explicit(player, plan, target, cells)
        else:
            # 舊代打：房優先；連蓋到底之後剩材剛好夠 2 木再補一間馬廄。
            if target is not None:
                row, col = target
                if _can_build_room(player) and can_place_room(player.farm, row, col):
                    pay_for_room(player)
                    place_room(player.farm, row, col)
                elif player.wood >= 2:
                    player.wood -= 2
                    player.farm.cell(row, col).stable = True
            if plan.continue_expand:
                while _can_build_room(player):
                    pay_for_room(player)
                    build_one_room(player.farm)
                if player.wood >= 2 and first_legal_stable(player.farm) is not None:
                    player.wood -= 2
                    build_one_stable(player.farm)
        after_rooms_built(game, player, player.farm.room_count() - rooms_before)
        index = player_index_of(game, player)
        rooms = player.farm.room_count() - rooms_before
        stables = _stable_count(player.farm) - stables_before
        player.built_rooms_this_action = rooms
        player.built_stables_this_action = stables
        after_stables(game, player, stables)
        if rooms:
            record_log(game, index, f"蓋了 {rooms} 間房")
        if stables:
            record_log(game, index, f"蓋了 {stables} 間馬廄")
        return

    if space.id == "renovation":
        _do_renovate(player, game)
        _play_chosen_major_or_minor(game, player, plan)
        return

    if space.id == "renovation_and_fences":
        _do_renovate(player, game)
        if plan.fence_after_renovate and not _fence_block_reason(player):
            _do_fence(player, game=game, continue_fence=bool(plan.continue_fence))
        return

    if space.id in {"family_growth", "family_growth_without_room"}:
        _grow_family(player)
        record_log(game, player_index_of(game, player), "生了一個小孩")
        _play_minor_plan(player, game, plan)
        return

    if space.id == "vegetable_seeds":
        player.vegetable += 1
        return

    if space.id == "farmland":
        if target is not None:
            plowed = place_field(player.farm, target[0], target[1])
        else:
            plowed = plow_first_legal(player.farm)
        if plowed:
            after_plow(game, player)
            record_log(game, player_index_of(game, player), "犁了 1 塊農田")
        return

    if space.id == "sow_and_or_bake":
        if plan.sow:
            _sow_and_log(game, player, plan.sow_plants, space.id)
        if plan.bake:
            bake_best(player, plan.bake_grain)
        return

    if space.id == "major_or_minor":
        _play_chosen_major_or_minor(game, player, plan)
        return

    if space.id == "plow_and_or_sow":
        if plan.plow:
            if target is not None:
                plowed = place_field(player.farm, target[0], target[1])
            else:
                plowed = plow_first_legal(player.farm)
            if plowed:
                after_plow(game, player)
                record_log(game, player_index_of(game, player), "犁了 1 塊農田")
        if plan.sow:
            _sow_and_log(game, player, plan.sow_plants, space.id)
        return

    if space.id == "fences":
        _do_fence(player, target, cells, game, continue_fence=bool(plan.continue_fence))
        return

    if space.id in {"lessons", "lessons_3p", "lessons_4p"}:
        from oyster_omelette.effects import pay_occupation_cost

        pay_occupation_cost(player, space.id)
        play_occupation(player, plan.occupation or player.occupations_hand[0], game)
        return

    if space.id == "resource_market_3p":
        chosen = plan.market or "reed"
        add_resource(player, chosen, 1)
        player.food += 1
        return

    if space.id == "resource_market_4p":
        add_resource(player, "reed", 1)
        add_resource(player, "stone", 1)
        player.food += 1
        return

    from oyster_omelette.effects import resolve_card_space

    if resolve_card_space(game, player, space.id):
        return
