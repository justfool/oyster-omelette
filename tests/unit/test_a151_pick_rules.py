"""A151 指定空著的發展技術格要蓋哪張。"""

from oyster_omelette.effects import before_return_home
from oyster_omelette.game import Game
from oyster_omelette.picks import CardPicks


def test_a151_can_take_stone_oven_on_empty_major_or_minor():
    game = Game.setup(1)
    game.prepare_round()
    player = game.players[0]
    player.occupations_played = ["A151"]
    player.clay = 3
    player.stone = 1
    game.board.revealed_round_cards = ["fences", "major_or_minor", "sheep", "sow_and_or_bake"]
    for sid in ("fences", "major_or_minor", "sheep", "sow_and_or_bake"):
        if game.space(sid) is None:
            game.board.add_space(sid)
        game.space(sid).occupant = 0
    game.space("major_or_minor").occupant = None
    game.space_plan = CardPicks(major="stone_oven")
    before_return_home(game)
    assert "stone_oven" in player.majors
    assert "fireplace_2" not in player.majors
