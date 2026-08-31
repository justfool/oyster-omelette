Feature: Artifex 難度 2 的卡
  正式卡掛在對照表。發牌仍是玩具卡；測試把卡放到面前或手牌。
  難度 2：打出立刻拿東西、用某格多拿東西、替代費用（A004 2 食或 1 小麥）。

  Scenario: 林湖小屋用漁場多拿 1 木
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 A042
    And 準備下一回合
    And 玩家 1 放置工人到 fishing
    Then 上次放置應成功
    And 玩家 1 應有 1 木
    And 玩家 1 應有 3 食物

  Scenario: 林湖小屋用森林多拿 1 食
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 A042
    And 準備下一回合
    And 玩家 1 放置工人到 forest
    Then 上次放置應成功
    And 玩家 1 應有 3 木
    And 玩家 1 應有 3 食物

  Scenario: 流網船用漁場多拿 2 食
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出次要 A051
    And 準備下一回合
    And 玩家 1 放置工人到 fishing
    Then 上次放置應成功
    And 玩家 1 應有 5 食物

  Scenario: 食物籃前提不足不能打
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 身上有 1 蘆葦
    And 玩家 1 的次要手牌改為 A008
    Then 玩家 1 不能打出次要 A008

  Scenario: 食物籃前提夠就拿到小麥蔬菜
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出職業 A116
    And 玩家 1 已打出職業 A090
    And 玩家 1 已有主要改良 fireplace_2
    And 玩家 1 已有主要改良 clay_oven
    And 玩家 1 身上有 1 蘆葦
    And 玩家 1 的次要手牌改為 A008
    And 玩家 1 打出次要 A008
    Then 玩家 1 應有 1 小麥
    And 玩家 1 應有 1 蔬菜
    And 玩家 1 應有 0 蘆葦

  Scenario: 踢腳板付 2 食拿每間房 1 木
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 身上有 2 食物
    And 玩家 1 的次要手牌改為 A004
    And 玩家 1 打出次要 A004
    Then 玩家 1 應有 0 食物
    And 玩家 1 應有 2 木

  Scenario: 踢腳板沒食物可用 1 小麥付
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 身上有 0 食物
    And 玩家 1 身上有 1 小麥
    And 玩家 1 的次要手牌改為 A004
    And 玩家 1 打出次要 A004
    Then 玩家 1 應有 0 小麥
    And 玩家 1 應有 2 木

  Scenario: 倉房有井與木工坊立刻拿石頭與木頭
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已有主要改良 well
    And 玩家 1 已有主要改良 joinery
    And 玩家 1 的次要手牌改為 A006
    And 玩家 1 打出次要 A006
    Then 玩家 1 應有 1 石頭
    And 玩家 1 應有 1 木

  Scenario: 搗黏人使用黏土坑多拿 1 黏土
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 已打出職業 A121
    And 準備下一回合
    And 玩家 1 放置工人到 clay_pit
    Then 上次放置應成功
    And 玩家 1 應有 2 黏土

  Scenario: 踢腳板沒食沒麥不能打
    Given 1 位玩家的農家樂修訂版
    When 完成開局設置
    And 玩家 1 身上有 0 食物
    And 玩家 1 身上有 0 小麥
    And 玩家 1 的次要手牌改為 A004
    Then 玩家 1 不能打出次要 A004
