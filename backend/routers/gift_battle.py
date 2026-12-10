
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.security.telegram_auth import verify_telegram_init_data
from backend.services.matchmaking import QueuePlayer
from backend.services.matchmaking_coordinator import matchmaking_coordinator
from backend.services.redis_matchmaking import matchmaking_redis
from database.connection import get_db
from database.models import User


router = APIRouter(
    prefix="/api/gift-battle",
    tags=["Gift Battle"],
)


class QueueRequest(BaseModel):
    team_size: int = Field(default=1)


async def authenticated_user(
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


@router.post("/queue")
async def join_queue(
    body: QueueRequest,
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await authenticated_user(init_data, session)

    if body.team_size not in (1, 2, 3, 5, 7):
        raise HTTPException(
            status_code=400,
            detail="Unsupported team size",
        )

    player = QueuePlayer(
        user_id=str(user.id),
        rating=1000,
        league="bronze",
        queued_at=datetime.now(timezone.utc),
        team_size=body.team_size,
    )

    await matchmaking_redis.enqueue(player)

    match = await matchmaking_coordinator.find_match(player)

    if match:
        return {
            "status": "matched",
            "match": match,
        }

    return {
        "status": "searching",
        "message": "Searching for an opponent",
    }


@router.get("/queue/status")
async def queue_status(
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await authenticated_user(init_data, session)

    raw_data = await matchmaking_redis.redis.get(
        matchmaking_redis._player_key(str(user.id))
    )

    if raw_data is None:
        return {"status": "not_searching"}

    return {
        "status": "searching",
        "player": raw_data,
    }


@router.delete("/queue")
async def leave_queue(
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await authenticated_user(init_data, session)

    raw_data = await matchmaking_redis.redis.get(
        matchmaking_redis._player_key(str(user.id))
    )

    if raw_data is None:
        return {"status": "not_searching"}

    import json

    player_data = json.loads(raw_data)

    await matchmaking_redis.remove(
        str(user.id),
        int(player_data["team_size"]),
    )

    return {"status": "cancelled"}
