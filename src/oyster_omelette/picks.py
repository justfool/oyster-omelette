"""行動格方案。每個行動家族一個平面 dataclass；None 欄位跟自動代打，空字串表示跳過。"""

from dataclasses import dataclass, fields, replace


@dataclass
class CardPicks:
    """打卡的格：上課、聚會所、生育、主發或次發、翻修。"""

    occupation: str | None = None
    minor: str | None = None
    major: str | None = None
    bake_grain: int | None = None
    minor_pay: str | None = None
    return_fireplace: bool | None = None
    plow_cell: tuple[int, int] | None = None
    plow_cells: list[tuple[int, int]] | None = None
    stable_cell: tuple[int, int] | None = None
    buy_animal: str | None = None


@dataclass
class FieldPicks:
    """田地的格：播種且烤麵包、耕且播。"""

    sow: bool | None = None
    bake: bool | None = None
    plow: bool | None = None
    sow_plants: list[tuple[int, int, str]] | None = None
    bake_grain: int | None = None
    plow_cell: tuple[int, int] | None = None


@dataclass
class FencePicks:
    """圍籬的格：圍籬、翻修後圍籬。"""

    continue_fence: bool | None = None
    fence_after_renovate: bool | None = None
    use_clay: bool | None = None


@dataclass
class ExpandPicks:
    """農場擴建：先決定要蓋房還是馬廄，再選格。

    rooms／stables 都是 None 時沿用舊代打（房優先、剩材補一間馬廄）。
    明示 True／False 就嚴格照做：材料不夠也不會偷偷換成另一種。
    """

    continue_expand: bool | None = None
    rooms: bool | None = None
    stables: bool | None = None


@dataclass
class MarketPicks:
    """三人資源市場：拿蘆葦或石頭。"""

    market: str | None = None


@dataclass
class CookPicks:
    """動物累積格：住不下時指定煮幾隻。"""

    cook_animals: int | None = None
    place_cell: tuple[int, int] | None = None


# 任何一格的方案都會是這六種之一。
PicksLike = CardPicks | FieldPicks | FencePicks | ExpandPicks | MarketPicks | CookPicks


_CARD_SPACES = frozenset(
    {
        "lessons",
        "lessons_3p",
        "lessons_4p",
        "meeting_place",
        "family_growth",
        "family_growth_without_room",
        "major_or_minor",
        "renovation",
    }
)

_FIELD_SPACES = frozenset({"sow_and_or_bake", "plow_and_or_sow", "day_laborer"})

_FENCE_SPACES = frozenset({"fences", "renovation_and_fences"})

_EXPAND_SPACES = frozenset({"farm_expansion"})

_MARKET_SPACES = frozenset({"resource_market_3p"})

_COOK_SPACES = frozenset({"sheep", "wild_boar", "cattle"})

_FAMILY_OF_SPACE: dict[str, type] = (
    {space_id: CardPicks for space_id in _CARD_SPACES}
    | {space_id: FieldPicks for space_id in _FIELD_SPACES}
    | {space_id: FencePicks for space_id in _FENCE_SPACES}
    | {space_id: ExpandPicks for space_id in _EXPAND_SPACES}
    | {space_id: MarketPicks for space_id in _MARKET_SPACES}
    | {space_id: CookPicks for space_id in _COOK_SPACES}
)


def picks_family_error(space_id: str, picks) -> str:
    """picks 型別跟格子所屬家族不符時回 wrong_picks。"""
    family = _FAMILY_OF_SPACE.get(space_id)
    if family is not None and picks is not None and not isinstance(picks, family):
        return "wrong_picks"
    return ""


def first_playable_minor(player, game=None, space_id: str = "") -> str:
    from oyster_omelette.cards import can_play_minor

    for card_id in player.minors_hand:
        if can_play_minor(player, card_id, game, space_id=space_id):
            return card_id
    return ""


