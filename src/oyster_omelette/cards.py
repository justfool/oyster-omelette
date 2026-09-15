"""職業與次要：卡型、打出、發牌。牌庫資料在 decks/，效果在 effects.py。"""

from dataclasses import dataclass

from oyster_omelette.effects import (
    after_improvement,
    after_play,
    before_occupation,
    bonus_on_score,
    bonus_on_take,
)
from oyster_omelette.game_log import player_index_of, record_log


@dataclass(frozen=True)
class Card:
    id: str
    name_zh: str
    kind: str  # occupation | minor
    play_resource: str = ""
    play_amount: int = 0
    traveling: bool = False
    cost: tuple[tuple[str, int], ...] = ()
    vp: int = 0
    prereq: str = ""
    players: str = "1+"
    alts: tuple[tuple[tuple[str, int], ...], ...] = ()


def occupation(
    card_id: str,
    name_zh: str,
    resource: str = "",
    amount: int = 0,
    *,
    players: str = "1+",
) -> Card:
    return Card(
        id=card_id,
        name_zh=name_zh,
        kind="occupation",
        play_resource=resource,
        play_amount=amount,
        players=players,
    )


def minor(
    card_id: str,
    name_zh: str,
    resource: str = "",
    amount: int = 0,
    *,
    traveling: bool = False,
    cost: tuple[tuple[str, int], ...] = (),
    vp: int = 0,
    prereq: str = "",
    alts: tuple[tuple[tuple[str, int], ...], ...] = (),
) -> Card:
    return Card(
        id=card_id,
        name_zh=name_zh,
        kind="minor",
        play_resource=resource,
        play_amount=amount,
        traveling=traveling,
        cost=cost,
        vp=vp,
        prereq=prereq,
        players="1+",
        alts=alts,
    )


# Card／occupation／minor 先定義完，牌庫才能引用。發牌仍用玩具卡。
from oyster_omelette.decks.artifex import ARTIFEX_CARDS
from oyster_omelette.decks.base import BASE_CARDS
from oyster_omelette.decks.toy import TOY_CARDS

_ALL_CARDS = TOY_CARDS + BASE_CARDS + ARTIFEX_CARDS
CARDS: dict[str, Card] = {card.id: card for card in _ALL_CARDS}

OCCUPATION_IDS: tuple[str, ...] = tuple(card.id for card in TOY_CARDS if card.kind == "occupation")
MINOR_IDS: tuple[str, ...] = tuple(card.id for card in TOY_CARDS if card.kind == "minor")

# 舊測試與 TUI 仍讀這兩份 dict。
OCCUPATIONS: dict[str, tuple[str, str, int]] = {
    card.id: (card.name_zh, card.play_resource, card.play_amount)
    for card in _ALL_CARDS
    if card.kind == "occupation"
}
MINORS: dict[str, tuple[str, str, int]] = {
    card.id: (card.name_zh, card.play_resource, card.play_amount)
    for card in _ALL_CARDS
    if card.kind == "minor"
}
TRAVELING_MINORS = frozenset(card.id for card in _ALL_CARDS if card.traveling)
MINOR_COSTS: dict[str, dict[str, int]] = {
    card.id: dict(card.cost) for card in _ALL_CARDS if card.cost
}


def card_name(card_id: str) -> str:
    card = CARDS.get(card_id)
    return card.name_zh if card is not None else card_id


def occupation_cost(already_played: int) -> int:
    """主格上課：遊戲第一張免費，之後 1 食。2–4 人都一樣。"""
    return 0 if already_played <= 0 else 1


def lessons_4p_cost(already_played: int) -> int:
    """4 人加格上課：遊戲中第 1、2 張職業 1 食，之後 2 食。"""
    return 1 if already_played < 2 else 2


def bonus_wood(player) -> int:
    return bonus_on_take(player, "wood")


def occupation_points(player) -> int:
    minor_vp = 0
    for card_id in player.minors_played:
        card = CARDS.get(card_id)
        if card is not None:
            minor_vp += card.vp
    return len(player.occupations_played) + minor_vp + bonus_on_score(player)


def _grant_play_goods(player, card: Card) -> None:
    if card.play_resource and card.play_amount:
        setattr(player, card.play_resource, getattr(player, card.play_resource) + card.play_amount)


def play_occupation(player, card_id: str, game=None) -> None:
    card = CARDS[card_id]
    before_occupation(game, player)
    player.occupations_hand.remove(card_id)
    player.occupations_played.append(card_id)
    _grant_play_goods(player, card)
    after_play(game, player, card_id)
    record_log(game, player_index_of(game, player), f"打出職業：{card_id} {card.name_zh}")


