"""已打出卡片的具名效果。

新卡加一個函式，再放進下面的對照表。
不要在 actions／harvest／majors 裡寫 if card == ...。

命名：bonus_* 問數量；after_* 做副作用。單張卡 {卡id}_{時機}。
"""

from oyster_omelette import card_effects as fx


def played_card_ids(player) -> tuple[str, ...]:
    return tuple(player.occupations_played) + tuple(player.minors_played)


def bonus_on_take(player, resource: str, space_id: str = "") -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in BONUS_ON_TAKE:
            extra += BONUS_ON_TAKE[card_id](player, resource, space_id)
    return extra


def skipped(game, card_id: str) -> bool:
    return game is not None and card_id in getattr(game, "skip_cards", set())


OPTIONAL_PROMPTS = {
    "A056": "把 2 木換成 3 食，並把木放回格上？",
    "A108": "把 1 木換成 2 食，並把木放回格上？",
    "A138": "付 1 木換食與蘆葦？",
    "A147": "再花 1 食買 1 隻？",
    "A092": "付 1 食讓新生兒這回合工作？",
    "A160": "花 2 食買 1 蔬菜？",
    "B166": "花 1 食買 1 牛？",
    "A090": "付 1 食耕 1 田？",
    "B089": "花 1 木蓋 1 間畜舍？",
    "B123": "付食換石頭？",
    "A003": "隨機免費打一張職業？",
    "A013": "免費翻修房屋？",
    "A015": "付 1 木蓋 1 間畜舍？",
    "A091": "付 3 食犁 1 塊田？",
    "B019": "額外犁鏵式犁上的 1 塊田？",
    "A019": "把標記的農田放到農莊？",
    "ROUND_STABLE": "放置這回合免費的馬廄？",
    "A017": "犁 1 塊田？",
    "A018": "再犁 2 塊田？",
    "A023": "立刻蓋須付石頭的發展？",
    "A027": "付 1 磚 1 石蓋烤爐？",
    "A029": "付 1 小麥換 1 獎勵分（其他人各得 1 食）？",
    "A034": "付 1 木與 1 圍籬換 2 食與 1 分？",
    "A036": "用食物換獎勵分？",
    "A040": "拿到的黏土立刻換成 2 食？",
    "A048": "把 1 木換成 3 食？",
    "A058": "從田裡拿 1 蔬菜換成 3 食與 1 分？",
    "A059": "把 1 蔬菜變成 6 食？",
    "A061": "收田後烤剛好 1 小麥？",
    "A062": "餵食時用小麥換 3 食與獎勵分？",
    "A070": "從田裡移 1 蔬菜到供應？",
    "A082": "從堆了至少 4 的建材格拿 1 個？",
    "A084": "付 1 小麥繁殖一種動物？",
    "A093": "付 1 木 1 小麥生育？",
    "A094": "拒絕播種後再放一個工人？",
    "A095": "接著蓋主要或次要發展？",
    "A097": "改打一張免費職業、不烤麵包？",
    "A100": "付 1 食買 1 獎勵分？",
    "A112": "每塊小麥田額外收成 1 麥？",
    "A128": "用折扣蓋 1 間房？",
    "A129": "同一人連用另一格（擴建／小麥種子）？",
    "A132": "給對方 1 小麥換 1 獎勵分？",
    "A137": "從另一格拿 1 個貨物？",
    "A142": "拿 1 小麥（蘆葦灘拿走至少 2）？",
    "A149": "賣藝後接著蓋房（少付 1 蘆）？",
    "A150": "別人賣藝時你蓋房／畜舍／圍籬？",
    "A151": "使用那張空著的回合卡？",
    "A152": "付 1 食打一張職業？",
    "A154": "給對方 1 小麥換 1 獎勵分？",
    "A156": "付對方 1 食，從供應拿同種貨物？",
    "A158": "把小麥／羊／蔬菜換成食物？",
    "A159": "給對方 1 木換食物？",
    "A164": "把 1 木換成 1 羊、木放回格上？",
    "A166": "收成前買 1 牛？",
    "A030": "烤完用 1 麥換 2 食與 1 分？",
    "A037": "翻修後付 1 木換 1 分與 1 麥？",
    "A076": "付 1 麥換 2 磚與 1 食？",
    "A118": "再付至多 2 食各買 1 木？",
    "A024": "犁田後烤麵包？",
    "A168": "免費買 1 羊？",
}

_WOOD_OPTIONAL = ("A056", "A108", "A015", "A048", "A164", "A091")
OPTIONAL_SPACE_CARDS = {
    "forest": _WOOD_OPTIONAL,
    "grove_3p": _WOOD_OPTIONAL,
    "grove_4p": _WOOD_OPTIONAL,
    "copse_4p": _WOOD_OPTIONAL,
    "fishing": ("A138", "A095"),
    "sheep": ("A147", "A017", "A137"),
    "wild_boar": ("A147", "A017"),
    "cattle": ("A147", "A017"),
    "family_growth": ("A092",),
    "family_growth_without_room": ("A092",),
    "grain_seeds": ("B166", "A129"),
    "farm_expansion": ("A093", "A129", "A040"),
    "farmland": ("A018", "A040", "B019", "A030", "A024"),
    "plow_and_or_sow": ("A018", "A030", "A024"),
    "sow_and_or_bake": ("A097", "A094", "A030"),
    "fences": ("A034", "A040"),
    "western_quarry": ("A023", "A030"),
    "eastern_quarry": ("A023", "A030"),
    "major_or_minor": ("A030",),
    "renovation": ("A030", "A037"),
    "lessons": ("A168",),
    "lessons_3p": ("A168",),
    "lessons_4p": ("A168",),
    "reed_bank": ("A137", "A142"),
    "traveling_players": ("A149",),
    "renovation_and_fences": ("A034", "A037"),
}
OPTIONAL_ON_PLAY = ("A003", "A013", "A027", "A036")
OPTIONAL_ANY_SPACE = {
    "traveling_players": ("A150", "A154", "A158", "A160"),
    "reed_bank": ("A128", "A142", "A156", "A159"),
    "fishing": ("A154", "A159"),
    "sow_and_or_bake": ("A132",),
    "plow_and_or_sow": ("A132",),
    "sheep": ("A156",),
    "wild_boar": ("A156",),
    "western_quarry": ("A156",),
    "eastern_quarry": ("A156",),
}


