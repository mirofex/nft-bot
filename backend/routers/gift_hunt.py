from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.security.telegram_auth import verify_telegram_init_data
from backend.services.mission_service import (
    get_daily_missions,
    claim_mission_reward,
)
from database.connection import get_db
from database.models import User


router = APIRouter(
    prefix="/api/gift-hunt",
    tags=["Gift Hunt"],
)


async def get_authenticated_user(
    init_data: str,
    session: AsyncSession,
) -> User:
    telegram_user = verify_telegram_init_data(init_data)

    result = await session.execute(
        select(User).where(
            User.telegram_id == telegram_user["id"]
        )
    )

    user = result.scalar_one_or_none()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="GIFTVERSE user not found",
        )

    if user.is_blocked or not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Account is unavailable",
        )

    return user


@router.get("/missions")
async def list_missions(
    init_data: str = Header(
        alias="X-Telegram-Init-Data",
    ),
    session: AsyncSession = Depends(get_db),
):
    user = await get_authenticated_user(init_data, session)

    missions = await get_daily_missions(
        session=session,
        user_id=user.id,
    )

    return {
        "missions": [
            {
                "id": mission.mission_id,
                "type": mission.mission_type,
                "progress": mission.progress,
                "target": mission.target,
                "status": mission.status,
                "progress_percent": min(
                    100,
                    int(mission.progress / mission.target * 100),
                ) if mission.target > 0 else 0,
                "reward": {
                    "coins": mission.reward_coins,
                    "gems": mission.reward_gems,
                    "experience": mission.reward_experience,
                },
                "expires_at": (
                    mission.expires_at.isoformat()
                    if mission.expires_at
                    else None
                ),
            }
            for mission in missions
        ]
    }


@router.post("/missions/{mission_id}/claim")
async def claim_reward(
    mission_id: str,
    init_data: str = Header(
        alias="X-Telegram-Init-Data",
    ),
    session: AsyncSession = Depends(get_db),
):
    user = await get_authenticated_user(init_data, session)

    reward = await claim_mission_reward(
        session=session,
        user_id=user.id,
        mission_id=mission_id,
    )

    if reward is None:
        raise HTTPException(
            status_code=409,
            detail="Mission is not completed or reward was already claimed",
        )

    return {
        "success": True,
        "reward": reward,
    }

