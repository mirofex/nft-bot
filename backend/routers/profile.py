
from fastapi import APIRouter, Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.security.telegram_auth import verify_telegram_init_data
from database.connection import get_db
from database.models import User, Wallet, Profile


router = APIRouter(
    prefix="/api/profile",
    tags=["Profile"],
)


@router.get("/me")
async def get_my_profile(
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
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

    wallet_result = await session.execute(
        select(Wallet).where(Wallet.user_id == user.id)
    )
    wallet = wallet_result.scalar_one_or_none()

    profile_result = await session.execute(
        select(Profile).where(Profile.user_id == user.id)
    )
    profile = profile_result.scalar_one_or_none()

    return {
        "telegram_id": user.telegram_id,
        "username": user.username,
        "first_name": user.first_name,
        "balance": {
            "coins": wallet.g_coins if wallet else 0,
            "gems": wallet.g_gems if wallet else 0,
        },
        "level": profile.level if profile else 1,
        "experience": profile.experience if profile else 0,
        "display_name": (
            profile.display_name
            if profile and profile.display_name
            else user.first_name
        ),
    }
