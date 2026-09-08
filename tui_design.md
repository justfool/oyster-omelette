# TUI 設計規範

後續改畫面、接新選擇點、換 AI 動手之前先讀這份。

進度與功能完成度寫在 `TODO.txt`，不寫這裡。怎麼跑、快捷鍵表見 `README.md`。領域規則見 `AGENTS.md`。畫面中文對齊 `database/翻譯用語.md`。

`agricola_tui_spec.md` 是 2026-08-23 experiment 分支的草稿，**已作廢**。那份把 `M` 當主要發展、主發用 2×5 modal、行動板在左側——都跟現況相反。不要再照那份做。

整理來源：`AGENTS.md` 定案、8/21～8/24 review、8/17～8/27 實際踩過的顯示與按鍵問題。

---

## 該做

### 領域與畫面分開

- 規則只在 `src/oyster_omelette/`（不含 `tui/`）。TUI **完全不重寫規則**。
- TUI 只做：畫狀態、收按鍵、組一份 picks／plan、呼叫領域函式、把 `PlaceResult` 顯示成提示。
- 資源夠不夠、格子合不合法、卡能不能打，一律讓領域回 `PlaceResult`。不要在 Textual 裡複製「小麥當 1 食」「這張卡付不起」。
- 領域先落地、TUI 後接。commit 若只做 picks，註明「TUI 這次沒接」即可。
- 該段不需要顯示就別動畫面。

### 佈局

- **行動板在正中**，是可 focus 的格子，不是右側文字清單。
- 上面固定區（2 人 10 格；3／4 人加格也在這），下面回合卡區。
- 固定區一行最多十格。回合卡單排 14 格；收成回合用邊框顏色標示，不換行。
- 農場平常在右側迷你圖。按 `M` 或需要選格的行動才開 3×5 大圖。
- 資源列分組：建材／作物／動物／農夫／卡片。
- 下方狀態列是「目前選取」＋「剛才動作」，不是一長串 log。完整記錄用 F8。
- 未翻開回合卡只顯示背面，不洩漏卡名。上帝模式（`G`）才看得到名稱。

### 按鍵

| 用途 | 鍵 | 不要改成 |
| --- | --- | --- |
| 選行動格 | 方向鍵、Tab／Shift+Tab | 不要用 Tab 換上帝操作者 |
| 放工人／確認格 | Enter 或空白 | 圍籬／馬廄／多間房大圖裡，空白改為標記 |
| 取消／關 modal | Esc | — |
| 格子說明 | I 或 D | — |
| 準備／回家 | P／R | 收成回合回家後，R 改為這位玩家自動收成 |
| 手動收成 | H | 不要跟 S 計分搶；每位玩家自己選 R 自動或 H 手動 |
| 計分表 | S | — |
| 職業／次要手牌 | C／V | 唯讀，含已打出 |
| 隨時發動的卡 | U | A071 清田鏟、B104 夢羊人 |
| 主要發展供應 | J | **不是 M** |
| 農場大圖 | M | **不是主要發展** |
| 上帝模式 | G | — |
| 上帝換操作者 | N | 不要用 Tab |
| 主題 | T | — |
| 遊戲記錄 | F8 | — |
| 除錯軌跡 | F9 | — |
| 數字／字母 | 備援對應行動格；選單裡是快選 | `m`／`p`／`r` 等畫面快捷鍵不能當行動格備援。快選：1–9、0（第 10 項）、之後 A–Z |

方向鍵在農場大圖時走格子本身的 binding，不要跟主畫面搶 up／down。選農場格時用 `FarmScreen` modal，避免 I／C／Q 等主畫面鍵漏進來。

### 選擇怎麼接領域

官方給選擇的地方，引擎可以自動，也可以讓玩家改。**不要做兩套規則，也不要 Choice 框架。**

- Enter 不開選單＝整包預設（`picks=None`）。
- 開選單＝先算出預設方案給玩家改，確認後整份送進領域。
- 指定農場格時，領域預設只做那一格（`continue_expand`／`continue_fence` 為 False）。要繼續用材料在 picks 設 True。TUI **不要自己覆蓋**這項；寫在 `default_space_picks`。
- 單一動作（放工人）用 `place_worker(..., picks=)`。整批動作（收成）先塞 `game.feed_plans` 等欄位，`harvest()` 讀完清空。
- 卡文「可以」：預設付得起就做；要跳過就標 `skip_cards` 或對應 picks 欄位。
- 每回合不要強制彈一堆選單。只在玩家走進那格、或按 H 收成選單時才問。
- 缺哪個選擇再加哪個 picks 欄位，不要一次做齊。picks 型別跟格子家族不符回 `wrong_picks`。

### Modal

複雜選擇一律用 Modal，不要在主畫面擠一排按鈕。

現況該用哪一種：

| 情境 | 用 | 不要用 |
| --- | --- | --- |
| 職業／主發／次發選卡、C／V／J 看牌 | `CardListModal` 骨架（左清單＋右詳情） | 2×5 主要發展格子（已移除） |
| 做法／餵食／烤幾顆／要不要跳過卡效／次要替代費用 | `ChoiceScreen` | 在主畫面重做一份選單 |
| 選農場格、圍籬／房／馬廄多格標記 | `FarmScreen` | 主畫面 inline 大圖兼選格（主畫面 binding 會漏進來） |
| 計分、遊戲記錄 | 各自的 modal | — |
| 收成跑完 | `HarvestSummaryScreen` 看這次變化 | 不要只靠狀態列一句話；第 14 回合先摘要再結算 |
| 第 14 回合收成後 | `ScoreScreen(final=True)` 標題「結算」 | 不要讓 Enter／點擊立刻關掉；L 把 game.log 與計分存成 `logs/oyster-時間.txt` |

