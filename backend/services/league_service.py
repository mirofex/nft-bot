from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from database.league_models import UserRating
from backend.services.gift_league import calculate_rating_change


CURRENT_SEASON = "season_1"


async def get_or_create_rating(
    session: AsyncSession,
    user_id: UUID,
    mode: str = "quick",
) -> UserRating:
    statement = (
        insert(UserRating)
        .values(
            user_id=user_id,
            mode=mode,
            season_id=CURRENT_SEASON,
            rating=1000,
            wins=0,
            losses=0,
            draws=0,
        )
        .on_conflict_do_nothing(
            constraint="uq_user_rating_mode_season"
        )
    )

    await session.execute(statement)

    result = await session.execute(
        select(UserRating).where(
            UserRating.user_id == user_id,
            UserRating.mode == mode,
            UserRating.season_id == CURRENT_SEASON,
        )
    )

    return result.scalar_one()


async def get_player_rating(
    session: AsyncSession,
    user_id: UUID,
    mode: str = "quick",
) -> UserRating:
    rating = await get_or_create_rating(
        session,
        user_id,
        mode,
    )

    await session.commit()
    return rating


async def update_match_ratings(
    session: AsyncSession,
    first_user_id: UUID,
    second_user_id: UUID,
    winner_user_id: UUID | None,
    mode: str = "quick",
) -> tuple[int, int]:
    if first_user_id == second_user_id:
        raise ValueError("Players must be different")

    if winner_user_id not in (
        first_user_id,
        second_user_id,
        None,
    ):
        raise ValueError("Winner must be one of the players")

    try:
        first = await get_or_create_rating(
            session,
            first_user_id,
            mode,
        )

        second = await get_or_create_rating(
            session,
            second_user_id,
            mode,
        )

        result_first = (
            0.5
            if winner_user_id is None
            else 1.0
            if winner_user_id == first_user_id
            else 0.0
        )

        result_second = 1.0 - result_first

        first_change = calculate_rating_change(
            first.rating,
            second.rating,
            result_first,
        )

        second_change = calculate_rating_change(
            second.rating,
            first.rating,
            result_second,
        )

        first.rating = max(0, first.rating + first_change)
        second.rating = max(0, second.rating + second_change)

        if winner_user_id is None:
            first.draws += 1
            second.draws += 1
        elif winner_user_id == first_user_id:
            first.wins += 1
            second.losses += 1
        else:
            second.wins += 1
            first.losses += 1

        await session.commit()

        return first.rating, second.rating

    except Exception:
        await session.rollback()
        raise
        from database.models import User


async def get_leaderboard(
    session: AsyncSession,
    mode: str = "quick",
    limit: int = 50,
    offset: int = 0,
) -> list[dict]:
    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    result = await session.execute(
        select(
            UserRating.user_id,
            User.username,
            User.first_name,
            UserRating.rating,
            UserRating.wins,
            UserRating.losses,
            UserRating.draws,
        )
        .join(User, User.id == UserRating.user_id)
        .where(
            UserRating.mode == mode,
            UserRating.season_id == CURRENT_SEASON,
            User.is_active.is_(True),
            User.is_blocked.is_(False),
        )
        .order_by(
            UserRating.rating.desc(),
            UserRating.wins.desc(),
        )
        .limit(limit)
        .offset(offset)
    )

    rows = result.all()

    return [
        {
            "position": offset + index + 1,
            "user_id": str(row.user_id),
            "username": row.username,
            "first_name": row.first_name,
            "rating": row.rating,
            "league": get_league(row.rating).name,
            "wins": row.wins,
            "losses": row.losses,
            "draws": row.draws,
        }
        for index, row in enumerate(rows)
    ]
