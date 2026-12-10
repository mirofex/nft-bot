
from uuid import UUID

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from backend.security.telegram_auth import verify_telegram_init_data
from backend.services.market_service import (
    MarketError,
    create_listing,
    get_listings,
    buy_listing,
    cancel_listing,
)
from database.connection import get_db
from database.models import User


router = APIRouter(
    prefix="/api/market",
    tags=["Gift Market"],
)


class CreateListingRequest(BaseModel):
    gift_instance_id: UUID
    price: int = Field(gt=0, le=1_000_000_000)


async def get_authenticated_user(
    init_data: str,
    session: AsyncSession,
) -> User:
    try:
        telegram_user = verify_telegram_init_data(init_data)
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid Telegram authorization",
        )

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


def handle_market_error(error: Exception):
    if isinstance(error, MarketError):
        raise HTTPException(
            status_code=409,
            detail=str(error),
        )

    raise error


@router.get("/listings")
async def list_market_listings(
    limit: int = 30,
    offset: int = 0,
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await get_authenticated_user(init_data, session)

    listings = await get_listings(
        session=session,
        limit=limit,
        offset=offset,
    )

    return {
        "success": True,
        "listings": listings,
    }


@router.post("/listings")
async def create_market_listing(
    body: CreateListingRequest,
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await get_authenticated_user(init_data, session)

    try:
        return await create_listing(
            session=session,
            seller_id=user.id,
            gift_instance_id=body.gift_instance_id,
            price=body.price,
        )
    except Exception as error:
        handle_market_error(error)


@router.post("/listings/{listing_id}/buy")
async def buy_market_listing(
    listing_id: UUID,
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await get_authenticated_user(init_data, session)

    try:
        return await buy_listing(
            session=session,
            buyer_id=user.id,
            listing_id=listing_id,
        )
    except Exception as error:
        handle_market_error(error)


@router.post("/listings/{listing_id}/cancel")
async def cancel_market_listing(
    listing_id: UUID,
    init_data: str = Header(alias="X-Telegram-Init-Data"),
    session: AsyncSession = Depends(get_db),
):
    user = await get_authenticated_user(init_data, session)

    try:
        return await cancel_listing(
            session=session,
            seller_id=user.id,
            listing_id=listing_id,
        )
    except Exception as error:
        handle_market_error(error)
