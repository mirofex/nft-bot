from fastapi import APIRouter, Depends, Header, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import get_settings
from database.connection import get_db
from database.models import User

from backend.security.telegram_auth import verify_telegram_init_data
from backend.services.league_service import (
    get_player_rating,
    get_leaderboard,
)
from backend.services.gift_league import get_league


router = APIRouter(
    prefix="/api/gift-league",
    tags=["Gift League"],
)


async def authenticated_user(
    init_data: str,
    session: AsyncSession,
) -> User:
    settings = get_settings()

    telegram_user = verify_telegram_init_data(
        init_data,
        settings.bot_token,
    )

    result = await session.execute(
        select(User).where(
            User.telegram_id == telegram_user["id"]
        )
    )

    user = result.scalar_one_or_none()

    if user is None or not user.is_active or user.is_blocked:
        raise HTTPException(
            status_code=403,
            detail="User is unavailable",
        )

    return user


@router.get("/me")
async def my_league(
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    mode: str = Query(default="quick", pattern="^(quick|tactical)$"),
    session: AsyncSession = Depends(get_db),
):
    user = await authenticated_user(init_data, session)

    rating = await get_player_rating(
        session,
        user.id,
        mode,
    )

    league = get_league(rating.rating)

    return {
        "rating": rating.rating,
        "league": league.name,
        "next_league": (
            get_league(rating.rating + 1).name
            if league != get_league(2100)
            else None
        ),
        "wins": rating.wins,
        "losses": rating.losses,
        "draws": rating.draws,
        "mode": mode,
        "season": rating.season_id,
    }


@router.get("/leaderboard")
async def leaderboard(
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    mode: str = Query(default="quick", pattern="^(quick|tactical)$"),
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_db),
):
    await authenticated_user(init_data, session)

    players = await get_leaderboard(
        session,
        mode=mode,
        limit=limit,
        offset=offset,
    )

    return {
        "season": "season_1",
        "mode": mode,
        "players": players,
    }