def optional_cards_on_space(player, space_id: str, game=None) -> list[str]:
    """這位玩家在這格可以選要不要發動的卡。"""
    owned = set(played_card_ids(player))
    cards = [card_id for card_id in OPTIONAL_SPACE_CARDS.get(space_id, ()) if card_id in owned]
    if "B019" in cards and player.tokens.get("B019", 0) <= 0:
        cards = [card_id for card_id in cards if card_id != "B019"]
    if "A091" in cards and player.food < 3:
        cards = [card_id for card_id in cards if card_id != "A091"]
    if "A030" in cards and player.grain < 1:
        cards = [card_id for card_id in cards if card_id != "A030"]
    if game is not None and "A082" in owned:
        from oyster_omelette.card_effects import BUILDING_ACCUM

        if any(
            (space := game.space(sid)) is not None and space.accumulated >= 4
            for sid in BUILDING_ACCUM
        ):
            cards.append("A082")
    return cards


def optional_any_cards(game, actor, space_id: str) -> list[str]:
    """其他玩家（以及部分自己）在這格可選要不要發動的卡。"""
    pending = []
    seen: set[str] = set()
    for holder in game.players:
        if holder is actor:
            continue
        owned = set(played_card_ids(holder))
        for card_id in OPTIONAL_ANY_SPACE.get(space_id, ()):
            if card_id in owned and card_id not in seen:
                seen.add(card_id)
                pending.append(card_id)
    return pending


def optional_on_play(card_id: str) -> bool:
    return card_id in OPTIONAL_ON_PLAY


def optional_on_return_home(game) -> list[str]:
    from oyster_omelette.harvest import is_harvest_round

    pending = []
    seen: set[str] = set()

    def add(card_id: str) -> None:
        if card_id not in seen:
            seen.add(card_id)
            pending.append(card_id)

    harvest = is_harvest_round(game.round)
    for player in game.players:
        ids = set(played_card_ids(player))
        if "A029" in ids and player.grain >= 1:
            add("A029")
        if "A058" in ids and game.round in {8, 10, 12}:
            add("A058")
        if "A070" in ids and not harvest:
            add("A070")
        if "A084" in ids and not harvest:
            add("A084")
        if "A100" in ids and player.food >= 1:
            add("A100")
        if "A152" in ids and player.food >= 1 and player.occupations_hand:
            add("A152")
        if "A151" in ids:
            add("A151")
    return pending


def optional_on_harvest(game) -> list[str]:
    pending = []
    seen: set[str] = set()

    def add(card_id: str) -> None:
        if card_id not in seen:
            seen.add(card_id)
            pending.append(card_id)

    for player in game.players:
        ids = set(played_card_ids(player))
        if "A061" in ids:
            add("A061")
        if "A062" in ids:
            add("A062")
        if "A166" in ids:
            add("A166")
        if "A059" in ids:
            add("A059")
        if "A112" in ids and fx.grain_fields(player):
            add("A112")
        if "A118" in ids:
            add("A118")
    return pending


def optional_on_round_start(game) -> list[str]:
    from oyster_omelette.farmyard import CellKind

    pending = []
    seen: set[str] = set()

    def add(card_id: str) -> None:
        if card_id not in seen:
            seen.add(card_id)
            pending.append(card_id)

    for player in game.players:
        ids = set(played_card_ids(player))
        stone = player.farm.house_material() == CellKind.STONE_ROOM
        if "A090" in ids and stone and player.food >= 1:
            add("A090")
        if "B089" in ids and stone and player.wood >= 1:
            add("B089")
        if "B114" in ids:
            add("B114")
        if "A076" in ids and player.clay >= 1 and player.grain >= 1:
            add("A076")
        nxt = game.round + 1
        bag = player.round_goods.get(nxt, {})
        if bag.get("field"):
            add("A019")
        if bag.get("stable"):
            add("ROUND_STABLE")
    return pending


def before_space(game, player, space_id: str) -> None:
    for card_id in played_card_ids(player):
        if card_id in BEFORE_SPACE:
            BEFORE_SPACE[card_id](game, player, space_id)


def after_space(game, player, space_id: str) -> None:
    for card_id in played_card_ids(player):
        if skipped(game, card_id):
            continue
        if card_id in AFTER_SPACE:
            AFTER_SPACE[card_id](game, player, space_id)
    if game is None:
        return
    for holder in game.players:
        for card_id in played_card_ids(holder):
            if skipped(game, card_id):
                continue
            if card_id in AFTER_ANY_SPACE:
                AFTER_ANY_SPACE[card_id](game, holder, player, space_id)


