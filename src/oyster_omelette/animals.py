"""把剛拿到的動物放進容量；多的煮掉或跑掉。動物記在格子上，牧場不混群。"""

from oyster_omelette.farmyard import ROOM_KINDS
from oyster_omelette.majors import can_cook, cook_table
from oyster_omelette.pastures import find_pastures, pasture_cells

ANIMAL_KINDS = ("sheep", "wild_boar", "cattle")


def animal_total(player) -> int:
    return player.sheep + player.wild_boar + player.cattle


def _pasture_units(player) -> list[tuple[set[tuple[int, int]], int]]:
    from oyster_omelette.effects import extra_pasture_capacity

    extra = extra_pasture_capacity(player)
    units = []
    for group in find_pastures(player.farm):
        cap = 2 * len(group)
        for row, col in group:
            if player.farm.cell(row, col).stable:
                cap *= 2
        units.append((group, cap + extra))
    return units


def _first_owner(remaining: dict[str, int]) -> str | None:
    return next((k for k in ANIMAL_KINDS if remaining.get(k, 0) > 0), None)


def _pop_prefer_unit(
    ordered_units: list[tuple[set[tuple[int, int]], int]],
    prefer_cell: tuple[int, int],
) -> tuple[set[tuple[int, int]], int] | None:
    for index, (group, _cap) in enumerate(ordered_units):
        if prefer_cell in group:
            return ordered_units.pop(index)
    return None


def _stable_units(player) -> list[tuple[int, int]]:
    fenced = pasture_cells(player.farm)
    spots = []
    for row in range(player.farm.rows):
        for col in range(player.farm.cols):
            if (row, col) in fenced:
                continue
            if player.farm.cell(row, col).stable:
                spots.append((row, col))
    return spots


def _house_slots(player) -> int:
    from oyster_omelette.effects import extra_house_capacity

    return 1 + extra_house_capacity(player)


def _room_cells(player) -> list[tuple[int, int]]:
    spots = []
    for row in range(player.farm.rows):
        for col in range(player.farm.cols):
            if player.farm.cell(row, col).kind in ROOM_KINDS:
                spots.append((row, col))
    return spots


def remaining_for(
    player,
    kind: str,
    prefer_cell: tuple[int, int] | None = None,
    prefer_kind: str | None = None,
) -> int:
    """先把現有動物依羊→豬→牛排進住房，再看這個種類還能住幾隻。"""
    leftover = _assign_counts(
        {k: getattr(player, k) for k in ANIMAL_KINDS},
        player,
        prefer_cell=prefer_cell,
        prefer_kind=prefer_kind,
    )
    return leftover.get(kind, 0)


def _assign_counts(
    counts: dict[str, int],
    player,
    prefer_cell: tuple[int, int] | None = None,
    prefer_kind: str | None = None,
) -> dict[str, int]:
    """回傳各種類在目前住房下還能再放幾隻。會改 counts 把能住的扣掉。"""
    leftover_slots = {k: 0 for k in ANIMAL_KINDS}
    remaining = dict(counts)
    prefer = prefer_kind

    def take(kind: str, room: int) -> int:
        used = min(remaining.get(kind, 0), room)
        remaining[kind] = remaining.get(kind, 0) - used
        return room - used

    def fill_empty(room: int) -> None:
        for kind in ANIMAL_KINDS:
            leftover_slots[kind] += room

    def fill_owner(kind: str, room: int) -> None:
        leftover_slots[kind] += take(kind, room)

    ordered_units = list(_pasture_units(player))
    if prefer_cell is not None and prefer in ANIMAL_KINDS:
        hit = _pop_prefer_unit(ordered_units, prefer_cell)
        if hit is not None:
            _group, cap = hit
            fill_owner(prefer, cap)

    for _group, cap in ordered_units:
        owner = _first_owner(remaining)
        if owner is None:
            fill_empty(cap)
            continue
        fill_owner(owner, cap)

    stables = list(_stable_units(player))
    if prefer_cell is not None and prefer in ANIMAL_KINDS and prefer_cell in stables:
        fill_owner(prefer, 1)
        stables.remove(prefer_cell)
    for _spot in stables:
        owner = _first_owner(remaining)
        if owner is None:
            fill_empty(1)
            continue
        fill_owner(owner, 1)

    rooms = _room_cells(player)
    house = _house_slots(player)
    if prefer_cell is not None and prefer in ANIMAL_KINDS and prefer_cell in rooms and house:
        leftover_slots[prefer] += take(prefer, 1)
        house -= 1
    while house > 0:
        owner = _first_owner(remaining)
        if owner is None:
            fill_empty(house)
            break
        unused = take(owner, 1)
        leftover_slots[owner] += unused
        house -= 1 - unused
        if unused:
            fill_empty(unused)
            break
    from oyster_omelette.effects import extra_kind_capacity

    for kind in ANIMAL_KINDS:
        leftover_slots[kind] += take(kind, extra_kind_capacity(player, kind))
    return leftover_slots


def clear_cell_animals(farm) -> None:
    for row in farm.cells:
        for cell in row:
            cell.animal = None
            cell.animal_count = 0


