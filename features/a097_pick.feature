Feature: A097 新生可指定要免費打出的職業
  烤麵包時可改打一張免費職業、不烤。
  沒指定時仍打手上第一張。指定時打那張。

  Scenario: 指定打 A117 時 A116 留在手上
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 sow_and_or_bake
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A097
    And 玩家 1 已有壁爐
    And 玩家 1 身上有 1 小麥
    And 玩家 1 的職業手牌改為 A116、A117
    And 玩家 1 下次 A097 打 A117
    And 玩家 1 下次烤麵包只烤 1 小麥
    And 玩家 1 放置工人到 sow_and_or_bake
    Then 上次放置應成功
    And 玩家 1 的職業手牌應包含 A116