def plow_choice_cells(player) -> set[tuple[int, int]]:
    """B091 耕地助手：放日工時可自選的犁田格；沒這張卡或沒空地回空集合。"""
    if "B091" not in played_card_ids(player):
        return set()
    from oyster_omelette.farmyard import can_place_field

    farm = player.farm
    return {
        (row, col)
        for row in range(farm.rows)
        for col in range(farm.cols)
        if can_place_field(farm, row, col)
    }


def after_play(game, player, card_id: str) -> None:
    from oyster_omelette.cards import CARDS

    if game is not None:
        player._game = game
    if card_id in AFTER_PLAY:
        AFTER_PLAY[card_id](game, player)
    card = CARDS.get(card_id)
    if card is not None and card.kind == "occupation":
        for other in list(player.occupations_played) + list(player.minors_played):
            if other in AFTER_OCCUPATION:
                AFTER_OCCUPATION[other](game, player, card_id)


def before_occupation(game, player) -> None:
    for card_id in played_card_ids(player):
        if card_id in BEFORE_OCCUPATION:
            BEFORE_OCCUPATION[card_id](game, player)


def after_improvement(game, player) -> None:
    for card_id in played_card_ids(player):
        if card_id in AFTER_IMPROVEMENT:
            AFTER_IMPROVEMENT[card_id](game, player)


def after_round_start(game, player) -> None:
    fx.collect_round_goods(player, game.round)
    for card_id in played_card_ids(player):
        if skipped(game, card_id):
            continue
        if card_id in AFTER_ROUND_START:
            AFTER_ROUND_START[card_id](game, player)


def after_harvest_fields(game, player) -> None:
    for card_id in played_card_ids(player):
        if card_id in AFTER_HARVEST:
            AFTER_HARVEST[card_id](game, player)


def after_harvest_end(game, player) -> None:
    for card_id in played_card_ids(player):
        if card_id in AFTER_HARVEST_END:
            AFTER_HARVEST_END[card_id](game, player)


def after_harvest_crops(game, player) -> None:
    for card_id in played_card_ids(player):
        if skipped(game, card_id):
            continue
        if card_id in AFTER_HARVEST_CROPS:
            AFTER_HARVEST_CROPS[card_id](game, player)


def after_harvest_feed_option(game, player) -> None:
    for card_id in played_card_ids(player):
        if skipped(game, card_id):
            continue
        if card_id in AFTER_HARVEST_FEED:
            AFTER_HARVEST_FEED[card_id](game, player)


def before_harvest(game) -> None:
    for player in game.players:
        for card_id in played_card_ids(player):
            if skipped(game, card_id):
                continue
            if card_id in BEFORE_HARVEST:
                BEFORE_HARVEST[card_id](game, player)


def after_gain(player, resource: str, amount: int) -> None:
    if amount <= 0:
        return
    game = getattr(player, "_game", None)
    for card_id in played_card_ids(player):
        if card_id in AFTER_GAIN:
            AFTER_GAIN[card_id](game, player, resource, amount)


def after_used_cells(game, player, count: int) -> None:
    if count < 2:
        return
    for card_id in played_card_ids(player):
        if skipped(game, card_id):
            continue
        if card_id in AFTER_USED_CELLS:
            AFTER_USED_CELLS[card_id](game, player, count)


def replace_bake_action(game, player) -> bool:
    for card_id in played_card_ids(player):
        if skipped(game, card_id):
            continue
        if card_id in REPLACE_BAKE and REPLACE_BAKE[card_id](game, player):
            return True
    return False


def after_cells_used(game, player, cells: set[tuple[int, int]]) -> None:
    if not cells:
        return
    for card_id in played_card_ids(player):
        if card_id in AFTER_CELLS_USED:
            AFTER_CELLS_USED[card_id](game, player, cells)


def resolve_card_space(game, player, space_id: str) -> bool:
    if space_id in CARD_SPACE:
        CARD_SPACE[space_id](game, player)
        return True
    return False


def extra_sow_grain(player) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in BEFORE_SOW:
            extra += 1
    return extra


def before_sow(game, player, space_id: str) -> None:
    for card_id in played_card_ids(player):
        if card_id in BEFORE_SOW:
            BEFORE_SOW[card_id](game, player, space_id)
    if game is None or space_id not in {"sow_and_or_bake", "plow_and_or_sow"}:
        return
    for holder in game.players:
        if holder is player:
            continue
        for card_id in played_card_ids(holder):
            if skipped(game, card_id):
                continue
            if card_id in BEFORE_OTHER_SOW:
                BEFORE_OTHER_SOW[card_id](game, holder, player, space_id)


def after_sow(game, player, planted: dict[str, int]) -> None:
    for card_id in played_card_ids(player):
        if card_id in AFTER_SOW:
            AFTER_SOW[card_id](game, player, planted)


def after_plow(game, player) -> None:
    for card_id in played_card_ids(player):
        if card_id in AFTER_PLOW:
            AFTER_PLOW[card_id](game, player)
    if game is None:
        return
    for holder in game.players:
        for card_id in played_card_ids(holder):
            if card_id in AFTER_ANY_PLOW:
                AFTER_ANY_PLOW[card_id](game, holder, player)


def after_bake(game, player) -> None:
    for card_id in played_card_ids(player):
        if card_id in AFTER_BAKE:
            AFTER_BAKE[card_id](game, player)


def after_stables(game, player, count: int) -> None:
    if count <= 0:
        return
    for card_id in played_card_ids(player):
        if card_id in AFTER_STABLES:
            AFTER_STABLES[card_id](game, player, count)


