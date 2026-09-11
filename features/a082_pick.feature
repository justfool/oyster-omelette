Feature: A082 工作證可指定從哪格拿
  使用行動格後可從堆了至少 4 的建材格拿 1 個。
  沒指定時仍拿第一格（森林優先）。指定時拿那格。

  Scenario: 森林與黏土坑都堆到 4 時可指定拿黏土
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已打出次要 A082
    And 行動格 forest 上有 4 木
    And 行動格 clay_pit 上有 4 黏土
    And 玩家 1 下次 A082 從 clay_pit 拿
    And 玩家 1 放置工人到 day_laborer
    Then 上次放置應成功
    And 玩家 1 應有 1 黏土
    And 黏土坑應有 3 黏土
    And 森林應有 4 木
