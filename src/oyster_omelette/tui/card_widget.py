"""卡片 widget：30x10 長方形，還原實體卡樣子。

分區：
  border_title  卡號 + 名稱
  第 1 行       kind（職業／次要／主要）
  第 2 行       費用（cost）
  第 3 行       前提（prereq）
  第 4 行       打出時拿到的資源
  第 5 行       VP／旅行等屬性標籤
  底部空白讓卡有呼吸空間

主要發展格內只放費用、效果、VP —— kind／需／打出對主要沒意義。
"""

from __future__ import annotations

from textual.widgets import Static

from oyster_omelette.card_text import card_text
from oyster_omelette.cards import CARDS, Card
from oyster_omelette.majors import COSTS, POINTS
from oyster_omelette.theme import DEFAULT_THEME, MAJOR_NAMES, Theme

CARD_WIDTH = 30
CARD_HEIGHT = 10


PREREQ_ZH: dict[str, str] = {
    "1 Occupation": "1 張職業",
    "2 Occupations": "2 張職業",
    "3 Occupations": "3 張職業",
    "Exactly 2 Occupations": "剛好 2 張職業",
    "At Most 3 Occupations": "最多 3 張職業",
    "5 Sheep": "5 隻綿羊",
    "All Farmyard Spaces Used": "農場沒空地",
    "Clay or Stone House": "磚屋或石屋",
    "2 Vegetable Fields": "2 塊蔬菜農田",
    "2 Grain Fields": "2 塊小麥農田",
    "5 Clay in Supply": "供應剩 5 磚頭",
    "Person on Fishing": "釣魚有人",
    "At Least 4 Unused Farmyard Spaces": "至少 4 格空地",
    "3 Fields": "3 塊田",
    "2 Occupations and 2 Improvements": "2 張職業與 2 張發展",
    "No Grain Field": "沒有小麥田",
    "1 Animal": "1 隻動物",
    "Still in Wooden House": "仍住木屋",
    "Exactly 1 Pasture": "剛好 1 塊牧場",
    "Play in Round 7 or Later": "第 7 回合起",
    "Play in Round 5 or Before": "第 5 回合前（含）",
    "1 Unplanted Field": "1 塊空田",
    "Fireplace or Cooking Hearth": "火爐或灶",
    "Both Fireplace and Cooking Hearth": "火爐與灶都有",
    "In Wooden House with Exactly 2 Rooms": "木屋剛好 2 間房",
    "Wood in Your Supply >= Current Round": "木頭不少於目前回合",
    "Baking Improvement": "有烤麵包發展",
    "2 Grain in Your Supply": "供應剩 2 小麥",
    "No Field Tiles": "沒有農田",
    "1 Pasture": "1 塊牧場",
    "2 Fields": "2 塊田",
    "At Most 7 Unused Farmyard Spaces": "最多 7 格空地",
    "At Least 1 Fence in Supply": "供應還有圍籬",
}


# 主要發展的效果短句，依卡文寫。烤具用兩行放清楚不同煮法。
MAJOR_EFFECT_ZH: dict[str, tuple[str, ...]] = {
    "fireplace_2": (
        "隨時把蔬菜／動物換食物：",
        "蔬菜 2、綿羊／野豬 2、牛隻 3。",
        "烤麵包：1 小麥 → 2 食物。",
    ),
    "fireplace_3": (
        "隨時把蔬菜／動物換食物：",
        "蔬菜 2、綿羊／野豬 2、牛隻 3。",
        "烤麵包：1 小麥 → 2 食物。",
    ),
    "hearth_4": (
        "隨時把蔬菜／動物換食物：",
        "蔬菜 3、綿羊 2、野豬 3、牛隻 4。",
        "烤麵包：1 小麥 → 3 食物。",
        "若持有火爐，可歸還火爐免費升級為壁爐。",
    ),
    "hearth_5": (
        "隨時把蔬菜／動物換食物：",
        "蔬菜 3、綿羊 2、野豬 3、牛隻 4。",
        "烤麵包：1 小麥 → 3 食物。",
        "若持有火爐，可歸還火爐免費升級為壁爐。",
    ),
    "clay_oven": (
        "烤麵包行動：",
        "1 小麥 → 5 食物（一次只用 1 小麥）。",
    ),
    "stone_oven": (
        "烤麵包行動：",
        "1 小麥 → 4 食物，最多用 2 小麥。",
    ),
    "joinery": (
        "收成可換 1 木頭 → 2 食物。",
        "終局：3/5/7 木頭 +1/2/3。",
    ),
    "pottery": (
        "收成可換 1 磚頭 → 2 食物。",
        "終局：3/5/7 磚頭 +1/2/3。",
    ),
    "basketmaker": (
        "收成可換 1 蘆葦 → 3 食物。",
        "終局：2/4/5 蘆葦 +1/2/3。",
    ),
    "well": ("接下來 5 回合回合初 +1 食物。",),
}


def _cost_bits(cost: tuple[tuple[str, int], ...], theme: Theme) -> str:
    bits = []
    for resource, amount in cost:
        icon = theme.icon(resource) or resource
        bits.append(f"{icon}{amount}")
    return " ".join(bits)


def _play_bits(card: Card, theme: Theme) -> str:
    if not (card.play_resource and card.play_amount):
        return "—"
    icon = theme.icon(card.play_resource) or card.play_resource
    return f"{icon}{card.play_amount}"


