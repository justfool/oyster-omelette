Feature: 卡文可以：烤盤等同模式可跳過
  A030／A037／A076／A118／A024／A168 卡文是「可以」，預設付得起就做。
  跳過後不發動可選效果。TUI 要在對應時機問做或跳過。

  Scenario: 烤盤預設把烤剩的 1 麥換成 2 食與 1 分
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 sow_and_or_bake
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出次要 A030
    And 玩家 1 已有主要改良 clay_oven
    And 玩家 1 身上有 2 小麥
    And 玩家 1 身上有 0 食物
    And 玩家 1 放置工人到 sow_and_or_bake
    Then 上次放置應成功
    And 玩家 1 應有 0 小麥
    And 玩家 1 應有 7 食物

  Scenario: 烤盤跳過則留下烤剩的小麥
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 sow_and_or_bake
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出次要 A030
    And 玩家 1 已有主要改良 clay_oven
    And 玩家 1 身上有 2 小麥
    And 玩家 1 身上有 0 食物
    And 玩家 1 下次跳過 A030
    And 玩家 1 放置工人到 sow_and_or_bake
    Then 上次放置應成功
    And 玩家 1 應有 1 小麥
    And 玩家 1 應有 5 食物

  Scenario: 脫穀板跳過則犁田後不烤
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出次要 A024
    And 玩家 1 已有壁爐
    And 玩家 1 身上有 1 小麥
    And 玩家 1 身上有 0 食物
    And 玩家 1 下次跳過 A024
    And 玩家 1 放置工人到 farmland
    Then 上次放置應成功
    And 玩家 1 應有 1 小麥
    And 玩家 1 應有 0 食物

  Scenario: 框鋸跳過則翻修不付木
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 renovation
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出次要 A037
    And 玩家 1 身上有 3 木
    And 玩家 1 身上有 2 黏土
    And 玩家 1 身上有 1 蘆葦
    And 玩家 1 身上有 0 小麥
    And 玩家 1 下次跳過 A037
    And 玩家 1 放置工人到 renovation
    Then 上次放置應成功
    And 玩家 1 應有 3 木
    And 玩家 1 應有 0 小麥

  Scenario: 黏土磚跳過則回合開始不換磚
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出次要 A076
    And 玩家 1 身上有 1 黏土
    And 玩家 1 身上有 1 小麥
    And 玩家 1 下次跳過 A076
    And 準備下一回合
    Then 玩家 1 應有 1 黏土
    And 玩家 1 應有 1 小麥

  Scenario: 樹園丁跳過則收成只拿免費 1 木
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出職業 A118
    And 玩家 1 身上有 6 食物
    And 玩家 1 身上有 0 木
    And 玩家 1 下次跳過 A118
    And 進行收成
    Then 玩家 1 應有 1 木
    And 玩家 1 應有 2 食物

  Scenario: 馴獸教師跳過則上課後不買羊
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A168
    And 玩家 1 身上有 0 羊
    And 玩家 1 下次跳過 A168
    And 玩家 1 放置工人到 lessons
    Then 上次放置應成功
    And 玩家 1 應有 0 羊

  Scenario: 馴獸教師上課後可付 1 食買野豬
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A168
    And 玩家 1 圍出一塊牧場
    And 玩家 1 身上有 2 食物
    And 玩家 1 身上有 0 野豬
    And 玩家 1 下次 A168 買野豬
    And 玩家 1 放置工人到 lessons
    Then 上次放置應成功
    And 玩家 1 應有 1 野豬
    And 玩家 1 應有 0 食物

  Scenario: 馴獸教師上課後可付 2 食買牛
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A168
    And 玩家 1 圍出一塊牧場
    And 玩家 1 身上有 3 食物
    And 玩家 1 身上有 0 牛
    And 玩家 1 下次 A168 買牛
    And 玩家 1 放置工人到 lessons
    Then 上次放置應成功
    And 玩家 1 應有 1 牛
    And 玩家 1 應有 0 食物
