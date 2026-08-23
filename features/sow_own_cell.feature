Feature: 播種選格
   糧食生產（sow_and_or_bake）或耕作（plow_and_or_sow）行動時，
   玩家選「要播種」的選項後，要在農場上指定哪一格空田要播穀或播菜，
   而不是一次自動把所有空田播滿。播完該格有作物，手頭種子扣掉。

  Scenario: 選播種後先出現農場選格介面
    Given 2 位玩家的農家樂修訂版
    And 玩家 1 有 1 穀且有 1 格空田
    And 已翻開 sow_and_or_bake 且輪到玩家 1
    When 玩家 1 在糧食生產格選「只播種」
    Then 畫面應進入農場選格的介面
    And 不應直接自動播滿所有空田

  Scenario: 選一格指定播穀，該格變 3 穀
    Given 2 位玩家的農家樂修訂版
    And 玩家 1 有 1 穀且有 1 格空田
    And 已翻開 sow_and_or_bake 且輪到玩家 1
    When 玩家 1 在糧食生產格選「只播種」
    And 在農場上選該格空田
    And 選作物「播穀」
    Then 玩家 1 應有 0 穀
    And 第 1 列第 2 格田上應有 3 穀

  Scenario: 選一格指定播菜，該格變 2 菜
    Given 2 位玩家的農家樂修訂版
    And 玩家 1 有 1 菜且有 1 格空田
    And 已翻開 sow_and_or_bake 且輪到玩家 1
    When 玩家 1 在糧食生產格選「只播種」
    And 在農場上選該格空田
    And 選作物「播菜」
    Then 玩家 1 應有 0 菜
    And 第 1 列第 2 格田上應有 2 菜

  Scenario: 只播一格，另一格自動不播
    Given 2 位玩家的農家樂修訂版
    And 玩家 1 有 1 穀且有 2 格空田
    And 已翻開 sow_and_or_bake 且輪到玩家 1
    When 玩家 1 在糧食生產格選「只播種」
    And 在農場上選第 1 列第 2 格空田
    And 選作物「播穀」
    Then 第 1 列第 2 格田上應有 3 穀
    And 第 1 列第 3 格應是空田
    And 玩家 1 應有 0 穀

  Scenario: 已有作物(非空田)不可選
    Given 2 位玩家的初始農家樂修訂版
    And 玩家 1 有 1 穀，第 1 列第 2 格是空田，第 1 列第 3 格已種穀
    And 已翻開 sow_and_or_bake 且輪到玩家 1
    When 玩家 1 在糧食生產格選「只播種」
    Then 農場選格介面只有空田可選，已種的田不可選