def after_animals(player) -> None:
    for card_id in played_card_ids(player):
        if card_id in AFTER_ANIMALS:
            AFTER_ANIMALS[card_id](player)


def before_return_home(game) -> None:
    for player in game.players:
        for card_id in played_card_ids(player):
            if skipped(game, card_id):
                continue
            if card_id in BEFORE_RETURN_HOME:
                BEFORE_RETURN_HOME[card_id](game, player)


def after_rooms_built(game, player, count: int) -> None:
    if count <= 0:
        return
    for card_id in played_card_ids(player):
        if skipped(game, card_id):
            continue
        if card_id in AFTER_ROOMS:
            AFTER_ROOMS[card_id](game, player, count)
    if game is None:
        return
    for holder in game.players:
        for card_id in played_card_ids(holder):
            if card_id in AFTER_ANY_ROOMS:
                AFTER_ANY_ROOMS[card_id](game, holder, player, count)


def after_renovate(game, player, before) -> None:
    for card_id in played_card_ids(player):
        if card_id in AFTER_RENOVATE:
            AFTER_RENOVATE[card_id](game, player, before)


def bonus_on_bake(player, grain_used: int) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in BONUS_ON_BAKE:
            extra += BONUS_ON_BAKE[card_id](player, grain_used)
    return extra


def bonus_on_score(player) -> int:
    total = getattr(player, "bonus_points", 0)
    for card_id in played_card_ids(player):
        if card_id in BONUS_ON_SCORE:
            total += BONUS_ON_SCORE[card_id](player)
    return total


def extra_pasture_capacity(player) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in EXTRA_PASTURE:
            extra += EXTRA_PASTURE[card_id](player)
    return extra


def extra_house_capacity(player) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in EXTRA_HOUSE:
            extra += EXTRA_HOUSE[card_id](player)
    return extra


def extra_kind_capacity(player, kind: str) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in EXTRA_KIND:
            extra += EXTRA_KIND[card_id](player, kind)
    return extra


def minor_space_allowed(card_id: str, game, space_id: str = "") -> bool:
    if card_id not in MINOR_ONLY_SPACE:
        return True
    # 驗證在 resolve_space 之前跑，這時要靠呼叫端傳入本次的格子。
    space = space_id
    if not space and game is not None:
        space = getattr(game, "acting_space_id", "")
    return space in MINOR_ONLY_SPACE[card_id]


def can_afford_occupation(player, space_id: str) -> bool:
    from oyster_omelette.cards import lessons_food_cost

    cost = lessons_food_cost(player, space_id)
    if player.food >= cost:
        return True
    for card_id in played_card_ids(player):
        if card_id in PAY_OCCUPATION and PAY_OCCUPATION[card_id](player, cost, pay=False):
            return True
    return False


def pay_occupation_cost(player, space_id: str) -> None:
    from oyster_omelette.cards import lessons_food_cost

    cost = lessons_food_cost(player, space_id)
    for card_id in played_card_ids(player):
        if card_id in PAY_OCCUPATION and PAY_OCCUPATION[card_id](player, cost, pay=True):
            return
    player.food -= cost


def extra_family_rooms(player) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in EXTRA_FAMILY:
            extra += EXTRA_FAMILY[card_id](player)
    return extra


def extra_fields(player) -> int:
    return len(getattr(player, "card_fields", []) or [])


def family_room_capacity(player) -> int:
    return player.farm.room_count() + extra_family_rooms(player)


def after_fence(game, player, cells) -> None:
    for card_id in played_card_ids(player):
        if skipped(game, card_id):
            continue
        if card_id in AFTER_FENCE:
            AFTER_FENCE[card_id](game, player, cells)
    if game is None:
        return
    for holder in game.players:
        for card_id in played_card_ids(holder):
            if card_id in AFTER_ANY_FENCE:
                AFTER_ANY_FENCE[card_id](game, holder, player, cells)


def can_share_space(player, space, player_index: int) -> bool:
    if space.shared_occupant is not None:
        return False
    if space.occupant is None:
        return False
    if space.occupant == player_index:
        for card_id in played_card_ids(player):
            if card_id in REENTER_SPACE and REENTER_SPACE[card_id](player, space):
                return True
        return False
    for card_id in played_card_ids(player):
        if card_id in SHARE_SPACE and SHARE_SPACE[card_id](player, space):
            return True
    return False


def keep_turn(game, player, space_id: str) -> bool:
    if player.unplaced_workers <= 0:
        return False
    for card_id in played_card_ids(player):
        if card_id in KEEP_TURN and KEEP_TURN[card_id](game, player, space_id):
            return True
    return False


def shared_bonus_on_score(player) -> int:
    game = getattr(player, "_game", None)
    holders = game.players if game is not None else [player]
    seen: set[str] = set()
    total = 0
    for holder in holders:
        for card_id in played_card_ids(holder):
            if card_id in seen or card_id not in SHARED_SCORE:
                continue
            seen.add(card_id)
            total += SHARED_SCORE[card_id](player)
    return total


def after_return_home(game) -> None:
    for player in game.players:
        for card_id in played_card_ids(player):
            if skipped(game, card_id):
                continue
            if card_id in AFTER_RETURN_HOME:
                AFTER_RETURN_HOME[card_id](game, player)


def fence_currency(player) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in FENCE_BUDGET:
            extra += FENCE_BUDGET[card_id](player)
    return player.wood + extra


