"""主要發展供應區瀏覽：J 看全部主要發展，用 master-detail 選卡骨架（唯讀）。

與選卡共用 CardListModal 的視覺與按鍵，read_only：Enter 只關閉、不選卡。
已被拿走的卡在左列表標明持有者。
"""

from __future__ import annotations

from oyster_omelette.majors import ALL_MAJORS, COSTS, POINTS
from oyster_omelette.theme import DEFAULT_THEME, MAJOR_NAMES, Theme
from oyster_omelette.tui.card_select_view import CardListModal


def _owner_of(major_id: str, players) -> int | None:
    for index, player in enumerate(players):
        if major_id in player.majors:
            return index
    return None


def major_summary_line(major_id: str, theme: Theme, owner: int | None) -> str:
    """給 test / fallback 用的單行摘要。"""
    name = MAJOR_NAMES.get(major_id, major_id)
    icon = theme.icon(major_id)
    head = f"{icon} {name}" if icon else name
    tail_bits = [_cost_line(major_id, theme), f"VP {POINTS[major_id]:+d}"]
    tail = "　".join(tail_bits)
    if owner is not None:
        return f"{head}　{tail}　（玩家{owner + 1} 已蓋）"
    return f"{head}　{tail}"


def _cost_line(major_id: str, theme: Theme) -> str:
    bits = []
    for resource, amount in COSTS[major_id].items():
        icon = theme.icon(resource) or resource
        bits.append(f"{icon}{amount}")
    return " ".join(bits)


def supply_text(game, theme: Theme) -> str:
    lines = []
    for major_id in ALL_MAJORS:
        owner = _owner_of(major_id, game.players)
        in_supply = major_id in game.major_supply
        if owner is None and not in_supply:
            lines.append(f"─ {MAJOR_NAMES.get(major_id, major_id)}　（不在供應）")
        else:
            lines.append(major_summary_line(major_id, theme, owner))
    return "\n".join(lines)


def _supply_items(game, theme: Theme) -> list[tuple[str, str]]:
    items = []
    for major_id in ALL_MAJORS:
        owner = _owner_of(major_id, game.players)
        name = MAJOR_NAMES.get(major_id, major_id)
        label = name if owner is None else f"{name}（玩家{owner + 1} 已蓋）"
        items.append((label, major_id))
    return items


class SupplyScreen(CardListModal):
    """按 J 彈：看目前主要發展供應區，master-detail 唯讀。"""

    def __init__(self, game, theme: Theme | None = None) -> None:
        look = theme if theme is not None else DEFAULT_THEME
        super().__init__(
            "主要發展供應區",
            _supply_items(game, look),
            look,
            read_only=True,
            on_confirm=None,
        )


__all__ = ["SupplyScreen", "major_summary_line", "supply_text"]
