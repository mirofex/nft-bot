from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from config.settings import get_settings
from backend.security.telegram_auth import verify_telegram_init_data
from backend.services.battle_session import battle_session_service
from database.connection import get_db
from database.models import User


router = APIRouter(
    prefix="/api/battle",
    tags=["Battle Session"],
)


async def get_authenticated_user(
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

    if user is None or user.is_blocked or not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is unavailable",
        )

    return user


@router.get("/{match_id}")
async def get_battle(
    match_id: str,
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await get_authenticated_user(init_data, session)

    match = await battle_session_service.get_match(match_id)

    player_ids = [
        player["user_id"]
        for player in match["players"]
    ]

    if str(user.id) not in player_ids:
        raise HTTPException(
            status_code=403,
            detail="Not your match",
        )

    return match


@router.post("/{match_id}/start")
async def start_battle(
    match_id: str,
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await get_authenticated_user(init_data, session)

    match = await battle_session_service.start_match(
        match_id=match_id,
        user_id=str(user.id),
    )

    return {
        "status": match["status"],
        "match": match,
    }
