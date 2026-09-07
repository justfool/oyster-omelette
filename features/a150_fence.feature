Feature: A150 場務圍籬要付一般費用
  別人使用賣藝時，A150 可選蓋房、蓋畜舍或圍籬。
  圍籬是一般建造行動，沒有免付木頭。0 木不能白圍出牧場。

  Scenario: 0 木不能免費圍籬
    Given 4 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A150
    And 玩家 1 身上有 0 木
    And 玩家 1 身上有 0 蘆葦
    And 玩家 1 放置工人到 day_laborer
    And 玩家 2 放置工人到 traveling_players
    Then 上次放置應成功
    And 玩家 1 的牧場數應為 0
    And 玩家 1 應有 0 木

  Scenario: 材料夠時圍籬會扣木頭
    Given 4 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出職業 A150
    And 玩家 1 已蓋 4 間畜舍
    And 玩家 1 身上有 4 木
    And 玩家 1 身上有 0 蘆葦
    And 玩家 1 放置工人到 day_laborer
    And 玩家 2 放置工人到 traveling_players
    Then 上次放置應成功
    And 玩家 1 的牧場數應為 1
    And 玩家 1 應有 0 木
