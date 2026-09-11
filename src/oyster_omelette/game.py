"""一局農家樂：開局、回合準備、工人擺放與回家。"""

from dataclasses import dataclass, field
from typing import NamedTuple

from oyster_omelette.actions import cannot_use, resolve_space, target_error
from oyster_omelette.board import ActionSpace, Board, deal_round_cards, two_player_board
from oyster_omelette.cards import deal_minors, deal_occupations, overlay_hands, unused_deal_ids
from oyster_omelette.farmyard import (
    Farmyard,
    return_people_home,
    starting_farmyard,
    take_one_person,
)
from oyster_omelette.game_log import RESOURCE_NAMES, LogEntry, describe_goods, record_log
from oyster_omelette.majors import starting_supply
from oyster_omelette.theme import SPACE_NAMES


class PlaceResult(NamedTuple):
    ok: bool
    error: str = ""


@dataclass
class Player:
    farm: Farmyard
    food: int
    is_start_player: bool
    wood: int = 0
    clay: int = 0
    reed: int = 0
    stone: int = 0
    grain: int = 0
    vegetable: int = 0
    sheep: int = 0
    wild_boar: int = 0
    cattle: int = 0
    unplaced_workers: int = 0
    family_members: int = 2
    begging: int = 0
    has_fireplace: bool = False
    newborns_this_round: int = 0  # 本回合剛生、還沒工作；收成只吃 1
    majors: list[str] = field(default_factory=list)
    well_food_left: int = 0
    occupations_hand: list[str] = field(default_factory=list)
    occupations_played: list[str] = field(default_factory=list)
    minors_hand: list[str] = field(default_factory=list)
    minors_played: list[str] = field(default_factory=list)
    food_per_adult: int = 2
    bonus_points: int = 0
    round_goods: dict = field(default_factory=dict)
    cannot_renovate: bool = False
    prefer_vegetable: bool = False
    flags: set = field(default_factory=set)
    gained_building: int = 0
    goods_piles: dict = field(default_factory=dict)
    card_fields: list = field(default_factory=list)
    tokens: dict = field(default_factory=dict)
    placed_this_round: int = 0
    accum_types_this_phase: set = field(default_factory=set)
    _game: object | None = None

    def family_size(self) -> int:
        return self.family_members

    @property
    def workers_at_home(self) -> int:
        return self.unplaced_workers


