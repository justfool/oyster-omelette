# gemini 基本盒翻譯

譯者：**Gemini 3.7 Flash (2026-09-01)**

對照與來源：
- 烏嘎嘎位於 `database/ugg/`。
- ox-alpha 位於 `feat/oxalpha-card-text` 的 `database/ox-alpha/`。
- grok 4.6 位於 `feat/grok-card-text` 的 `database/grok/`。
- 本分支為獨立翻譯之基本盒 96 張卡牌（A 48 + B 48）。

翻譯規範與來源依據：
- 英文卡文以 `database/agricola-database.csv` 的 **Revised** 版 Deck A／B 欄為母本。
- 卡名沿用 `src/oyster_omelette/decks/base.py` 的 `name_zh`。
- 費用、先決條件、傳遞、人數等欄位取自 `Card` 定義；先決條件中英對照沿用 `tui/card_widget.py` 的 `PREREQ_ZH`。
- 用語嚴格遵守 `database/翻譯用語.md`。

| 內容 | 說明 |
|---|---|
| `text/` | 基本盒 96 張卡牌，一卡一份 JSON，檔名為卡號（如 `A002.json`） |
| `generate.py` | 產出與更新 96 張卡牌翻譯 JSON 的腳本 |
| `check.py` | 欄位完整度、格式及禁詞檢查腳本 |

## 翻譯風格與特點

- **對齊 BGA 與畫面格名**：使用「臨時工」、「犁田」、「糧食生產」、「自然生育」（含迫切生育）、「羊市場」、「豬市場」、「牛市場」、「賣藝」、「建材市場」等。
- **嚴謹區分階段與術語**：使用「回家階段」、「工作階段」、「農田階段」、「累積格」、「回合空間」、「農場格」、「供應區」、「紅利分數」。
- **台灣繁體中文量詞標準**：食物用「份」、木頭與蘆葦用「根」、磚頭與石頭用「塊」、小麥用「顆」、蔬菜用「份」、綿羊用「隻」、野豬與牛隻用「頭」。
- 旅行卡傳遞屬性記錄於「是否傳遞」欄位，卡文保持精簡清晰。

## 重新產出與驗證

```powershell
uv run python database/gemini/generate.py
uv run python database/gemini/check.py
```