def default_space_picks(player, space, game=None, target=None, cells=None) -> PicksLike | None:
    """現在的代打：第一張付得起的牌、兩個都做、市場拿蘆葦。
    沒指定格子時擴建／圍籬把材料用完；有 target 就只做那一格。"""
    del cells
    occupation = player.occupations_hand[0] if player.occupations_hand else ""
    only_that_cell = target is not None
    if space.id in _CARD_SPACES:
        return CardPicks(occupation=occupation)
    if space.id == "sow_and_or_bake":
        return FieldPicks(sow=True, bake=True)
    if space.id == "day_laborer":
        # 日工本身不必選；FieldPicks 只為了帶 B091 的犁田格（plow_cell）。
        return FieldPicks()
    if space.id == "plow_and_or_sow":
        return FieldPicks(plow=True, sow=True)
    if space.id in _FENCE_SPACES:
        return FencePicks(continue_fence=not only_that_cell, fence_after_renovate=True)
    if space.id in _EXPAND_SPACES:
        return ExpandPicks(continue_expand=not only_that_cell)
    if space.id in _MARKET_SPACES:
        return MarketPicks(market="reed")
    if space.id in _COOK_SPACES:
        return CookPicks()
    return None


def merge_picks(auto: PicksLike | None, picks: PicksLike | None) -> PicksLike | None:
    """picks 裡不是 None 的欄位蓋掉 auto，其餘維持自動。"""
    if picks is None or auto is None:
        return auto
    overrides = {
        f.name: getattr(picks, f.name) for f in fields(picks) if getattr(picks, f.name) is not None
    }
    return replace(auto, **overrides)


def resolve_picks(
    player, space, game=None, target=None, cells=None, picks=None
) -> PicksLike | None:
    auto = default_space_picks(player, space, game, target, cells)
    return merge_picks(auto, picks)


def picks_error(player, space, picks: PicksLike | None, game=None, target=None) -> str:
    """依家族檢查方案；回錯誤代碼，空字串表示合法。"""
    if isinstance(picks, CardPicks):
        return _card_picks_error(player, space, picks, game)
    if isinstance(picks, FieldPicks):
        return _field_picks_error(player, picks, target)
    if isinstance(picks, FencePicks):
        return ""
    if isinstance(picks, ExpandPicks):
        return ""
    if isinstance(picks, MarketPicks):
        if picks.market not in {"reed", "stone"}:
            return "illegal_cell"
        return ""
    if isinstance(picks, CookPicks):
        if picks.cook_animals is not None and picks.cook_animals < 0:
            return "illegal_cell"
        return ""
    return ""


def _card_picks_error(player, space, picks: CardPicks, game=None) -> str:
    if space.id in {"lessons", "lessons_3p", "lessons_4p"}:
        if not picks.occupation or picks.occupation not in player.occupations_hand:
            return "cannot_play_occupation"
    if picks.minor:
        from oyster_omelette.cards import can_play_minor

        if picks.minor not in player.minors_hand or not can_play_minor(
            player, picks.minor, game, picks.minor_pay, space_id=space.id
        ):
            return "cannot_play_minor"
    if picks.major:
        supply = game.major_supply if game is not None else []
        from oyster_omelette.majors import can_take_major

        if not can_take_major(player, supply, picks.major, picks.return_fireplace):
            return "cannot_build_fireplace"
    if picks.bake_grain is not None and picks.bake_grain < 0:
        return "illegal_cell"
    if picks.stable_cell is not None:
        return _stable_cell_error(player, picks.stable_cell)
    return ""


def _stable_cell_error(player, cell_pos: tuple[int, int]) -> str:
    """A001 這類卡效蓋廄的指定格：要在提交前驗，否則扣了工人才在 farm.cell 炸。

    只收恰好 1 格的牧場裡的空地；越界、房間、已放廄、較大牧場都算 illegal_cell。
    """
    from oyster_omelette.farmyard import CellKind
    from oyster_omelette.pastures import find_pastures

    row, col = cell_pos
    try:
        cell = player.farm.cell(row, col)
    except IndexError:
        return "illegal_cell"
    if cell.kind != CellKind.EMPTY or cell.stable:
        return "illegal_cell"
    for group in find_pastures(player.farm):
        if (row, col) in group:
            return "" if len(group) == 1 else "illegal_cell"
    return "illegal_cell"


def _field_picks_error(player, picks: FieldPicks, target=None) -> str:
    if picks.sow and picks.sow_plants is not None:
        upcoming = set()
        if picks.plow:
            if picks.plow_cell is not None:
                upcoming.add(picks.plow_cell)
            if target is not None:
                upcoming.add(target)
        return _sow_plants_error(player, picks.sow_plants, upcoming)
    if picks.bake and picks.bake_grain is not None and picks.bake_grain < 0:
        return "illegal_cell"
    if picks.plow_cell is not None:
        from oyster_omelette.farmyard import can_place_field

        row, col = picks.plow_cell
        if not can_place_field(player.farm, row, col):
            return "illegal_cell"
    return ""