def _meets_prereq(player, card: Card, game=None) -> bool:
    from oyster_omelette.farmyard import CellKind

    prereq = card.prereq
    if not prereq:
        return True
    occ = len(player.occupations_played)
    if prereq == "1 Occupation":
        return occ >= 1
    if prereq == "2 Occupations":
        return occ >= 2
    if prereq == "2 Occupations and 2 Improvements":
        from oyster_omelette.card_effects import improvements_in_front

        return occ >= 2 and improvements_in_front(player) >= 2
    if prereq == "3 Occupations":
        return occ >= 3
    if prereq == "Exactly 2 Occupations":
        return occ == 2
    if prereq == "At Most 3 Occupations":
        return occ <= 3
    if prereq == "5 Sheep":
        return player.sheep >= 5
    if prereq == "All Farmyard Spaces Used":
        from oyster_omelette.scoring import unused_spaces

        return unused_spaces(player) == 0
    if prereq == "Clay or Stone House":
        return player.farm.house_material() != CellKind.WOOD_ROOM
    if prereq == "2 Vegetable Fields":
        from oyster_omelette.card_effects import veg_fields

        return veg_fields(player) >= 2
    if prereq == "2 Grain Fields":
        from oyster_omelette.card_effects import grain_fields

        return grain_fields(player) >= 2
    if prereq == "5 Clay in Supply":
        return player.clay >= 5
    if prereq == "At Least 4 Unused Farmyard Spaces":
        from oyster_omelette.scoring import unused_spaces

        return unused_spaces(player) >= 4
    if prereq == "3 Fields":
        return player.farm.field_count() >= 3
    if prereq == "No Grain Field":
        from oyster_omelette.card_effects import grain_fields

        return grain_fields(player) == 0
    if prereq == "1 Animal":
        from oyster_omelette.animals import animal_total

        return animal_total(player) >= 1
    if prereq == "Still in Wooden House":
        return player.farm.house_material() == CellKind.WOOD_ROOM
    if prereq == "Exactly 1 Pasture":
        from oyster_omelette.pastures import pasture_count

        return pasture_count(player.farm) == 1
    if prereq == "Play in Round 7 or Later":
        return game is not None and game.round >= 7
    if prereq == "Play in Round 5 or Before":
        return game is not None and game.round <= 5
    if prereq == "1 Unplanted Field":
        from oyster_omelette.farmyard import empty_fields

        return bool(empty_fields(player.farm))
    if prereq == "Fireplace or Cooking Hearth":
        from oyster_omelette.majors import owns

        return owns(player, "fireplace") or owns(player, "hearth") or player.has_fireplace
    if prereq == "Both Fireplace and Cooking Hearth":
        from oyster_omelette.majors import owns

        return owns(player, "fireplace") and owns(player, "hearth")
    if prereq == "In Wooden House with Exactly 2 Rooms":
        return player.farm.house_material() == CellKind.WOOD_ROOM and player.farm.room_count() == 2
    if prereq == "Wood in Your Supply >= Current Round":
        return game is not None and player.wood >= game.round
    if prereq == "Baking Improvement":
        from oyster_omelette.majors import owns

        return (
            owns(player, "fireplace")
            or owns(player, "hearth")
            or player.has_fireplace
            or any(card.endswith("oven") for card in player.majors)
            or "A060" in player.minors_played
        )
    if prereq == "2 Grain in Your Supply":
        return player.grain >= 2
    if prereq == "No Field Tiles":
        return player.farm.field_count() == 0
    if prereq == "2 Fields":
        return player.farm.field_count() >= 2
    if prereq == "At Most 7 Unused Farmyard Spaces":
        from oyster_omelette.scoring import unused_spaces

        return unused_spaces(player) <= 7
    if prereq == "At Least 1 Fence in Supply":
        from oyster_omelette.pastures import MAX_FENCES

        return player.farm.fences.used() < MAX_FENCES
    if prereq == "1 Pasture":
        from oyster_omelette.pastures import pasture_count

        return pasture_count(player.farm) >= 1
    if prereq == "Person on Fishing":
        if game is None:
            return False
        space = game.space("fishing")
        return space is not None and space.occupant == game.players.index(player)
    return True


def _apply_cost_discounts(player, costs: dict[str, int]) -> dict[str, int]:
    from oyster_omelette.effects import stone_discount, wood_discount_on_improvement

    costs = dict(costs)
    if "wood" in costs:
        costs["wood"] = max(0, costs["wood"] - wood_discount_on_improvement(player))
    if "stone" in costs:
        costs["stone"] = max(0, costs["stone"] - stone_discount(player, "minor"))
    return costs


