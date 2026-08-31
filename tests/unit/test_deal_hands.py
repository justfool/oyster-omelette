"""開局可指定職業／次要手牌；不足的用洗牌結果補滿 7 張。"""

import pytest

from oyster_omelette.cards import parse_hand_spec
from oyster_omelette.game import Game


def test_parse_hand_spec_one_player():
    assert parse_hand_spec("A004,A007") == [["A004", "A007"]]


def test_parse_hand_spec_two_players():
    assert parse_hand_spec("A004;A008") == [["A004"], ["A008"]]


def test_parse_hand_spec_skip_first_player():
    assert parse_hand_spec(";A008") == [[], ["A008"]]


def test_setup_puts_specified_minors_first_and_pads_to_seven():
    game = Game.setup(2, deal="base", minors=[["A004", "A007"]])
    hand = game.players[0].minors_hand
    assert hand[:2] == ["A004", "A007"]
    assert len(hand) == 7
    other = game.players[1].minors_hand
    assert len(other) == 7
    both = hand + other
    assert len(set(both)) == 14
    assert "A004" not in other
    assert "A007" not in other


def test_setup_overlays_occupations_per_player_and_pads():
    game = Game.setup(2, deal="base", occupations=[["A117"], ["A116"]])
    assert game.players[0].occupations_hand[0] == "A117"
    assert len(game.players[0].occupations_hand) == 7
    assert game.players[1].occupations_hand[0] == "A116"
    assert len(game.players[1].occupations_hand) == 7
    both = game.players[0].occupations_hand + game.players[1].occupations_hand
    assert len(set(both)) == 14


def test_setup_empty_slot_keeps_seven_and_second_player_starts_with_specified():
    game = Game.setup(2, deal="base", minors=[[], ["A004"]])
    assert len(game.players[0].minors_hand) == 7
    assert game.players[1].minors_hand[0] == "A004"
    assert len(game.players[1].minors_hand) == 7
    assert "A004" not in game.players[0].minors_hand


def test_setup_rejects_unknown_card():
    with pytest.raises(ValueError, match="ZZ99"):
        Game.setup(1, minors=[["ZZ99"]])


def test_setup_rejects_occupation_in_minors():
    with pytest.raises(ValueError, match="A117"):
        Game.setup(1, minors=[["A117"]])


def test_setup_rejects_too_many_players():
    with pytest.raises(ValueError, match="人數"):
        Game.setup(1, minors=[["A004"], ["A007"]])


def test_setup_rejects_more_than_seven_specified():
    from oyster_omelette.decks.base import BASE_CARDS

    ids = [card.id for card in BASE_CARDS if card.kind == "minor"][:8]
    with pytest.raises(ValueError, match="7"):
        Game.setup(1, deal="base", minors=[ids])


def test_cli_minors_put_specified_first_and_pad(monkeypatch):
    from oyster_omelette.tui.app import OysterOmeletteApp, main

    captured = {}

    def fake_run(self):
        captured["minors"] = list(self.game.players[0].minors_hand)

    monkeypatch.setattr(OysterOmeletteApp, "run", fake_run)
    main(["--minors", "A004,A007"])
    assert captured["minors"][:2] == ["A004", "A007"]
    assert len(captured["minors"]) == 7
