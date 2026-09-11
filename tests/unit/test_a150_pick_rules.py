"""A150 指定蓋畜舍而不是自動蓋房。"""

from oyster_omelette.game import Game


def test_a150_can_build_stable_when_room_is_also_affordable():
    game = Game.setup(4, round_cards=["fences"] * 14)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A150"]
    player.wood = 5
    player.reed = 2
    game.board.add_space("traveling_players")
    game.space("traveling_players").accumulated = 1
    game.effect_build = "stables"
    game.effect_build_cell = (0, 1)
    assert game.place_worker(0, "day_laborer").ok
    assert game.place_worker(1, "traveling_players").ok
    assert player.farm.room_count() == 2
    assert player.farm.cell(0, 1).stable
    assert player.wood == 3