def pay_fence_cost(player, amount: int) -> None:
    for card_id in played_card_ids(player):
        if card_id in PAY_FENCE and PAY_FENCE[card_id](player, amount):
            return
    player.wood -= amount


def minor_extra_cost(player, card) -> dict[str, int] | None:
    if card.id not in MINOR_COST:
        return None
    return MINOR_COST[card.id](player, card)


def fence_discount(player) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in FENCE_DISCOUNT:
            extra += FENCE_DISCOUNT[card_id](player)
    return extra


def b013_room_cost(player, material, amount: int, reed: int) -> tuple[int, int]:
    from oyster_omelette.farmyard import CellKind

    if material == CellKind.WOOD_ROOM:
        return 2, 2
    return amount, reed


def b126_room_cost(player, material, amount: int, reed: int) -> tuple[int, int]:
    return 3, 2


ROOM_COST_ALT = {
    "B013": b013_room_cost,
    "B126": b126_room_cost,
}


def _room_base_cost(player) -> tuple[str, int, int]:
    from oyster_omelette.farmyard import CellKind

    material = player.farm.house_material()
    if material == CellKind.STONE_ROOM:
        resource, amount, reed = "stone", 5, 2
    elif material == CellKind.CLAY_ROOM:
        resource, amount, reed = "clay", 5, 2
    else:
        resource, amount, reed = "wood", 5, 2
    for card_id in ROOM_COST_ALT:
        if card_id in played_card_ids(player):
            amount, reed = ROOM_COST_ALT[card_id](player, material, amount, reed)
    return resource, amount, reed


def _apply_room_discounts(
    resource: str,
    amount: int,
    reed: int,
    player,
    reed_discount: int,
    room_clay_discount: int,
    room_stone_discount: int,
) -> tuple[str, int, int]:
    if resource == "stone":
        amount = max(0, amount - stone_discount(player, "room"))
        amount = max(0, amount - room_stone_discount)
    if resource == "clay":
        amount = max(0, amount - room_clay_discount)
    reed = max(0, reed - reed_discount)
    return resource, amount, reed


def room_cost(player) -> tuple[str, int, int]:
    resource, amount, reed = _room_base_cost(player)
    return _apply_room_discounts(
        resource,
        amount,
        reed,
        player,
        getattr(player, "reed_discount", 0),
        getattr(player, "room_clay_discount", 0),
        getattr(player, "room_stone_discount", 0),
    )


def room_cost_with(
    player,
    reed_discount: int = 0,
    room_clay_discount: int = 0,
    room_stone_discount: int = 0,
) -> tuple[str, int, int]:
    """純函式試算房價，不讀寫玩家身上的動態折扣欄位。"""
    resource, amount, reed = _room_base_cost(player)
    return _apply_room_discounts(
        resource, amount, reed, player, reed_discount, room_clay_discount, room_stone_discount
    )


def _can_pay(player, costs: dict[str, int]) -> bool:
    return all(getattr(player, resource) >= amount for resource, amount in costs.items())


def _pay(player, costs: dict[str, int]) -> None:
    for resource, amount in costs.items():
        if amount:
            setattr(player, resource, getattr(player, resource) - amount)


def room_cost_options(player) -> list[dict[str, int]]:
    resource, amount, reed = room_cost(player)
    options = [{resource: amount, "reed": reed}]
    if "A123" in player.occupations_played and resource in {"clay", "stone"}:
        options.append({resource: max(0, amount - 2), "reed": reed, "wood": 1})
    if "B145" in player.occupations_played:
        extras = []
        for option in options:
            alt = dict(option)
            alt["reed"] = 0
            alt["wood"] = alt.get("wood", 0) + 1
            extras.append(alt)
        options.extend(extras)
    return options


def room_cost_options_with(
    player,
    reed_discount: int = 0,
    room_clay_discount: int = 0,
    room_stone_discount: int = 0,
) -> list[dict[str, int]]:
    """純函式試算房價選項，不讀寫玩家身上的動態折扣欄位。"""
    resource, amount, reed = room_cost_with(
        player,
        reed_discount=reed_discount,
        room_clay_discount=room_clay_discount,
        room_stone_discount=room_stone_discount,
    )
    options = [{resource: amount, "reed": reed}]
    if "A123" in player.occupations_played and resource in {"clay", "stone"}:
        options.append({resource: max(0, amount - 2), "reed": reed, "wood": 1})
    if "B145" in player.occupations_played:
        extras = []
        for option in options:
            alt = dict(option)
            alt["reed"] = 0
            alt["wood"] = alt.get("wood", 0) + 1
            extras.append(alt)
        options.extend(extras)
    return options


def can_afford_room(player) -> bool:
    return any(_can_pay(player, option) for option in room_cost_options(player))


def can_afford_room_with(
    player,
    reed_discount: int = 0,
    room_clay_discount: int = 0,
    room_stone_discount: int = 0,
) -> bool:
    """純函式試算付不付得起房間，不碰玩家身上的動態折扣欄位。"""
    return any(
        _can_pay(player, option)
        for option in room_cost_options_with(
            player,
            reed_discount=reed_discount,
            room_clay_discount=room_clay_discount,
            room_stone_discount=room_stone_discount,
        )
    )


def pay_for_room(player) -> bool:
    for option in room_cost_options(player):
        if _can_pay(player, option):
            _pay(player, option)
            return True
    return False


