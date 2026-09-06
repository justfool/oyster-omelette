"""收成摘要：從本回合收成 log 排出每位玩家的變化。"""

from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.game_log import harvest_summary_text


def test_harvest_summary_lists_feed_and_begging_per_player():
    game = Game.setup(2)
    game.round = 4
    game.work_phase = False
    game.harvested = False
    game.players[0].food = 4
    game.players[1].food = 0
    game.harvest()
    text = harvest_summary_text(game)
    assert "第 4 回合收成" in text
    assert "玩家1" in text
    assert "玩家2" in text
    assert "餵食" in text
    assert "乞討" in text


def test_harvest_summary_includes_field_and_breed():
    game = Game.setup(1)
    game.round = 4
    game.work_phase = False
    game.harvested = False
    player = game.players[0]
    player.food = 4
    cell = player.farm.cell(0, 2)
    cell.kind = CellKind.FIELD
    cell.crop = "grain"
    cell.crop_count = 3
    game.harvest()
    text = harvest_summary_text(game)
    assert "收田" in text
    assert "小麥" in text


def test_harvest_summary_only_uses_latest_harvest_block():
    game = Game.setup(1)
    game.round = 4
    game.work_phase = False
    game.harvested = False
    game.players[0].food = 4
    game.harvest()
    first = harvest_summary_text(game)
    game.harvested = False
    game.round = 7
    game.players[0].food = 4
    game.harvest()
    second = harvest_summary_text(game)
    assert "第 7 回合收成" in second
    assert "第 4 回合收成" not in second
    assert "第 4 回合收成" in first