def _minor_cost_options(player, card: Card) -> list[dict[str, int]]:
    from oyster_omelette.effects import minor_extra_cost

    extra = minor_extra_cost(player, card)
    if extra is not None:
        raw = [extra]
    else:
        raw = [dict(card.cost)]
        raw.extend(dict(alt) for alt in card.alts)
    return [_apply_cost_discounts(player, costs) for costs in raw]


def _can_pay_costs(player, costs: dict[str, int]) -> bool:
    return all(getattr(player, resource) >= amount for resource, amount in costs.items())


def _affordable_minor_costs(player, card: Card) -> list[dict[str, int]]:
    return [opt for opt in _minor_cost_options(player, card) if _can_pay_costs(player, opt)]


def _chosen_minor_cost(player, card: Card, pay: str | None = None) -> dict[str, int] | None:
    """付得起的費用方案。pay 是要付的資源（替代費用）；None 用第一個付得起的。"""
    affordable = _affordable_minor_costs(player, card)
    if not affordable:
        return None
    if pay is None:
        return affordable[0]
    for opt in affordable:
        if pay in opt:
            return opt
    return None


def can_play_minor(
    player, card_id: str, game=None, pay: str | None = None, space_id: str = ""
) -> bool:
    from oyster_omelette.effects import minor_space_allowed

    card = CARDS[card_id]
    if _chosen_minor_cost(player, card, pay) is None:
        return False
    if not minor_space_allowed(card_id, game, space_id):
        return False
    return _meets_prereq(player, card, game)


def lessons_food_cost(player, space_id: str) -> int:
    """這個上課格打職業要付的食物。3 人加格固定 2 食，4 人加格遞增。"""
    if space_id == "lessons_3p":
        return 2
    if space_id == "lessons_4p":
        return lessons_4p_cost(len(player.occupations_played))
    return occupation_cost(len(player.occupations_played))


def can_play_occupation(player, card_id: str, game=None, space_id: str = "lessons") -> bool:
    """職業在手牌、付得起這個上課格的費用、且符合前提才可打。"""
    if card_id not in player.occupations_hand:
        return False
    card = CARDS.get(card_id)
    if card is None:
        return False
    from oyster_omelette.effects import can_afford_occupation

    if not can_afford_occupation(player, space_id):
        return False
    return _meets_prereq(player, card, game)


def play_minor(player, card_id: str, game=None, pay: str | None = None) -> None:
    if not can_play_minor(player, card_id, game, pay):
        return
    card = CARDS[card_id]
    costs = _chosen_minor_cost(player, card, pay)
    if costs is None:
        return
    for resource, amount in costs.items():
        setattr(player, resource, getattr(player, resource) - amount)
    player.minors_hand.remove(card_id)
    player.just_played_minor = True
    _grant_play_goods(player, card)
    record_log(game, player_index_of(game, player), f"打出次要發展：{card_id} {card.name_zh}")
    after_play(game, player, card_id)
    if not card.traveling:
        player.minors_played.append(card_id)
    after_improvement(game, player)
    if card.traveling:
        if game is None or getattr(game, "solo", False) or len(game.players) < 2:
            return
        index = game.players.index(player)
        nxt = game.players[(index + 1) % len(game.players)]
        nxt.minors_hand.append(card_id)


def _deal(ids: tuple[str, ...], player_count: int) -> list[list[str]]:
    deck = list(ids) * 4
    hands = []
    start = 0
    for _ in range(player_count):
        hands.append(deck[start : start + 7])
        start += 7
    return hands


def _players_ok(mark: str, player_count: int) -> bool:
    if mark in {"", "1+", "—"}:
        return True
    if mark == "3+":
        return player_count >= 3
    if mark in {"4+", "4"}:
        return player_count >= 4
    return True


def _base_ids(kind: str, player_count: int) -> list[str]:
    from oyster_omelette.decks.base import BASE_CARDS

    ids = []
    for card in BASE_CARDS:
        if card.kind != kind:
            continue
        if kind == "occupation" and not _players_ok(card.players, player_count):
            continue
        ids.append(card.id)
    return ids


def _deal_unique(ids: list[str], player_count: int, rng) -> list[list[str]]:
    deck = list(ids)
    rng.shuffle(deck)
    need = player_count * 7
    if len(deck) < need:
        raise ValueError("基本盒可發的卡不夠每人 7 張")
    hands = []
    start = 0
    for _ in range(player_count):
        hands.append(deck[start : start + 7])
        start += 7
    return hands


