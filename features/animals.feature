Feature: 動物要有地方住
  拿羊、豬、牛時要住得下。房子可當寵物養 1 隻。
  住不下的：有壁爐就煮成食物，沒有就跑掉。

  Scenario: 一塊兩格牧場不能混養羊和野豬
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 圍出一塊兩格牧場
    And 玩家 1 身上有 2 羊
    And 玩家 1 拿 3 隻野豬住進來
    Then 玩家 1 應有 2 羊
    And 玩家 1 應有 1 野豬

  Scenario: 沒牧場也能養 1 隻寵物羊
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 sheep
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 放置工人到 sheep
    Then 上次放置應成功
    And 玩家 1 應有 1 羊

  Scenario: 住不下又沒壁爐，多的羊會跑掉
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 sheep
    When 完成開局設置
    And 準備下一回合
    And 羊市上有 3 羊
    And 玩家 1 放置工人到 sheep
    Then 玩家 1 應有 1 羊
    And 玩家 1 應有 2 食物

  Scenario: 有壁爐時，住不下的羊煮成食物
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 sheep
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已有壁爐
    And 羊市上有 3 羊
    And 玩家 1 放置工人到 sheep
    Then 玩家 1 應有 1 羊
    And 玩家 1 應有 6 食物

  Scenario: 有壁爐也可以讓多的羊跑掉
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 sheep
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已有壁爐
    And 羊市上有 3 羊
    And 玩家 1 下次住不下的動物煮 0 隻
    And 玩家 1 放置工人到 sheep
    Then 玩家 1 應有 1 羊
    And 玩家 1 應有 2 食物

  Scenario: 有壁爐可以只煮 1 隻多的羊
    Given 1 位玩家的農家樂修訂版
    And 回合卡先翻 sheep
    When 完成開局設置
    And 準備下一回合
    And 玩家 1 已有壁爐
    And 羊市上有 3 羊
    And 玩家 1 下次住不下的動物煮 1 隻
    And 玩家 1 放置工人到 sheep
    Then 玩家 1 應有 1 羊
    And 玩家 1 應有 4 食物
