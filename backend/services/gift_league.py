from dataclasses import dataclass


@dataclass(frozen=True)
class League:
    name: str
    min_rating: int


LEAGUES = [
    League("Bronze", 0),
    League("Silver", 1100),
    League("Gold", 1250),
    League("Platinum", 1400),
    League("Diamond", 1600),
    League("Master", 1800),
    League("Grandmaster", 2100),
]


def get_league(rating: int) -> League:
    current = LEAGUES[0]

    for league in LEAGUES:
        if rating >= league.min_rating:
            current = league
        else:
            break

    return current


def expected_score(player_rating: int, opponent_rating: int) -> float:
    return 1 / (
        1 + 10 ** ((opponent_rating - player_rating) / 400)
    )


def calculate_rating_change(
    player_rating: int,
    opponent_rating: int,
    result: float,
    k_factor: int = 32,
) -> int:
    if result not in (0, 0.5, 1):
        raise ValueError("Result must be 0, 0.5 or 1")

    if k_factor < 1:
        raise ValueError("K-factor must be positive")

    expected = expected_score(player_rating, opponent_rating)

    change = round(k_factor * (result - expected))

    return change


def apply_rating_change(
    player_rating: int,
    opponent_rating: int,
    result: float,
) -> int:
    change = calculate_rating_change(
        player_rating,
        opponent_rating,
        result,
    )

    return max(0, player_rating + change)
