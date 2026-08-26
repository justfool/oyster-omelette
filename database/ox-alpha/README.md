# ox-alpha 基本盒翻譯

譯者：**ox-alpha**（2026-08-26）。

來源：

- 英文卡文以 `database/agricola-database.csv` 的 **Revised** 版 Deck A／B 欄為母本（Deck+Number 對應卡號，Number 無前導零）。
- 卡名沿用 `src/oyster_omelette/decks/base.py` 的 `name_zh`（現行顯示名，不另譯）。
- 費用、勝利點數、先決條件、傳遞、人數等欄位取自同一批 `Card` 定義；先決條件中英對照沿用 `tui/card_widget.py` 的 `PREREQ_ZH`。
- 用語一律遵守 `database/翻譯用語.md`（Wood=木頭、Clay=磚頭、Grain=小麥……）。

| 內容 | 說明 |
|---|---|
| `text/` | 基本盒 96 張（A 48＋B 48），一卡一份 JSON，檔名是卡號 |
| `check.py` | 一次性驗證腳本：欄位齊全、禁詞自查 |

格式仿 `database/ugg/text/`：JSON 內 `卡片ID` 保留星號（如 `A016*`），檔名因 Windows 限制不含星號。職業卡沒有「先決條件／費用」，改放「人數」。

重新驗證：

```powershell
uv run python database/ox-alpha/check.py
```
