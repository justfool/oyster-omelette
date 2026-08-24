"""職業可否打出：費用（依上課格）與手牌檢查。"""

from oyster_omelette.cards import can_play_occupation
from oyster_omelette.game import Game


def _hand(game):
    return game.players[0].occupations_hand


def test_first_occupation_is_free_even_without_food():
    game = Game.setup(1)
    card_id = _hand(game)[0]
    game.players[0].food = 0
    assert can_play_occupation(game.players[0], card_id, game, "lessons")


def test_second_occupation_needs_one_food():
    game = Game.setup(1)
    player = game.players[0]
    hand = list(player.occupations_hand)
    player.occupations_played.append(hand[0])
    player.food = 0
    assert not can_play_occupation(player, hand[1], game, "lessons")
    player.food = 1
    assert can_play_occupation(player, hand[1], game, "lessons")


def test_three_player_lessons_costs_two_food():
    game = Game.setup(1)
    player = game.players[0]
    player.food = 1
    assert not can_play_occupation(player, _hand(game)[0], game, "lessons_3p")
    player.food = 2
    assert can_play_occupation(player, _hand(game)[0], game, "lessons_3p")


def test_card_not_in_hand_is_not_playable():
    game = Game.setup(1)
    assert not can_play_occupation(game.players[0], "no_such_card", game, "lessons")