def pay_for_room_with(
    player,
    reed_discount: int = 0,
    room_clay_discount: int = 0,
    room_stone_discount: int = 0,
) -> bool:
    """用明確折扣參數付房費，不讀寫動態折扣欄位。"""
    for option in room_cost_options_with(
        player,
        reed_discount=reed_discount,
        room_clay_discount=room_clay_discount,
        room_stone_discount=room_stone_discount,
    ):
        if _can_pay(player, option):
            _pay(player, option)
            return True
    return False


def renovate_cost_options(player) -> list[dict[str, int]]:
    from oyster_omelette.farmyard import CellKind

    material = player.farm.house_material()
    rooms = player.farm.room_count()
    if material == CellKind.STONE_ROOM:
        return []
    skip = can_skip_to_stone(player)
    if material == CellKind.WOOD_ROOM and skip:
        need, kind = max(0, rooms - stone_discount(player, "renovate")), "stone"
    elif material == CellKind.WOOD_ROOM:
        need, kind = rooms, "clay"
    else:
        need, kind = max(0, rooms - stone_discount(player, "renovate")), "stone"
    options = [{kind: need, "reed": 1}]
    if "A123" in player.occupations_played and kind in {"clay", "stone"}:
        options.append({kind: max(0, need - 2), "reed": 1, "wood": 1})
    if "B145" in player.occupations_played:
        extras = []
        for option in options:
            alt = dict(option)
            alt["reed"] = 0
            alt["wood"] = alt.get("wood", 0) + 1
            extras.append(alt)
        options.extend(extras)
    return options


def after_paying(player, costs: dict[str, int], check) -> bool:
    """暫時扣費用做檢查，再把資源加回去。"""
    if not _can_pay(player, costs):
        return False
    original = {resource: getattr(player, resource) for resource in costs}
    _pay(player, costs)
    try:
        return bool(check())
    finally:
        for resource, amount in original.items():
            setattr(player, resource, amount)


def can_take_after_renovate(player, check) -> bool:
    if not can_afford_renovate(player):
        return False
    return any(
        after_paying(player, option, check) for option in renovate_cost_options(player) if option
    )


def renovate_cost_text(player) -> str:
    from oyster_omelette.game_log import describe_goods

    options = renovate_cost_options(player)
    if not options:
        return ""
    chosen = next((option for option in options if _can_pay(player, option)), options[0])
    return describe_goods(chosen)


def can_afford_renovate(player) -> bool:
    if getattr(player, "cannot_renovate", False):
        return False
    from oyster_omelette.farmyard import CellKind

    if player.farm.house_material() == CellKind.STONE_ROOM:
        return False
    return any(_can_pay(player, option) for option in renovate_cost_options(player))


def pay_for_renovate(player) -> bool:
    for option in renovate_cost_options(player):
        if _can_pay(player, option):
            _pay(player, option)
            return True
    return False


def a143_stone_discount(player, kind: str) -> int:
    return 1


def b095_stone_discount(player, kind: str) -> int:
    if kind == "major":
        return max(0, player.farm.room_count() - 2)
    return 0


STONE_DISCOUNT = {
    "A143": a143_stone_discount,
    "B095": b095_stone_discount,
}


def stone_discount(player, kind: str) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in STONE_DISCOUNT:
            extra += STONE_DISCOUNT[card_id](player, kind)
    return extra


def a075_wood_discount(player) -> int:
    return 1


WOOD_DISCOUNT_IMP = {
    "A075": a075_wood_discount,
}


def wood_discount_on_improvement(player) -> int:
    extra = 0
    for card_id in played_card_ids(player):
        if card_id in WOOD_DISCOUNT_IMP:
            extra += WOOD_DISCOUNT_IMP[card_id](player)
    return extra


def a087_skip_to_stone(player) -> bool:
    return True


SKIP_STONE = {
    "A087": a087_skip_to_stone,
}


def can_skip_to_stone(player) -> bool:
    for card_id in played_card_ids(player):
        if card_id in SKIP_STONE:
            if SKIP_STONE[card_id](player):
                return True
    return False


def forester_on_take(_player, resource: str, _space_id: str) -> int:
    return 1 if resource == "wood" else 0


def clay_digger_on_take(_player, resource: str, _space_id: str) -> int:
    return 1 if resource == "clay" else 0


def baker_on_bake(_player, grain_used: int) -> int:
    return grain_used


def A116_on_take(_player, resource: str, _space_id: str) -> int:
    return 1 if resource == "wood" else 0