def _sow_plants_error(
    player, plants: list[tuple[int, int, str]], upcoming: set[tuple[int, int]] | None = None
) -> str:
    from oyster_omelette.farmyard import CellKind, can_place_field

    coming = upcoming or set()
    seen: set[tuple[int, int]] = set()
    grain_need = 0
    vegetable_need = 0
    for plant in plants:
        if len(plant) != 3:
            return "illegal_cell"
        row, col, crop = plant
        if crop not in {"grain", "vegetable"}:
            return "illegal_cell"
        try:
            cell = player.farm.cell(row, col)
        except IndexError:
            return "illegal_cell"
        empty_field = cell.kind == CellKind.FIELD and cell.crop_count == 0
        will_plow = (row, col) in coming and can_place_field(player.farm, row, col)
        if not empty_field and not will_plow:
            return "illegal_cell"
        if (row, col) in seen:
            return "illegal_cell"
        seen.add((row, col))
        if crop == "grain":
            grain_need += 1
        else:
            vegetable_need += 1
    if grain_need > player.grain or vegetable_need > player.vegetable:
        return "cannot_sow"
    return ""


_COST_ZH = {"clay": "磚", "wood": "木", "reed": "蘆", "stone": "石"}


def _label(card_id: str) -> str:
    from oyster_omelette.cards import CARDS
    from oyster_omelette.theme import MAJOR_NAMES

    card = CARDS.get(card_id)
    if card is not None:
        return card.name_zh
    return MAJOR_NAMES.get(card_id, card_id)


def _major_label(major_id: str, player=None) -> str:
    from oyster_omelette.majors import COSTS, owns
    from oyster_omelette.theme import MAJOR_NAMES

    name = MAJOR_NAMES.get(major_id, major_id)
    if major_id.startswith("hearth") and player is not None and owns(player, "fireplace"):
        return f"{name}（歸還火爐）"
    costs = COSTS.get(major_id, {})
    if not costs:
        return name
    bits = [f"{amount}{_COST_ZH.get(resource, resource)}" for resource, amount in costs.items()]
    return f"{name} {' '.join(bits)}"


def space_options(game, player, space_id: str):
    """給畫面列選項。第一項是預設。空清單表示這格不必選。"""
    from oyster_omelette.cards import can_play_minor

    if space_id in {"lessons", "lessons_3p", "lessons_4p"}:
        return [
            (_label(card_id), CardPicks(occupation=card_id)) for card_id in player.occupations_hand
        ]
    if space_id in {"meeting_place", "family_growth", "family_growth_without_room"}:
        options = [("不打次要發展", CardPicks(minor=""))]
        for card_id in player.minors_hand:
            if can_play_minor(player, card_id, game, space_id=space_id):
                options.append((_label(card_id), CardPicks(minor=card_id)))
        playable = [item for item in options if item[1].minor]
        if not playable:
            return []
        default = playable[0]
        rest = [item for item in options if item is not default]
        return [default, *rest]
    if space_id in {"major_or_minor", "renovation"}:
        options: list[tuple[str, CardPicks]] = []
        supply = game.major_supply if game is not None else []
        for major_id in supply:
            options.append((_major_label(major_id, player), CardPicks(major=major_id, minor="")))
        for card_id in player.minors_hand:
            if can_play_minor(player, card_id, game, space_id=space_id):
                options.append((_label(card_id), CardPicks(major="", minor=card_id)))
        if space_id == "renovation":
            options.append(("只翻修", CardPicks(major="", minor="")))
        return options
    if space_id == "sow_and_or_bake":
        return [
            ("播種且烤麵包", FieldPicks(sow=True, bake=True)),
            ("只播種", FieldPicks(sow=True, bake=False)),
            ("只烤麵包", FieldPicks(sow=False, bake=True)),
        ]
    if space_id == "plow_and_or_sow":
        return [
            ("耕且播", FieldPicks(plow=True, sow=True)),
            ("只耕", FieldPicks(plow=True, sow=False)),
            ("只播", FieldPicks(plow=False, sow=True)),
        ]
    if space_id == "resource_market_3p":
        return [
            ("蘆葦與食物", MarketPicks(market="reed")),
            ("石頭與食物", MarketPicks(market="stone")),
        ]
    if space_id == "renovation_and_fences":
        return [
            ("翻修後建造柵欄", FencePicks(fence_after_renovate=True)),
            ("只翻修", FencePicks(fence_after_renovate=False)),
        ]
    return []