def _put(farm, row: int, col: int, kind: str, amount: int) -> None:
    if amount <= 0:
        return
    cell = farm.cell(row, col)
    if cell.animal == kind:
        cell.animal_count += amount
        return
    cell.animal = kind
    cell.animal_count = amount


def sync_animals(
    player, prefer_kind: str | None = None, prefer_cell: tuple[int, int] | None = None
) -> None:
    """依總數把動物排進牧場／未圍畜舍／房子寵物。總數為準。"""
    remaining = {k: getattr(player, k) for k in ANIMAL_KINDS}
    clear_cell_animals(player.farm)

    def take(kind: str, room: int) -> int:
        used = min(remaining.get(kind, 0), room)
        remaining[kind] = remaining.get(kind, 0) - used
        return used

    prefer = prefer_kind
    prefer_cell = prefer_cell

    def fill_group(group: set[tuple[int, int]], cap: int, kind: str) -> None:
        used = take(kind, cap)
        if used <= 0:
            return
        cells = sorted(group)
        per, extra = divmod(used, len(cells))
        for index, (row, col) in enumerate(cells):
            _put(player.farm, row, col, kind, per + (1 if index < extra else 0))

    ordered_units = list(_pasture_units(player))
    if prefer_cell is not None and prefer in ANIMAL_KINDS:
        hit = _pop_prefer_unit(ordered_units, prefer_cell)
        if hit is not None:
            group, cap = hit
            fill_group(group, cap, prefer)

    for group, cap in ordered_units:
        owner = _first_owner(remaining)
        if owner is None:
            break
        fill_group(group, cap, owner)

    stables = list(_stable_units(player))
    if prefer_cell is not None and prefer in ANIMAL_KINDS and prefer_cell in stables:
        used = take(prefer, 1)
        _put(player.farm, prefer_cell[0], prefer_cell[1], prefer, used)
        stables.remove(prefer_cell)
    for row, col in stables:
        owner = _first_owner(remaining)
        if owner is None:
            break
        used = take(owner, 1)
        _put(player.farm, row, col, owner, used)

    rooms = _room_cells(player)
    house = _house_slots(player)
    if prefer_cell is not None and prefer in ANIMAL_KINDS and prefer_cell in rooms and house:
        used = take(prefer, 1)
        _put(player.farm, prefer_cell[0], prefer_cell[1], prefer, used)
        house -= used
        rooms = [cell for cell in rooms if cell != prefer_cell]
    for row, col in rooms:
        if house <= 0:
            break
        owner = _first_owner(remaining)
        if owner is None:
            break
        used = take(owner, 1)
        _put(player.farm, row, col, owner, used)
        house -= used


def _log_new_animals(player, before) -> None:
    from oyster_omelette.game_log import (
        animal_cell_gains,
        describe_animal_gains,
        farm_animal_map,
        player_index_of,
        record_log,
    )

    game = getattr(player, "_game", None)
    text = describe_animal_gains(animal_cell_gains(before, farm_animal_map(player.farm)))
    if text:
        record_log(game, player_index_of(game, player), f"關了{text}")


def house_animals(
    player,
    kind: str,
    amount: int,
    cook: int | None = None,
    place: tuple[int, int] | None = None,
) -> tuple[int, int, int]:
    """回傳 (留下, 煮掉, 跑掉)。cook 為 None 時有爐全煮、沒爐全跑。"""
    from oyster_omelette.game_log import farm_animal_map

    room = remaining_for(player, kind, prefer_cell=place, prefer_kind=kind)
    kept = min(amount, room)
    extra = amount - kept
    setattr(player, kind, getattr(player, kind) + kept)
    before = farm_animal_map(player.farm)
    if extra <= 0:
        sync_animals(player, prefer_kind=kind, prefer_cell=place)
        _log_new_animals(player, before)
        from oyster_omelette.effects import after_animals

        player.last_housed_all = True
        after_animals(player)
        return kept, 0, 0
    if cook is None:
        cooked = extra if can_cook(player) else 0
    else:
        cooked = min(max(0, cook), extra) if can_cook(player) else 0
    fled = extra - cooked
    if cooked:
        player.food += cooked * cook_table(player)[kind]
    sync_animals(player, prefer_kind=kind, prefer_cell=place)
    _log_new_animals(player, before)
    from oyster_omelette.effects import after_animals

    player.last_housed_all = cooked == 0 and fled == 0
    after_animals(player)
    return kept, cooked, fled


def housing_choice_needed(player) -> bool:
    """兩塊以上牧場，或牧場加未圍畜舍，才問要關哪一格。只有房子寵物就不問。"""
    return len(_pasture_units(player)) + len(_stable_units(player)) > 1


def legal_animal_cells(player, kind: str) -> set[tuple[int, int]]:
    """這個種類現在可以關進去的格子：空牧場、同種牧場、空未圍畜舍、空房間（寵物）。"""
    del kind
    spots: set[tuple[int, int]] = set()
    for group, _cap in _pasture_units(player):
        spots |= group
    spots.update(_stable_units(player))
    spots.update(_room_cells(player))
    return spots
