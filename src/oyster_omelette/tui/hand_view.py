"""手牌瀏覽：C 看職業、V 看次要，用 master-detail 選卡骨架（唯讀）。

與選卡（CardSelectionModal）共用 CardListModal 的視覺與按鍵，只是
read_only：Enter 只關閉、不選卡。
"""

from __future__ import annotations

from oyster_omelette.cards import CARDS
from oyster_omelette.theme import DEFAULT_THEME, Theme
from oyster_omelette.tui.card_select_view import CardListModal, card_items


def _cost_bits(card, theme: Theme) -> str:
    if not card.cost:
        return ""
    bits = []
    for resource, amount in card.cost:
        icon = theme.icon(resource) or resource
        bits.append(f"{icon}{amount}")
    return "費 " + " ".join(bits)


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


class HandScreen(CardListModal):
    """手牌瀏覽 modal：左列表、右卡片詳情，唯讀。"""

    def __init__(self, title: str, cards: list[str], theme: Theme | None = None) -> None:
        look = theme if theme is not None else DEFAULT_THEME
        super().__init__(
            title,
            card_items(cards, look),
            look,
            read_only=True,
            on_confirm=None,
        )


__all__ = ["HandScreen", "card_line", "hand_text"]