def _card_lines(card: Card, theme: Theme) -> list[str]:
    # 職業／次要不再單獨列一行類型；旅行卡在標籤列標「旅行」。
    options = [_cost_bits(card.cost, theme)]
    options.extend(_cost_bits(alt, theme) for alt in card.alts)
    cost = "／".join(bit for bit in options if bit) or "—"
    prereq = PREREQ_ZH.get(card.prereq, card.prereq) or "—"
    lines = [f"費用 {cost} / 需求 {prereq} / 打出 {_play_bits(card, theme)}"]
    tags = []
    if card.traveling:
        tags.append("旅行")
    if card.vp:
        tags.append(f"VP {card.vp:+d}")
    if card.players and card.players not in {"1+", "—", ""}:
        tags.append(f"{card.players} 人")
    lines.append("　".join(tags) if tags else "")
    return lines


def _major_lines(major_id: str, theme: Theme) -> list[str]:
    lines: list[str] = []
    costs = COSTS.get(major_id, {})
    if major_id.startswith("hearth"):
        # 壁爐可以歸還火爐（免費）或照付費用。
        bits = []
        for resource, amount in costs.items():
            icon = theme.icon(resource) or resource
            bits.append(f"{icon}{amount}")
        lines.append("費用 歸還火爐 或 " + " ".join(bits))
    elif costs:
        bits = []
        for resource, amount in costs.items():
            icon = theme.icon(resource) or resource
            bits.append(f"{icon}{amount}")
        lines.append("費用 " + " ".join(bits))
    # VP 跟職業／次發一樣放在標籤列。
    tags = []
    vp = POINTS.get(major_id, 0)
    if vp:
        tags.append(f"VP {vp:+d}")
    lines.append("　".join(tags) if tags else "")
    lines.append("")  # 費用與效果之間留一行
    lines.extend(MAJOR_EFFECT_ZH.get(major_id, ()))
    return lines


def card_detail_text(card_id: str, theme: Theme, lang: str = "zh") -> str:
    """詳情面板的完整內文：在原本欄位後接上「說明」。lang 'en' 給英文原文。"""
    card = CARDS.get(card_id)
    if card is not None:
        lines = _card_lines(card, theme)
        text = card_text(card_id, lang)
        if text:
            lines.append("")
            lines.append(f"說明（{'EN' if lang == 'en' else '中文'}）")
            lines.append(text)
        return "\n".join(lines)
    if card_id in MAJOR_NAMES:
        return "\n".join(_major_lines(card_id, theme))
    return card_id


def card_title(card_id: str, theme: Theme) -> str:
    """border_title：卡號 名稱。主要發展只有名稱、不加 emoji，跟次發並列時一致。"""
    card = CARDS.get(card_id)
    if card is not None:
        return f"{card.id} {card.name_zh}"
    return MAJOR_NAMES.get(card_id, card_id)


def card_body(card_id: str, theme: Theme) -> str:
    card = CARDS.get(card_id)
    if card is not None:
        return "\n".join(_card_lines(card, theme))
    if card_id in MAJOR_NAMES:
        return "\n".join(_major_lines(card_id, theme))
    return card_id


class CardWidget(Static):
    """通用卡牌。完整模式給 master-detail 與手牌攤開，compact 給 2×5 主要發展格。

    compact=True 時只畫「名稱＋持有者」，符合規格第 2 節的精簡顯示模式。
    owner 顯示持有者（例如「P2」）；規格第 7 節建議的屬性。
    """

    DEFAULT_CSS = f"""
    CardWidget {{
        border: round $primary;
        width: {CARD_WIDTH};
        min-width: {CARD_WIDTH};
        height: {CARD_HEIGHT};
        padding: 0 1;
        margin: 0 1 1 0;
    }}
    CardWidget.selected {{
        border: heavy $accent;
        background: $accent 15%;
    }}
    CardWidget.major {{
        border: round $success;
    }}
    CardWidget.played {{
        border: heavy $success;
        text-style: bold;
    }}
    CardWidget.compact {{
        width: 14;
        min-width: 14;
        height: 4;
    }}
    CardWidget.detail {{
        width: 1fr;
        height: auto;
        max-height: 48;
        overflow-y: auto;
    }}
    """

    def __init__(
        self,
        card_id: str,
        theme: Theme | None = None,
        *,
        selected: bool = False,
        compact: bool = False,
        detail: bool = False,
        lang: str = "zh",
        owner: str | None = None,
        played: bool = False,
    ) -> None:
        look = theme if theme is not None else DEFAULT_THEME
        classes = []
        if selected:
            classes.append("selected")
        if card_id in MAJOR_NAMES and card_id not in CARDS:
            classes.append("major")
        if compact:
            classes.append("compact")
        if detail:
            classes.append("detail")
        if played:
            classes.append("played")
        body = "" if compact else card_detail_text(card_id, look, lang)
        super().__init__(body, classes=" ".join(classes))
        self.card_id = card_id
        self.lang = lang
        title = "" if compact else card_title(card_id, look)
        if compact:
            self.border_title = card_compact_title(card_id, look, owner)
        elif played:
            self.border_title = f"✓{title}"
        else:
            self.border_title = title


def card_zh_name(card_id: str, theme: Theme) -> str:
    """卡牌短名：職業／次要取中文名，主要取中文名。給精簡卡用。"""
    card = CARDS.get(card_id)
    if card is not None:
        return card.name_zh
    return MAJOR_NAMES.get(card_id, card_id)


def card_compact_title(card_id: str, theme: Theme, owner: str | None = None) -> str:
    """精簡卡標題：名稱＋持有者。持有者是主要發展才會顯示。"""
    name = card_zh_name(card_id, theme)
    if owner:
        return f"{name}　{owner}"
    return name


__all__ = [
    "CARD_HEIGHT",
    "CARD_WIDTH",
    "CardWidget",
    "card_body",
    "card_compact_title",
    "card_detail_text",
    "card_title",
    "card_zh_name",
]
