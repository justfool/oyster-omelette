Feature: A095 釣者可指定要蓋的發展
  漁場上至多 2 食時，釣者可接著打主要或次要。
  沒指定時仍自動買第一張付得起的主發。指定時蓋那張。

  Scenario: 指定蓋石爐就不要自動改蓋火爐
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A095
    And 玩家 1 身上有 3 黏土與 1 石頭
    And 行動格 fishing 上有 2 食物
    And 玩家 1 下次 A095 蓋 stone_oven
    And 玩家 1 放置工人到 fishing
    Then 上次放置應成功
    And 玩家 1 應有石爐
    And 玩家 1 不應有壁爐牌
