"""Artifex 卡文「可以」可用 skip_cards 跳過。"""

from oyster_omelette.cards import play_minor
from oyster_omelette.farmyard import CellKind
from oyster_omelette.game import Game
from oyster_omelette.picks import ExpandPicks


def test_a015_skip_does_not_build_stable():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.minors_played = ["A015"]
    game.space("forest").accumulated = 7
    game.skip_cards.add("A015")
    assert game.place_worker(0, "forest").ok
    assert player.wood == 7
    assert not any(player.farm.cell(r, c).stable for r in range(3) for c in range(5))


def test_a013_skip_still_gives_clay_but_no_renovate():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.wood = 4
    player.clay = 0
    player.minors_hand.append("A013")
    game.skip_cards.add("A013")
    play_minor(player, "A013", game)
    assert player.clay == 3
    assert player.farm.house_material() == CellKind.WOOD_ROOM


def test_a152_skip_does_not_play_occupation():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A152"]
    player.occupations_hand = ["A117"]
    player.food = 3
    game.skip_cards.add("A152")
    game.return_home(force=True)
    assert "A117" not in player.occupations_played
    assert player.food == 3


def test_a129_skip_does_not_chain_grain_seeds():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A129"]
    player.wood = 5
    player.reed = 2
    game.skip_cards.add("A129")
    assert game.place_worker(
        0, "farm_expansion", picks=ExpandPicks(rooms=True, stables=False, continue_expand=False)
    ).ok
    assert player.grain == 0
    assert player.farm.room_count() >= 3
