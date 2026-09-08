"""隨時發動：A071 移作物、B104 換羊。"""

from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game


def test_use_card_a071_moves_one_grain_to_empty_field():
    game = Game.setup(1)
    player = game.players[0]
    player.minors_played = ["A071"]
    source = player.farm.cell(0, 2)
    source.kind = CellKind.FIELD
    source.crop = "grain"
    source.crop_count = 2
    dest = player.farm.cell(0, 3)
    dest.kind = CellKind.FIELD
    result = game.use_card(0, "A071")
    assert result.ok
    assert source.crop_count == 1
    assert dest.crop == "grain"
    assert dest.crop_count == 1


def test_use_card_b104_exchanges_sheep_for_stone():
    game = Game.setup(1)
    player = game.players[0]
    player.occupations_played = ["B104"]
    player.sheep = 1
    player.stone = 0
    result = game.use_card(0, "B104", want="stone")
    assert result.ok
    assert player.sheep == 0
    assert player.stone == 1


def test_use_card_rejects_unplayed():
    game = Game.setup(1)
    result = game.use_card(0, "A071")
    assert not result.ok
    assert result.error == "cannot_use"
