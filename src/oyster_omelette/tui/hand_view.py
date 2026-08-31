"""手牌瀏覽：C 看職業、V 看次要，用 master-detail 選卡骨架（唯讀）。

與選卡（CardSelectionModal）共用 CardListModal 的視覺與按鍵，只是
read_only：Enter 只關閉、不選卡。
"""

from __future__ import annotations

from oyster_omelette.cards import CARDS
from oyster_omelette.theme import DEFAULT_THEME, Theme
from oyster_omelette.tui.card_select_view import (
    PLAYED_MARK,
    CardListModal,
    card_items,
    group_header,
)


def _cost_bits(card, theme: Theme) -> str:
    options = []
    if card.cost:
        options.append(
            " ".join(
                f"{theme.icon(resource) or resource}{amount}" for resource, amount in card.cost
            )
        )
    for alt in card.alts:
        options.append(
            " ".join(f"{theme.icon(resource) or resource}{amount}" for resource, amount in alt)
        )
    if not options:
        return ""
    return "費 " + "／".join(options)


def card_line(card_id: str, theme: Theme) -> str:
    """單行摘要。ChoiceScreen preview 等地方仍用。"""
    card = CARDS.get(card_id)
    if card is None:
        return card_id
    parts = [f"{card.id} {card.name_zh}"]
    cost = _cost_bits(card, theme)
    if cost:
        parts.append(cost)
    if card.vp:
        parts.append(f"VP{card.vp:+d}")
    if card.prereq:
        parts.append(f"需 {card.prereq}")
    if card.play_resource and card.play_amount:
        icon = theme.icon(card.play_resource) or card.play_resource
        parts.append(f"打出 {icon}{card.play_amount}")
    if card.traveling:
        parts.append("旅行")
    return "　".join(parts)


def hand_text(card_ids: list[str], theme: Theme) -> str:
    """給測試與 fallback 用的純文字版。"""
    if not card_ids:
        return "（沒有卡）"
    return "\n".join(card_line(card_id, theme) for card_id in card_ids)


def browse_items(cards: list[str], played: list[str], theme: Theme) -> list[tuple[str, ...]]:
    """手牌在前、已打出在後，各用分隔行隔開。

    已打出的卡名稱加 ✓ 前綴且 enabled=False（看得到、選不走）。
    兩邊都空就只剩一列「（沒有卡）」。
    """
    items = []
    if cards:
        items.append(group_header("手牌"))
        items.extend((label, card_id, True) for label, card_id in card_items(cards, theme))
    if played:
        items.append(group_header("已打出"))
        items.extend(
            (f"{PLAYED_MARK}{label}", card_id, False)
            for label, card_id in card_items(played, theme)
        )
    if not items:
        items.append(("（沒有卡）", "", False))
    return items


class HandScreen(CardListModal):
    """手牌瀏覽 modal：左列表、右卡片詳情，唯讀。已打出的卡可瀏覽不可選。"""

    def __init__(
        self,
        title: str,
        cards: list[str],
        theme: Theme | None = None,
        *,
        played: list[str] | None = None,
    ) -> None:
        look = theme if theme is not None else DEFAULT_THEME
        super().__init__(
            title,
            browse_items(cards, played or [], look),
            look,
            read_only=True,
            on_confirm=None,
        )


__all__ = ["HandScreen", "browse_items", "card_line", "hand_text"]