BONUS_ON_TAKE = {
    "forester": forester_on_take,
    "clay_digger": clay_digger_on_take,
    "A116": A116_on_take,
    "A080": fx.A080_on_take,
}
BEFORE_SPACE = {
    "A124": fx.A124_before_space,
    "A126": fx.A126_before_space,
}
AFTER_SPACE = {
    "A042": fx.A042_after_space,
    "A046": fx.A046_after_space,
    "A051": fx.A051_after_space,
    "A052": fx.A052_after_space,
    "A066": fx.A066_after_space,
    "A091": fx.A091_after_space,
    "A107": fx.A107_after_space,
    "A115": fx.A115_after_space,
    "A139": fx.A139_after_space,
    "A146": fx.A146_after_space,
    "A163": fx.A163_after_space,
    "A168": fx.A168_after_space,
    "A015": fx.A015_after_space,
    "A017": fx.A017_after_space,
    "A072": fx.A072_after_space,
    "A095": fx.A095_after_space,
    "A137": fx.A137_after_space,
    "A140": fx.A140_after_space,
    "A149": fx.A149_after_space,
    "A161": fx.A161_after_space,
    "A164": fx.A164_after_space,
    "A167": fx.A167_after_space,
    "A018": fx.A018_after_space,
    "A023": fx.A023_after_space,
    "A081": fx.A081_after_space,
    "A082": fx.A082_after_space,
    "A113": fx.A113_after_space,
    "A094": fx.A094_after_space,
    "A129": fx.A129_after_space,
    "A130": fx.A130_after_space,
    "A103": fx.A103_after_space,
    "A109": fx.A109_after_space,
    "A121": fx.A121_after_space,
    "A122": fx.A122_after_space,
    "A067": fx.A067_after_space,
    "A078": fx.A078_after_space,
    "A114": fx.A114_after_space,
    "A119": fx.A119_after_space,
    "A138": fx.A138_after_space,
    "A155": fx.A155_after_space,
    "B047": fx.B047_after_space,
    "B056": fx.B056_after_space,
    "B062": fx.B062_after_space,
    "B077": fx.B077_after_space,
    "B091": fx.B091_after_space,
    "B108": fx.B108_after_space,
    "B121": fx.B121_after_space,
    "B142": fx.B142_after_space,
    "B156": fx.B156_after_space,
    "B166": fx.B166_after_space,
    "A024": fx.A024_after_space,
    "A056": fx.A056_after_space,
    "A092": fx.A092_after_space,
    "A108": fx.A108_after_space,
    "A147": fx.A147_after_space,
    "B019": fx.B019_after_space,
    "B087": fx.B087_after_space,
}
AFTER_ANY_SPACE = {
    "A050": fx.A050_after_any,
    "A077": fx.A077_after_any,
    "A128": fx.A128_after_any,
    "A142": fx.A142_after_any,
    "A150": fx.A150_after_any,
    "A154": fx.A154_after_any,
    "A156": fx.A156_after_any,
    "A158": fx.A158_after_any,
    "A159": fx.A159_after_any,
    "A160": fx.A160_after_any,
    "A162": fx.A162_after_any,
}
AFTER_PLAY = {
    "A019": fx.A019_after_play,
    "A086": fx.A086_after_play,
    "A102": fx.A102_after_play,
    "B019": fx.B019_after_play,
    "B068": fx.B068_after_play,
    "B136": fx.B136_after_play,
    "B163": fx.B163_after_play,
    "B164": fx.B164_after_play,
    "A003": fx.A003_after_play,
    "A013": fx.A013_after_play,
    "A027": fx.A027_after_play,
    "A036": fx.A036_after_play,
    "A054": fx.A054_after_play,
    "A077": fx.A077_after_play,
    "A096": fx.A096_after_play,
    "A039": fx.A039_after_play,
    "A040": fx.A040_after_play,
    "A135": fx.A135_after_play,
    "A136": fx.A136_after_play,
    "A144": fx.A144_after_play,
    "A010": fx.A010_after_play,
    "A011": fx.A011_after_play,
    "A022": fx.A022_after_play,
    "A001": fx.A001_after_play,
    "A002": fx.A002_after_play,
    "A004": fx.A004_after_play,
    "A020": fx.A020_after_play,
    "A047": fx.A047_after_play,
    "A060": fx.A060_after_play,
    "A089": fx.A089_after_play,
    "A139": fx.A139_after_play,
    "A005": fx.A005_after_play,
    "A006": fx.A006_after_play,
    "A007": fx.A007_after_play,
    "A008": fx.A008_after_play,
    "A057": fx.A057_after_play,
    "A009": fx.A009_after_play,
    "A033": fx.A033_after_play,
    "A044": fx.A044_after_play,
    "A069": fx.A069_after_play,
    "A112": fx.A112_after_play,
    "A117": fx.A117_after_play,
    "A121": fx.A121_after_play,
    "A125": fx.A125_after_play,
    "A134": fx.A134_after_play,
    "B002": fx.B002_after_play,
    "B008": fx.B008_after_play,
    "B016": fx.B016_after_play,
    "B025": fx.B025_after_play,
    "B033": fx.B033_after_play,
    "B045": fx.B045_after_play,
    "B066": fx.B066_after_play,
    "B074": fx.B074_after_play,
    "B089": fx.B089_after_play,
    "B102": fx.B102_after_play,
    "B123": fx.B123_after_play,
    "A016": fx.A016_after_play,
    "A165": fx.A165_after_play,
    "B084": fx.B084_after_play,
}
AFTER_OCCUPATION = {
    "B025": fx.B025_after_occupation,
}
BEFORE_OCCUPATION = {
    "B109": fx.B109_before_occupation,
}
AFTER_IMPROVEMENT = {
    "A041": fx.A041_after_improvement,
    "A055": fx.A055_after_improvement,
    "A131": fx.A131_after_improvement,
}
AFTER_ROUND_START = {
    "A096": fx.A096_after_round_start,
    "A081": fx.A081_after_round_start,
    "A049": fx.A049_after_round_start,
    "A076": fx.A076_after_round_start,
    "B057": fx.B057_after_round_start,
    "B114": fx.B114_after_round_start,
    "B118": fx.B118_after_round_start,
    "B089": fx.B089_after_round_start,
    "A090": fx.A090_after_round_start,
    "B097": fx.B097_after_round_start,
    "B163": fx.B163_after_round_start,
}
AFTER_HARVEST = {
    "A064": fx.A064_after_harvest,
    "A104": fx.A104_after_harvest,
    "A106": fx.A106_after_harvest,
    "A118": fx.A118_after_harvest,
    "A112": fx.A112_after_harvest,
    "B039": fx.B039_after_harvest,
    "B050": fx.B050_after_harvest,
    "B061": fx.B061_after_harvest,
}
AFTER_HARVEST_END = {
    "A145": fx.A145_after_harvest_end,
}
BEFORE_SOW = {
    "A065": fx.A065_before_sow,
}
AFTER_SOW = {
    "A079": fx.A079_after_sow,
}
AFTER_PLOW = {
    "A105": fx.A105_after_plow,
}
AFTER_ANIMALS = {
    "A153": fx.A153_after_animals,
}
BEFORE_RETURN_HOME = {
    "A141": fx.A141_before_return_home,
    "A157": fx.A157_before_return_home,
    "A100": fx.A100_before_return_home,
    "A152": fx.A152_before_return_home,
    "A035": fx.A035_before_return_home,
    "A151": fx.A151_before_return_home,
    "A127": fx.A127_before_return_home,
}
AFTER_BAKE = {
    "A030": fx.A030_after_bake,
}
AFTER_STABLES = {
    "A043": fx.A043_after_stables,
    "A074": fx.A074_after_stables,
}
AFTER_ROOMS = {
    "A110": fx.A110_after_rooms,
    "A111": fx.A111_after_rooms,
    "A014": fx.A014_after_rooms,
    "A093": fx.A093_after_rooms,
    "A021": fx.A021_after_rooms,
}
AFTER_RENOVATE = {
    "A037": fx.A037_after_renovate,
    "A045": fx.A045_after_renovate,
    "A110": fx.A110_after_renovate,
    "A120": fx.A120_after_renovate,
    "B016": fx.B016_after_renovate,
    "B107": fx.B107_after_renovate,
}
BONUS_ON_BAKE = {
    "baker": baker_on_bake,
    "A063": fx.A063_on_bake,
}
BONUS_ON_SCORE = {
    "A031": fx.A031_on_score,
    "A038": fx.A038_on_score,
    "A098": fx.A098_on_score,
    "A099": fx.A099_on_score,
    "A101": fx.A101_on_score,
    "A133": fx.A133_on_score,
    "A134": fx.A134_on_score,
    "B039": fx.B039_on_score,
    "B099": fx.B099_on_score,
    "A032": fx.A032_on_score,
    "B098": fx.B098_on_score,
}
EXTRA_PASTURE = {
    "A012": fx.A012_pasture_capacity,
}
FENCE_DISCOUNT = {
    "A088": fx.A088_fence_discount,
}
FENCE_BUDGET = {
    "A016": fx.A016_fence_budget,
}
PAY_FENCE = {
    "A016": fx.A016_pay_fence,
}
MINOR_COST = {
    "A020": fx.A020_cost,
    "B036": fx.B036_cost,
}
AFTER_RETURN_HOME = {
    "A165": fx.A165_after_return_home,
    "A053": fx.A053_after_return_home,
    "A054": fx.A054_after_return_home,
    "A070": fx.A070_after_return_home,
    "A029": fx.A029_after_return_home,
    "A058": fx.A058_after_return_home,
    "A084": fx.A084_after_return_home,
}
AFTER_FENCE = {
    "A068": fx.A068_after_fence,
    "A083": fx.A083_after_fence,
    "A034": fx.A034_after_fence,
}
SHARE_SPACE = {
    "A026": fx.A026_share,
    "A028": fx.A028_share,
    "A094": fx.A094_share,
}
REENTER_SPACE = {
    "A025": fx.A025_reenter,
    "A094": fx.A094_share,
    "A130": fx.A130_reenter,
}
KEEP_TURN = {
    "B024": fx.B024_keep_turn,
    "A094": fx.A094_keep_turn,
}
EXTRA_HOUSE = {
    "A086": fx.A086_house,
}
EXTRA_FAMILY = {
    "B010": fx.B010_family,
    "A010": fx.A010_family,
    "A085": fx.A085_family,
    "A127": fx.A127_family,
}
EXTRA_KIND = {
    "A011": fx.A011_kind,
    "A148": fx.A148_kind,
}
MINOR_ONLY_SPACE = {
    "A010": {"major_or_minor", "renovation"},
}
PAY_OCCUPATION = {
    "A028": fx.A028_pay,
}
SHARED_SCORE = {
    "B136": fx.B136_shared_score,
    "A135": fx.A135_shared_score,
    "A136": fx.A136_shared_score,
}
AFTER_ANY_ROOMS = {
    "B163": fx.B163_after_any_rooms,
}
AFTER_ANY_FENCE = {
    "A144": fx.A144_after_fence,
}
AFTER_ANY_PLOW = {
    "A144": fx.A144_after_plow,
}
AFTER_HARVEST_CROPS = {
    "A059": fx.A059_after_harvest_crops,
    "A061": fx.A061_after_harvest_crops,
}
AFTER_HARVEST_FEED = {
    "A062": fx.A062_after_harvest_feed,
}
BEFORE_HARVEST = {
    "A166": fx.A166_before_harvest,
}
AFTER_GAIN = {
    "A048": fx.A048_after_gain,
}
AFTER_USED_CELLS = {
    "A073": fx.A073_after_used,
}
REPLACE_BAKE = {
    "A097": fx.A097_replace_bake,
}
AFTER_CELLS_USED = {
    "A040": fx.A040_after_cells,
}
CARD_SPACE = {
    "A039": fx.A039_use,
    "A162": fx.A162_use,
}
BEFORE_OTHER_SOW = {
    "A132": fx.A132_before_other_sow,
}
