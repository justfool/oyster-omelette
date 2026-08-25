Feature: 卡牌說明（中英雙語）
   讓玩家在看手牌／選卡時能看到卡片的規則說明，預設中文，可切換成英文原文。
   中文先採用烏嘎嘎譯本，設計成獨立資料檔，之後要換 AI 重譯或自訂翻譯都能直接抽換。

  Scenario: 卡牌預設顯示中文說明
    Given 基本盒卡 A016（夯土）
    When 讀取該卡的中文說明
    Then 中文說明應為「當你打出此卡時，立即獲得1塊磚頭。當你建造柵欄時，可以支付磚頭來替代木頭。」

  Scenario: 同一張卡也保存英文原文
    Given 基本盒卡 A016（夯土）
    When 讀取該卡的英文說明
    Then 英文說明應為「When you play this card, you immediately get 1 clay. You can use clay instead of wood to build fences.」

  Scenario: 沒有翻譯資料的卡回傳空字串
    Given 一張還沒有翻譯資料的卡 A063（荷蘭風車）
    When 讀取該卡的中文說明
    Then 說明應為空字串

  Scenario: 切換語言後渲染出對應語言的說明
    Given 基本盒卡 A090（扶犁人）
    When 依中文與英文各取一次說明
    Then 中文與英文說明皆非空且互不相同
