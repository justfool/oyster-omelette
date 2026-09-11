Feature: A023 採石後可指定要蓋的付石發展
  使用採石場後可打主要或次要，且必須花至少 1 石。
  沒指定時仍自動買第一張付得起的付石主發。指定時蓋那張。

  Scenario: 指定蓋石爐就不要自動改蓋黏土爐
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 western_quarry
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A023
    And 玩家 1 身上有 3 黏土與 1 石頭
    And 玩家 1 下次 A023 蓋 stone_oven
    And 玩家 1 放置工人到 western_quarry
    Then 上次放置應成功
    And 玩家 1 應有石爐
    And 玩家 1 不應有黏土爐
