# 週末多 AI 協作 review

- 日期：2026-08-24
- 審核者：Claude Code（`claude-opus[1m]`）
- 範圍：`01c9321..HEAD`（master 上 50 個新 commits）+ `origin/experiment/tui-spec-refactor` 這條並行分支
- 產出 AI：Grok（4 條 Picks 擴充）、deepseek-v4-flash-0731（experiment 分支的 modal 骨架）、主對話（其餘）
- 對照 AGENTS.md 新增條款：commit 署名、rebase 不 merge、TDD 順序不可跳過

跑一次 `uv run pytest`：**514 passed**（比上輪 460 多 54 個），全綠。

---

## 一句話評估

方向對、節奏穩、單元／BDD 覆蓋跟得上。真的要點名檢討的只有兩件：**experiment 那條 branch 的統一 modal 骨架沒被拉回主線**（造成 master 上 3 個 modal 各自實作），以及 **`Picks` 已經在逼近「大平面 class」臨界**——目前 13 個欄位、跨 7 個行動場景，該考慮拆了。

其他新增都是漸進、可回滾、可測試。

---

## master 上 50 個 commits 分類

### A. Picks 擴充 4 連發（Grok）

| commit | 欄位 | 影響 |
|---|---|---|
| `3ceea11` | `sow_plants` | 播種指定田／作物、不指定走預設 |
| `6ac50f8` | `bake_grain` | 烤麵包指定顆數、預設烤光 |
| `0c8f9ed` | `cook_animals` | 住不下動物指定煮幾隻、預設有爐全煮 |
| `b2dec70` | `CraftPlan` + `breed_prefers` | 工坊可跳過、繁殖優先種 |

**做得對**：
- 都是「domain 加 optional 參數 → `None` 走 default → picks_error 擋不合法」四件套。
- 每條有 feature（`features/sow.feature:35`、`fireplace.feature:13`、`animals.feature:24`、`breeding.feature:12`、`majors.feature:16`）+ unit test（`test_sowing.py`、`test_major_rules.py`、`test_animal_housing.py`、`test_breed_rules.py`）+ steps。
- commit message 每條都寫「TUI 這次沒接」——**符合 AGENTS.md 策略模式：領域先落地、TUI 後接**。
- `_sow_plants_error`（`picks.py:113-140`）驗證乾淨：seen 去重、必須是空 FIELD、種子夠不夠。
- `bake_best(grain=None)` 與 `house_animals(cook=None)` 保留舊呼叫語意，回歸沒破。
- game state 有塞 `craft_plans`／`breed_prefers` dict、`harvest()` 用完清空（`game.py:82-230`）。

**已到臨界的地方**：**`Picks` dataclass 現在 13 個欄位**（`picks.py:6-20`）——涵蓋 lessons、meeting_place、major_or_minor、sow_and_or_bake、plow_and_or_sow、fences、farm_expansion、resource_market_3p、renovation_and_fences 這幾個各自不重疊的行動格。`sow_plants`、`bake_grain`、`cook_animals` 只被特定格用。