def parse_hand_spec(text: str) -> list[list[str]]:
    """'A004,A007;A008' → 玩家 1 兩張、玩家 2 一張。空段表示那位不改。"""
    if not text.strip():
        return []
    return [
        [card_id.strip() for card_id in part.split(",") if card_id.strip()]
        for part in text.split(";")
    ]


HAND_SIZE = 7


def unused_deal_ids(dealt: list[list[str]], kind: str, player_count: int, source: str) -> list[str]:
    """發完後還沒發出去的同種類卡，給指定手牌補滿用。"""
    used = {card_id for hand in dealt for card_id in hand}
    if source == "base":
        pool = _base_ids(kind, player_count)
    elif kind == "occupation":
        pool = list(OCCUPATION_IDS)
    else:
        pool = list(MINOR_IDS)
    return [card_id for card_id in pool if card_id not in used]


def overlay_hands(
    dealt: list[list[str]],
    specified: list[list[str]],
    kind: str,
    extra_ids: list[str] | None = None,
) -> list[list[str]]:
    """指定卡放手牌最前，其餘用已發／未發的牌補滿 7 張。空清單那位維持原發牌。"""
    if len(specified) > len(dealt):
        raise ValueError("指定的手牌玩家數超過本局人數")
    kind_zh = "職業" if kind == "occupation" else "次要發展"
    taken: set[str] = set()
    specs: list[list[str]] = []
    for hand in specified:
        if len(hand) > HAND_SIZE:
            raise ValueError("每人最多 7 張")
        cleaned = []
        for card_id in hand:
            card = CARDS.get(card_id)
            if card is None or card.kind != kind:
                raise ValueError(f"{card_id} 不是{kind_zh}")
            if card_id in taken:
                raise ValueError(f"{card_id} 重複指定")
            taken.add(card_id)
            cleaned.append(card_id)
        specs.append(cleaned)
    while len(specs) < len(dealt):
        specs.append([])

    pool = [card_id for hand in dealt for card_id in hand if card_id not in taken]
    seen = set(pool) | taken
    for card_id in extra_ids or []:
        if card_id not in seen:
            pool.append(card_id)
            seen.add(card_id)

    result = []
    for index, spec in enumerate(specs):
        if spec:
            hand = list(spec)
        else:
            hand = [card_id for card_id in dealt[index] if card_id not in taken]
            for card_id in hand:
                pool.remove(card_id)
        while len(hand) < HAND_SIZE:
            if not pool:
                raise ValueError("可發的卡不夠每人 7 張")
            hand.append(pool.pop(0))
        result.append(hand)
    return result


_PAY_ZH = {
    "food": "食",
    "grain": "小麥",
    "wood": "木",
    "clay": "黏",
    "reed": "蘆",
    "stone": "石",
}


def minor_pay_choices(player, card_id: str) -> list[tuple[str, str]]:
    """付得起的替代費用。(標籤, pay 資源)。不到兩種就不必問。"""
    card = CARDS[card_id]
    affordable = _affordable_minor_costs(player, card)
    if len(affordable) < 2:
        return []
    choices = []
    for opt in affordable:
        bits = "、".join(
            f"{amount} {_PAY_ZH.get(resource, resource)}" for resource, amount in opt.items()
        )
        choices.append((f"付 {bits}", next(iter(opt))))
    return choices


def deal_occupations(player_count: int, source: str = "toy", rng=None) -> list[list[str]]:
    """每人 7 張。toy：循環玩具卡。base：基本盒洗牌、依人數過濾。"""
    if source == "base":
        import random

        return _deal_unique(_base_ids("occupation", player_count), player_count, rng or random)
    return _deal(OCCUPATION_IDS, player_count)


def deal_minors(player_count: int, source: str = "toy", rng=None) -> list[list[str]]:
    if source == "base":
        import random

        return _deal_unique(_base_ids("minor", player_count), player_count, rng or random)
    return _deal(MINOR_IDS, player_count)


def use_card(player, card_id: str, choice=None) -> bool:
    """隨時效果。choice：硬瓷付的黏土數，或夢羊人要換的東西。"""
    from oyster_omelette.card_effects import use_A071, use_A102, use_B080, use_B104

    if card_id == "B080":
        return use_B080(player, int(choice))
    if card_id == "B104":
        return use_B104(player, str(choice))
    if card_id == "A071":
        return use_A071(player)
    if card_id == "A102":
        return use_A102(player)
    return False
