
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Sequence


@dataclass(frozen=True)
class QueuePlayer:
    user_id: str
    rating: int
    league: str
    queued_at: datetime
    team_size: int = 1


@dataclass(frozen=True)
class Match:
    first_player: QueuePlayer
    second_player: QueuePlayer
    rating_difference: int


INITIAL_RATING_RANGE = 100
MAX_RATING_RANGE = 600
RANGE_EXPANSION_INTERVAL = 15
RANGE_EXPANSION_STEP = 100


def get_rating_range(
    queued_at: datetime,
    now: datetime | None = None,
) -> int:
    now = now or datetime.now(timezone.utc)

    wait_seconds = max(
        0,
        int((now - queued_at).total_seconds()),
    )

    expansions = wait_seconds // RANGE_EXPANSION_INTERVAL

    return min(
        MAX_RATING_RANGE,
        INITIAL_RATING_RANGE
        + expansions * RANGE_EXPANSION_STEP,
    )


def find_opponent(
    player: QueuePlayer,
    queue: Sequence[QueuePlayer],
    now: datetime | None = None,
) -> QueuePlayer | None:
    now = now or datetime.now(timezone.utc)

    rating_range = get_rating_range(
        player.queued_at,
        now,
    )

    candidates = [
        candidate
        for candidate in queue
        if candidate.user_id != player.user_id
        and candidate.team_size == player.team_size
        and abs(candidate.rating - player.rating) <= rating_range
    ]

    if not candidates:
        return None

    return min(
        candidates,
        key=lambda candidate: (
            abs(candidate.rating - player.rating),
            candidate.queued_at,
        ),
    )


def create_match(
    player: QueuePlayer,
    queue: Sequence[QueuePlayer],
    now: datetime | None = None,
) -> Match | None:
    opponent = find_opponent(player, queue, now)

    if opponent is None:
        return None

    return Match(
        first_player=player,
        second_player=opponent,
        rating_difference=abs(
            player.rating - opponent.rating
        ),
    )