我在 [`reviews/2026-08-20-fixes-and-picks-design.md`](2026-08-20-fixes-and-picks-design.md#-b1-一個-picks-還是每個入口自己-dataclass-沒定案) 的 B1 就提醒過這件事。現在到了「該不該拆」的門檻——不是 blocker，但**下一個 Picks 欄位進來之前**建議先評估拆成 `PlaceWorkerPicks` 子欄位或每格自己 dataclass。

### B. TUI 手感修 6 條

- `725e2a3`（fix）：主要或次要改良列出全部主要——之前只畫前 9 項會漏卡。
- `98b1591`（fix）：選項彈窗方向鍵上下切換卡片——之前只有數字快選。
- `81fe286`（fix）：犁田大圖方向鍵改綁到農場格子本身——之前跟主畫面爭 up/down。
- `147bcd2`（fix）：換掉含 `FE0F` 的超寬 emoji——之前框線對不齊。
- `8d7788d`（fix）：工人圖示改回色點——之前 ZWJ 人物 emoji 撐爆行動格。
- `6f9a283`（fix）：圍籬回合卡改用獨立 icon——之前跟木頭都是 🪵、看不出差別。

**共同模式**：這批 fix **全部是實際跑 TUI 才踩到的顯示問題**，屬於 emoji／格子寬度／CSS 樣式的技術債。有一條就好；六條同一天出來說明**顯示規格對照** 沒有做前置設計、只能踩雷發現。以後接卡文顯示，可能會再踩一批。

**建議**：Grok／其他 AI 若之後動 TUI 顯示層，寫 unit test 檢查「渲染字串寬度不會撐爆行動格」這種靜態斷言比較穩。目前是靠肉眼看。

### C. BGA 用語對齊 5 條

- `735bd14`（docs）：畫面用詞對照表 `翻譯用語.md`（沒進 repo 只在 doc）。
- `2c14559`（feat）：TUI 用語對齊 BGA（改良 → 發展、耕 → 犁、小麥 → 小麥、蔬菜 → 蔬菜…）。
- `a761944`（feat）：3/4 人加格名對齊。
- `1daa9eb`（feat）：J 快捷鍵改叫「主要發展」。
- `c34617a`（feat）：選項快選 1-9、0、A-Z。

**做得好**：一次到位，`SPACE_NAMES`／`MAJOR_NAMES`／`PLAIN_OPTION_HINTS`／`GOOD_ZH` 都跟著改；unit test 也對齊（`test_theme.py:28` 更新）。

**沒對齊的地方**：`hand_view.card_line` 的「費」「需」「打出」「旅行」用字（`hand_view.py:23-44`）沒跟著改成「費用」「先決條件」等——這是內部提示文字，不算 BGA 用語但可以順手一致。

### D. 除錯基建（`a2b6de3`、`4203928`）

- `TraceLog` 是純 dataclass（`debug_log.py:11-55`），不 import Textual、可用檔案 sink。
- `--trace <path>` flag 把每個按鍵、action、note 寫進檔案。
- F9 開除錯面板顯示最近 60 筆。
- 165 行 test 覆蓋（`test_tui_trace.py`）。

**評語**：正是 AGENTS.md「規則不准寫進 Textual」的規範——`TraceLog` 是純資料層、`OysterOmeletteApp` 只是 caller。這是**做 TUI 過程中該有的基建**，我上輪 review 沒點名要做但 Grok/主對話自己做出來，很好。

### E. FarmScreen modal（`19916fb`）

`FarmScreen`（`farm_view.py:354-456`）把「選農場格」封成 ModalScreen。

**做得對**：之前 inline FarmGrid 展開時，`I` 說明、`C` 手牌等主畫面 binding 會漏進來（因為 FarmGrid 是 Vertical、不是 Screen）。改成 modal 之後這些 binding 被隔絕。`_refresh_farm` 特別註解「待選格交給 FarmScreen modal；這裡的 inline 大圖只服務 M 純看農場」——分工清楚。

**留意**：`FarmScreen` 內部裝 `FarmGrid` widget，但 FarmScreen 又自己實作了 `action_farm_up/down/left/right` 呼 `self.grid.move()`。**兩層 action 有點多**——`FarmGrid.check_action` 已經在 picking 模式回 True，理論上 FarmScreen 直接依賴 FarmGrid binding 就好。這是小 code smell，不改也 OK。

### F. 資料整理（`43a1cff`、`e5004d8`）

- `database/` 集中所有文本資料。
- `database/ugg/text/` 336 個 JSON——A/B 擴充加基本盒帶 `*` 的都有。每張含 `牌名`、`類型`、`先決條件`、`費用`、`是否傳遞`、`勝利點數`、`紅利分數`、`牌組`、`說明`。
- `database/ugg/fetch.py` 從網站抓、`.gitignore` 排除圖檔（19MB）。

**評語**：**資料先進倉、程式暫不接**是對的節奏。CardWidget 現在還沒讀這批 JSON——會等接卡文時再改。

**留意**：**這是接卡文的鑰匙**。我上輪 review 說「CardWidget 沒卡文效果、需要另接資料」——這條 336 張 JSON 就是那份資料。下一步該做的是 `CardWidget` 讀 `database/ugg/text/{card_id}.json` 的 `說明` 欄位，塞進格內。是明確可做的下一步。

### G. Docs 補規（`48f2211`、`67e3c82`、`95eee11`）

- rebase 不 merge
- TDD 順序：先寫測試 → 確認會紅 → 才改實作
- commit 署名 `Co-Authored-By: <model>`

**評語**：都是這輪多 AI 協作實際踩到的問題後補的規則。`Co-Authored-By` 這條特別重要——我從 commit message 才能追是哪個 AI 做的，否則 author 全是 `justf` 看不出。

---

## 🟠 experiment/tui-spec-refactor：值得看的並行分支

這條 branch 上有 8 個 commit（deepseek + 主對話），寫了個 218 行的 `agricola_tui_spec.md` TUI 規格書。**沒 merge 進 master**。

### 有什麼

1. **`CardListModal`** 共用 master-detail 骨架（`card_select_view.py`）：
   - 左列表 + 右卡片詳情
   - `read_only` 模式給 C/V 看手牌、J 看供應
   - 選卡模式給 Choice 用
   - **灰階不可選**（enabled 欄位、費用/前提不符變 `[dim]`）
2. **`agricola_tui_spec.md`**：整份 TUI 設計規格書。
3. **`sow_own_cell.feature`**：糧食生產／耕作可指定一格空田播種（新增 feature）。
4. **抽出 `MainGameScreen`**：主畫面包成獨立 Screen（讓 modal 邏輯更乾淨）。
5. **`shortcuts.py`**：`option_number`／`shortcut_index` 抽共用避免循環 import。

### 為什麼值得看

**master 現在有 3 個 modal 各自實作**：
- `ChoiceScreen`（`choice_view.py`）
- `HandScreen`（`hand_view.py`）
- `SupplyScreen`（`supply_view.py`）

三個檔各自有 `#*-box`／`#*-title`／`#*-list`／`#*-hint` 的 CSS、各自的 `action_prev/next/confirm/cancel`。**大量重複**。

`experiment` 那個 `CardListModal` 把這些共通結構抽出，read_only 給看手牌用、非 read_only 給選卡用。**這是 master-detail 骨架**，跟 `hand_view.py` 現在的 `Horizontal(*[CardWidget...])` 3 張一列不一樣——是「左列表可捲動 / 右詳情固定一張」，一次看得完 14 張手牌。

### 但沒 merge

從 commit 時間軸看，experiment 那條做到 `a6a2a75`（8/24 01:11）之後就停了。master 那邊 `c34617a` 是 8/24 05:26。**看起來 experiment 是被放棄、master 走另一路**。

### 我的建議

三選一，看 justf 的取向：

**選項 1：完全捨棄 experiment**——它是「另一種畫面設計方向」，master 現在的樣子已經穩、也全綠。experiment branch 從 remote 刪掉，收乾淨。

**選項 2：只挑 `CardListModal` 骨架搬過來**——三個 modal 統一，減 100+ 行重複 CSS。灰階不可選也順手接。`agricola_tui_spec.md` 不搬（那份規格跟 master 現在的實作已經不一致）。

**選項 3：從 experiment 分支繼續**——如果 justf 心裡是「想接近 BGA 佈局」（左行動格區 / 右玩家摘要），那 `MainGameScreen` 抽出 + 佈局重排是需要的、master 這條走不到。

**我推選 2**——最小化 experiment 的成本、換到一個具體收益（統一骨架）。選項 1 也 OK 如果覺得沒必要。

---

## 個別小疙瘩（不 blocker）

### 🟡 `card_line` 從 hand_view 匯出到 choice_view

`choice_view.py:17`：`from oyster_omelette.tui.hand_view import card_line`。

`card_line` 邏輯上不特別屬於 hand_view——它是「一張卡的單行摘要」，choice preview 也在用、experiment 那邊也在用。搬到 `card_widget.py` 或新 `card_text.py` 更合理。目前只是 import 方向有點怪、沒 bug。

### 🟡 `card_widget` 的 `MAJOR_EFFECT_ZH` 手寫、跟 `database/ugg/` 有的資料重複

10 張主要改良的效果字串直接寫死在 `card_widget.py:52-96`。`database/ugg/text/` 有 `說明` 欄位——雖然主要改良（如 fireplace_2）在 ugg 資料裡叫什麼 ID 我沒查（可能是 `MAJ01` 之類），但**接資料的路徑該規劃**，不然以後職業／次要接進來，主要改良還是走 hardcode。

### 🟡 `hand_view.py:57-62` 的 BINDINGS 有 `Binding("j", "close")` 但 hand modal 沒 J 的意義

hand modal 現在 Esc / C / V / Enter 都關掉，但沒有 `J` 綁定。**J 是主畫面開 SupplyScreen 的鍵**——如果 hand 開著時按 J，會因為 modal 吃了大部分 binding 而**沒反應**（要先 Esc 關 hand 才能 J 開 supply）。這是預期行為。**沒問題**。

*上一輪 review 過的 S1（傳遞方式差異）、S3（target-stop 政策）在 `02fda2e` 都修了——`02fda2e` 訊息「S3 指定格子預設停手，並補 S1／S4／S6」，S3 已進 `default_space_picks(target=...)` 內建判斷。* ✅

---

## 給 Grok 的一句話

4 條 Picks 擴充節奏漂亮、每條都完整（feature + unit + 註明 TUI 不接）、跟 AGENTS.md 對齊。TUI 手感 fix 那 6 條反應快、都是實際踩到。除錯基建（TraceLog）多做一點主動而正確。

**下一輪要開始注意的兩件事**：
1. **`Picks` 該拆了**——13 欄位跨 7 個場景，再多就開始難讀。上輪 B1 講過的粒度問題該落地。
2. **`experiment/tui-spec-refactor` 那條 branch 要處理**：完全捨棄／挑骨架搬回／繼續 refactor，選一個。放著會忘。

CardWidget 接 `database/ugg/text/*.json` 的 `說明` 欄位是明確下一步——資料齊了，該接就接。