選卡清單：費用或前提不足灰階不可選。主發與次發用分隔行分開，分隔行不佔快捷編號。主發不帶 emoji。詳情 `L` 切中／EN，預設中文。

`CardListModal` 子類（手牌／供應）要設 `SCOPED_CSS = False`，否則 CSS 套不到、modal 不會置中。

唯讀瀏覽（C／V／J）：Enter 只關閉、不選卡。Modal 開著時其他畫面的快捷鍵沒反應是預期行為，先 Esc。

### 農場大圖

- 選格才開 modal；`M` 展開的 inline 大圖只給看，不當選格。
- 牧場格用**虛線黃框**標示，不要在格內再放牧場 emoji。
- 合法格用綠框，不要用括號包內容。
- 迷你圖每格固定 2 欄寬。空格用全形「．」，不要半形「.」或「·」（會跟 🏠 對不齊）。
- 田上種的作物用小麥／蔬菜圖示加顆數，不要只顯示空田。
- 房子格不顯示還沒派出的家人數字。
- 牧場上的馬廄小圖要看得出（用馬廄圖示）。
- 多格標記（圍籬、馬廄、多間房）：空白鍵標記／取消，Enter 送出集合；沒標記就用游標那一格。
- Modal 要置中；提示列跟格線包在同一個容器，才會跟著走。

### 卡片

- 通用 `CardWidget`，約 30×10，還原實體卡樣子。不要每種卡自己畫一套。
- 卡文中文來自 UGG（`card_text_data.py`，由 `database/gen_card_text.py` 產生），英文來自 CSV 修訂版。不要手寫一張卡一份說明檔。
- 畫面中文對齊 BGA，先查 `database/翻譯用語.md`。領域 id（`forest`、`clay`、`fireplace_2`）不准改。
- 同名兩張火爐／壁爐：貴的加 `(*)`，不要把費用寫進名稱。

### 主題與圖示

- 圖示放 `theme.py`／`themes/*.json`。App 用自己的欄位（例如 `look`），**不要佔用 Textual 的 `theme` 屬性**（會害啟動炸掉）。
- 沒指定就用 `themes/default.json`。可用 `--theme`／`OYSTER_THEME`／JSON 覆寫。
- 工人用色點（`worker_1`…`worker_4`，預設 🔵／🔴／🟢／🟡），不要用 ZWJ 人物 emoji（會撐爆行動格）。
- 不要用帶 FE0F 的變體選擇子 emoji（超寬、框線對不齊）。
- 不同行動格不要共用同一個圖示（圍籬不要跟木頭都用 🪵）。
- 累積格上框只留一個圖示；佔用顯示工人圖示。

終端機建議 Windows Terminal。改顯示後寫測試斷言渲染字串寬度不會撐爆格子，不要只靠肉眼。

### 上帝與除錯

- `G` 才看得到未翻開回合卡名稱、手牌等隱藏資訊。
- `N` 換操作者。`Tab` 留給循環選格。
- 軌跡（`TraceLog`）是純資料，不 import Textual。`--trace 檔案` 與 F9 面板只是呼叫端。
- F8 遊戲記錄同樣：領域記 log，TUI 只渲染。

### 測試

- TUI 用 Textual `run_test`，測行為（按鍵 → 狀態），不要只截一張畫面。
- 單元測試檔名不要跟 `tests/steps/test_*.py` 撞名。
- 已綠的 feature 句子不准改。

---

## 不該做

- 規則寫進 Textual；在畫面層判斷「這張卡能不能打」「小麥算幾食」。
- TUI 覆蓋領域預設（例如有 target 還自己把 `continue_expand` 設回 True／False）。政策寫在 `default_space_picks`。
- Choice 框架、每個選擇一個 class、事件匯流排、`on_`／`emit` 當入口。
- reactive 監聽、decorator 框架、背景 worker。
- 每回合強制彈一堆選單。
- 把行動板做成右側文字清單。
- 主要發展 2×5 格子 modal（已移除；改 master-detail 列表）。
- 把 `M` 當主要發展、`Tab` 當上帝換人。
- 佔用 Textual 的 `theme` 屬性。
- ZWJ 人物圖、含 FE0F 的超寬 emoji。
- 牧場格再放牧場 emoji（用框線）。
- 另發明一套中文用詞（查 BGA 對照表）。
- 一張卡一個 UI 檔。
- 為了讓測試變綠在步驟裡重寫規則。

---

## 元件對照（現況）

| 檔 | 做什麼 |
| --- | --- |
| `tui/app.py` | 按鍵、組 picks、呼叫領域、開 modal |
| `tui/board_view.py`、`spaces.py` | 正中行動板 |
| `tui/farm_view.py` | 迷你圖、`M` 大圖、`FarmScreen` 選格 |
| `tui/goods_view.py` | 資源列 |
| `tui/card_select_view.py` | 選卡／看牌 master-detail 骨架 |
| `tui/hand_view.py`、`supply_view.py` | C／V／J 唯讀，走同一骨架 |
| `tui/choice_view.py` | 做法、餵食、烤幾顆、卡文可選 |
| `tui/card_widget.py` | 單張卡 30×10 |
| `tui/score_view.py`、`game_log_view.py`、`harvest_view.py` | 計分、F8 記錄、收成摘要 |
| `tui/debug_log.py` | 軌跡資料（不 import Textual） |
| `tui/shortcuts.py` | 快選 1–9、0、A–Z |
| `theme.py`、`themes/*.json` | 圖示與中文格名（`look`） |

新增畫面：能共用 `CardListModal`／`ChoiceScreen`／`FarmScreen` 就共用，不要再複製一份 `#*-box` CSS。
