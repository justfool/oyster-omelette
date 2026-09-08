Feature: A023 採石後蓋爐要立刻烤
  A023 使用採石場後可打主要或次要，且必須花至少 1 石。
  若因此蓋出黏土爐或石爐，要跟一般「主要或次要改良」一樣立刻烤麵包。

  Scenario: 採石買到黏土爐會立刻烤 1 小麥
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 western_quarry
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A023
    And 玩家 1 身上有 3 黏土
    And 玩家 1 身上有 1 小麥
    And 玩家 1 身上有 0 食物
    And 玩家 1 放置工人到 western_quarry
    Then 上次放置應成功
    And 玩家 1 應有黏土爐
    And 玩家 1 應有 0 小麥
    And 玩家 1 應有 5 食物
