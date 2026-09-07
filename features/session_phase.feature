Feature: 熱座正常階段守門
  熱座提交才走正常流程。工作中不能收成；收成回合回家後必須先收成才能進下一回合。
  情境測試用的 Game.harvest 維持寬鬆，本規格不改那些句子。

  Scenario: 工作中提交收成應拒絕
    Given 1 位玩家的熱座局
    When 熱座準備下一回合
    And 熱座提交收成
    Then 上次提交應失敗且原因包含 not_work_phase
    And 目前回合應為 1
    And 玩家 1 應有 2 食物

  Scenario: 收成回合未收成就不能準備下一回合
    Given 1 位玩家的熱座局
    When 熱座進行到第 4 回合回家後
    And 熱座準備下一回合
    Then 上次提交應失敗且原因包含 need_harvest
    And 目前回合應為 4

  Scenario: 第 4 回合回家後收成再準備進入第 5 回合
    Given 1 位玩家的熱座局
    When 熱座進行到第 4 回合回家後
    And 熱座提交收成
    And 熱座準備下一回合
    Then 上次提交應成功
    And 目前回合應為 5

  Scenario: 非收成回合回家後不能提交收成
    Given 1 位玩家的熱座局
    When 熱座準備下一回合
    And 熱座所有家人回家
    And 熱座提交收成
    Then 上次提交應失敗且原因包含 not_harvest_round
    And 目前回合應為 1