@dataclass
class Game:
    players: list[Player]
    board: Board = field(default_factory=two_player_board)
    round: int = 0
    remaining_round_cards: list[str] = field(default_factory=list)
    current_player_index: int | None = 0
    work_phase: bool = False
    harvested: bool = False
    harvest_ready: set = field(default_factory=set)
    solo: bool = False
    god_mode: bool = False
    player_count: int = 1
    major_supply: list[str] = field(default_factory=starting_supply)
    last_harvest_round: int = 0
    feed_plans: dict = field(default_factory=dict)
    craft_plans: dict = field(default_factory=dict)
    breed_prefers: dict = field(default_factory=dict)
    space_plan: object | None = None
    skip_cards: set = field(default_factory=set)
    skip_plans: dict = field(default_factory=dict)
    effect_plow_cells: list = field(default_factory=list)
    effect_stable_cells: list = field(default_factory=list)
    effect_occupations: list = field(default_factory=list)
    effect_major: str = ""
    effect_minor: str = ""
    effect_build: str = ""
    effect_build_cell: tuple | None = None
    effect_bake_grain: int | None = None
    effect_space: str = ""
    log: list["LogEntry"] = field(default_factory=list)
    _turn_from: int = 0

    @classmethod
    def setup(
        cls,
        player_count: int = 1,
        round_cards: list[str] | None = None,
        solo: bool = False,
        god_mode: bool = False,
        deal: str = "toy",
        occupations: list[list[str]] | None = None,
        minors: list[list[str]] | None = None,
    ) -> "Game":
        if player_count < 1:
            raise ValueError("至少要有 1 位玩家")
        if solo:
            player_count = 1

        players = []
        for index in range(player_count):
            is_start_player = index == 0
            # 修訂版：起始玩家 2 食物，其他人 3 食物。單人開局 0 食。
            if solo:
                food = 0
            else:
                food = 2 if is_start_player else 3
            farm = starting_farmyard()
            family = farm.people_count()
            players.append(
                Player(
                    farm=farm,
                    food=food,
                    is_start_player=is_start_player,
                    unplaced_workers=family,
                    family_members=family,
                    food_per_adult=3 if solo else 2,
                )
            )
        # 正式遊戲各階段內洗牌；測試可注入固定順序。
        cards = deal_round_cards() if round_cards is None else list(round_cards)
        from oyster_omelette.board import make_board

        game = cls(
            players=players,
            board=make_board(player_count, solo=solo),
            remaining_round_cards=cards,
            major_supply=starting_supply(),
            solo=solo,
            god_mode=god_mode,
            player_count=player_count,
        )
        job_hands = deal_occupations(player_count, source=deal)
        minor_hands = deal_minors(player_count, source=deal)
        if occupations is not None:
            extra = unused_deal_ids(job_hands, "occupation", player_count, deal)
            job_hands = overlay_hands(job_hands, occupations, "occupation", extra)
        if minors is not None:
            extra = unused_deal_ids(minor_hands, "minor", player_count, deal)
            minor_hands = overlay_hands(minor_hands, minors, "minor", extra)
        for player, jobs, minor_hand in zip(players, job_hands, minor_hands, strict=True):
            player.occupations_hand = jobs
            player.minors_hand = minor_hand
        game._turn_from = game.start_player_index()
        game.current_player_index = game.whose_turn()
        return game

    @property
    def round_number(self) -> int:
        return self.round

    def start_player_index(self) -> int:
        for index, player in enumerate(self.players):
            if player.is_start_player:
                return index
        return 0

    @property
    def action_spaces(self) -> dict[str, ActionSpace]:
        return self.board.spaces

    def space(self, space_id: str) -> ActionSpace | None:
        return self.board.get(space_id)

    def whose_turn(self) -> int | None:
        """還有未放置家人的下一位。工作階段從起始玩家開始，之後沿座位往後。"""
        count = len(self.players)
        if count == 0:
            return None
        start = self._turn_from
        for offset in range(count):
            index = (start + offset) % count
            if self.players[index].unplaced_workers > 0:
                return index
        return None

    def prepare_round(self) -> None:
        for player in self.players:
            player.newborns_this_round = 0
            player.placed_this_round = 0
            player.second_space_this_round = ""
            player.flags.discard("A130_used")
            player.accum_types_this_phase.clear()
            if player.well_food_left > 0:
                player.food += 1
                player.well_food_left -= 1
        self.round += 1
        record_log(self, -1, f"—— 第 {self.round} 回合 ——")
        before_revealed = list(self.board.revealed_round_cards)
        self._flip_next_round_card()
        newly = [sid for sid in self.board.revealed_round_cards if sid not in before_revealed]
        self.stone_space_appeared = any(
            sid in {"western_quarry", "eastern_quarry"} for sid in newly
        )
        reed = self.space("reed_bank")
        self.reed_was_stocked = bool(reed is not None and reed.accumulated > 0)
        self.board.replenish()
        self._reset_workers()
        self.work_phase = True
        self.harvested = False
        self.harvest_ready = set()
        self.first_non_accum = ""
        from oyster_omelette.effects import after_round_start

        for player in self.players:
            player._game = self
            after_round_start(self, player)
            player.gained_building = 0
            player.flags.discard("B024_combo")

    def return_home(self, force: bool = False) -> PlaceResult:
        """結束工作階段：所有玩家必須把手上的工人都放完才能回家。

        force=True 給測試／情境設定，跳過「有工人沒放」的檢查。
        """
        if not force:
            for player in self.players:
                if player.unplaced_workers > 0:
                    return PlaceResult(ok=False, error="workers_unplaced")
        from oyster_omelette.effects import after_return_home, before_return_home

        before_return_home(self)
        self._reset_workers()
        self.work_phase = False
        after_return_home(self)
        return PlaceResult(ok=True, error="")

    def upcoming_round_cards(self) -> list[str]:
        """尚未翻開的回合卡，依即將出現的順序。"""
        return list(self.remaining_round_cards)

    def hidden_info(self) -> list[dict]:
        """各玩家手牌等正常不公開的資料。"""
        rows = []
        for player in self.players:
            rows.append(
                {
                    "occupations": list(player.occupations_hand),
                    "minors": list(player.minors_hand),
                    "newborns": player.newborns_this_round,
                    "well_food_left": player.well_food_left,
                }
            )
        return rows

    def is_finished(self) -> bool:
        return self.round >= 14 and not self.work_phase and self.harvested

    def harvest(self) -> None:
        from oyster_omelette.harvest import harvest as run_harvest

        if self.harvested and not self.god_mode:
            return
        run_harvest(
            self, self.feed_plans or None, self.craft_plans or None, self.breed_prefers or None
        )
        self.feed_plans = {}
        self.craft_plans = {}
        self.breed_prefers = {}
        self.skip_plans = {}
        self.harvest_ready = set()
        self.harvested = True
        self.last_harvest_round = self.round

    def declare_harvest(self, player_index: int, feed=None, craft=None, breed=None):
        """這位玩家選好收成方式。全部到齊才真正收成。feed／craft／breed 為 None 表示這項用自動。"""
        if player_index < 0 or player_index >= len(self.players):
            return PlaceResult(ok=False, error="unknown_player")
        if self.work_phase and not self.god_mode:
            return PlaceResult(ok=False, error="not_work_phase")
        if self.harvested and not self.god_mode:
            return PlaceResult(ok=False, error="already_harvested")
        from oyster_omelette.harvest import is_harvest_round

        if not is_harvest_round(self.round) and not self.god_mode:
            return PlaceResult(ok=False, error="not_harvest_round")
        if feed is not None:
            self.feed_plans[player_index] = feed
        if craft is not None:
            self.craft_plans[player_index] = craft
        if breed is not None:
            self.breed_prefers[player_index] = breed
        self.harvest_ready.add(player_index)
        if len(self.harvest_ready) >= len(self.players):
            self.harvest()
        return PlaceResult(ok=True, error="")

    def use_card(
        self,
        player_index: int,
        card_id: str,
        want: str | None = None,
        source: tuple[int, int] | None = None,
        dest: tuple[int, int] | None = None,
    ) -> PlaceResult:
        """隨時發動面前的卡。A071 移作物、B104 換羊。"""
        if player_index < 0 or player_index >= len(self.players):
            return PlaceResult(ok=False, error="unknown_player")
        player = self.players[player_index]
        player._game = self
        from oyster_omelette.card_effects import use_A071, use_B104

        if card_id == "A071":
            if "A071" not in player.minors_played:
                return PlaceResult(ok=False, error="cannot_use")
            if not use_A071(player, source, dest):
                return PlaceResult(ok=False, error="cannot_use")
            return PlaceResult(ok=True)
        if card_id == "B104":
            if "B104" not in player.occupations_played:
                return PlaceResult(ok=False, error="cannot_use")
            if not use_B104(player, want or ""):
                return PlaceResult(ok=False, error="cannot_use")
            return PlaceResult(ok=True)
        return PlaceResult(ok=False, error="cannot_use")

    def place_worker(
        self,
        player_index: int,
        space_id: str,
        target: tuple[int, int] | None = None,
        cells: set[tuple[int, int]] | None = None,
        picks=None,
    ) -> PlaceResult:
        if player_index < 0 or player_index >= len(self.players):
            return PlaceResult(ok=False, error="unknown_player")

        player = self.players[player_index]
        space = self.board.get(space_id)
        if space is None:
            return PlaceResult(ok=False, error="unknown_space")

        from oyster_omelette.picks import picks_family_error

        blocked = picks_family_error(space_id, picks)
        if blocked:
            return PlaceResult(ok=False, error=blocked)

        sharing = False
        if not self.god_mode:
            if not self.work_phase:
                return PlaceResult(ok=False, error="not_work_phase")
            if player.unplaced_workers <= 0:
                return PlaceResult(ok=False, error="no_available_family")
            if self.whose_turn() != player_index:
                return PlaceResult(ok=False, error="not_your_turn")
            if space.is_occupied():
                from oyster_omelette.effects import can_share_space

                if can_share_space(player, space, player_index):
                    sharing = True
                else:
                    return PlaceResult(ok=False, error="space_occupied")
            from oyster_omelette.picks import picks_error, resolve_picks

            plan = resolve_picks(player, space, self, target, cells, picks)
            player._game = self
            self.space_plan = plan
            blocked = cannot_use(player, space, self)
            if blocked:
                self.space_plan = None
                return PlaceResult(ok=False, error=blocked)
            blocked = target_error(player, space, target, cells, plan)
            if blocked:
                self.space_plan = None
                return PlaceResult(ok=False, error=blocked)
            blocked = picks_error(player, space, plan, self, target)
            if blocked:
                self.space_plan = None
                return PlaceResult(ok=False, error=blocked)
        else:
            from oyster_omelette.picks import resolve_picks

            player._game = self
            self.space_plan = resolve_picks(player, space, self, target, cells, picks)

        if player.unplaced_workers > 0:
            take_one_person(player.farm)
            player.unplaced_workers -= 1
            player.placed_this_round += 1
        if sharing:
            space.shared_occupant = player_index
        else:
            space.occupant = player_index
        record_log(
            self, player_index, f"玩家{player_index + 1} → {SPACE_NAMES.get(space_id, space_id)}"
        )
        before = {name: getattr(player, name) for name in RESOURCE_NAMES}
        resolve_space(self, player, space, target, cells, picks)
        gains = {name: getattr(player, name) - before[name] for name in RESOURCE_NAMES}
        if any(amount > 0 for amount in gains.values()):
            record_log(self, player_index, f"拿到{describe_goods(gains)}")

        from oyster_omelette.effects import keep_turn

        if keep_turn(self, player, space_id):
            self._turn_from = player_index
            self.current_player_index = player_index
        else:
            self._turn_from = (player_index + 1) % len(self.players)
            self.current_player_index = self.whose_turn()
        return PlaceResult(ok=True, error="")

    def _flip_next_round_card(self) -> None:
        if not self.remaining_round_cards:
            return
        space_id = self.remaining_round_cards.pop(0)
        if space_id in self.board.spaces:
            return
        self.board.add_space(space_id)
        self.board.revealed_round_cards.append(space_id)
        record_log(self, -1, f"翻開「{SPACE_NAMES.get(space_id, space_id)}」")

    def _reset_workers(self) -> None:
        self.board.clear_occupants()
        for player in self.players:
            return_people_home(player.farm, player.family_size())
            player.unplaced_workers = player.family_size()
        self._turn_from = self.start_player_index()
        self.current_player_index = self.whose_turn()
