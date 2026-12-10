from dataclasses import dataclass
from enum import Enum
from typing import Sequence
import random


class BattleMode(str, Enum):
    QUICK = "quick"
    TACTICAL = "tactical"


@dataclass(frozen=True)
class GiftStats:
    gift_id: str
    name: str
    rarity: int
    power: int
    defense: int
    speed: int
    luck: int = 0


@dataclass(frozen=True)
class BattleParticipant:
    user_id: str
    gifts: tuple[GiftStats, ...]


@dataclass
class RoundResult:
    round_number: int
    winner_id: str
    first_score: int
    second_score: int


@dataclass
class BattleResult:
    winner_id: str
    loser_id: str
    rounds: list[RoundResult]
    first_total: int
    second_total: int


def calculate_gift_score(
    gift: GiftStats,
    mode: BattleMode,
    round_number: int,
) -> int:
    if mode == BattleMode.QUICK:
        score = gift.power + gift.defense + gift.speed
    else:
        if round_number % 3 == 1:
            score = gift.power * 2 + gift.speed
        elif round_number % 3 == 2:
            score = gift.defense * 2 + gift.power
        else:
            score = gift.speed * 2 + gift.defense

    return max(0, score + gift.rarity * 2 + gift.luck)


def calculate_team_score(
    participant: BattleParticipant,
    mode: BattleMode,
    round_number: int,
) -> int:
    if not participant.gifts:
        return 0

    return sum(
        calculate_gift_score(gift, mode, round_number)
        for gift in participant.gifts
    )


def run_battle(
    first: BattleParticipant,
    second: BattleParticipant,
    mode: BattleMode = BattleMode.QUICK,
    rounds_count: int = 3,
    seed: int | None = None,
) -> BattleResult:
    if first.user_id == second.user_id:
        raise ValueError("A player cannot battle themselves")

    if not first.gifts or not second.gifts:
        raise ValueError("Both players must have at least one gift")

    if rounds_count < 1 or rounds_count > 7:
        raise ValueError("Rounds count must be between 1 and 7")

    rng = random.Random(seed)

    rounds = []
    first_total = 0
    second_total = 0

    for round_number in range(1, rounds_count + 1):
        first_score = calculate_team_score(
            first,
            mode,
            round_number,
        )

        second_score = calculate_team_score(
            second,
            mode,
            round_number,
        )

        first_score += rng.randint(0, 5)
        second_score += rng.randint(0, 5)

        first_total += first_score
        second_total += second_score

        if first_score > second_score:
            round_winner = first.user_id
        elif second_score > first_score:
            round_winner = second.user_id
        else:
            round_winner = (
                first.user_id
                if rng.randint(0, 1) == 0
                else second.user_id
            )

        rounds.append(
            RoundResult(
                round_number=round_number,
                winner_id=round_winner,
                first_score=first_score,
                second_score=second_score,
            )
        )

    if first_total > second_total:
        winner_id = first.user_id
        loser_id = second.user_id
    elif second_total > first_total:
        winner_id = second.user_id
        loser_id = first.user_id
    else:
        winner_id, loser_id = (
            (first.user_id, second.user_id)
            if rng.randint(0, 1) == 0
            else (second.user_id, first.user_id)
        )

    return BattleResult(
        winner_id=winner_id,
        loser_id=loser_id,
        rounds=rounds,
        first_total=first_total,
        second_total=second_total,
    )

