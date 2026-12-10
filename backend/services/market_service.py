
from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.gift_models import UserGift, GiftCatalogItem
from database.market_models import MarketListing
from database.models import Wallet


class MarketError(Exception):
    pass


async def create_listing(
    session: AsyncSession,
    seller_id: UUID,
    gift_instance_id: UUID,
    price: int,
) -> dict:
    if price <= 0:
        raise MarketError("Цена должна быть больше нуля")

    try:
        gift_result = await session.execute(
            select(UserGift)
            .where(
                UserGift.id == gift_instance_id,
                UserGift.user_id == seller_id,
            )
            .with_for_update()
        )
        gift = gift_result.scalar_one_or_none()

        if gift is None:
            raise MarketError("Подарок не найден")

        if not gift.is_verified:
            raise MarketError("Подарок не подтверждён")

        existing_result = await session.execute(
            select(MarketListing.id).where(
                MarketListing.gift_instance_id == gift.id,
                MarketListing.status == "active",
            )
        )

        if existing_result.scalar_one_or_none() is not None:
            raise MarketError("Подарок уже выставлен")

        listing = MarketListing(
            gift_instance_id=gift.id,
            seller_id=seller_id,
            price=price,
            status="active",
        )

        session.add(listing)
        await session.commit()
        await session.refresh(listing)

        return {
            "success": True,
            "listing_id": str(listing.id),
            "price": listing.price,
        }

    except Exception:
        await session.rollback()
        raise


async def get_listings(
    session: AsyncSession,
    limit: int = 30,
    offset: int = 0,
) -> list[dict]:
    limit = max(1, min(limit, 100))
    offset = max(0, offset)

    result = await session.execute(
        select(
            MarketListing,
            UserGift,
            GiftCatalogItem,
        )
        .join(
            UserGift,
            UserGift.id == MarketListing.gift_instance_id,
        )
        .join(
            GiftCatalogItem,
            GiftCatalogItem.telegram_gift_id
            == UserGift.telegram_gift_id,
        )
        .where(
            MarketListing.status == "active",
            UserGift.is_verified.is_(True),
            GiftCatalogItem.is_active.is_(True),
        )
        .order_by(MarketListing.created_at.desc())
        .limit(limit)
        .offset(offset)
    )

    listings = []

    for listing, gift, catalog in result.all():
        listings.append({
            "id": str(listing.id),
            "gift_instance_id": str(gift.id),
            "seller_id": str(listing.seller_id),
            "gift_name": catalog.name,
            "collection_name": catalog.collection_name,
            "rarity": catalog.rarity,
            "image_url": catalog.image_url,
            "price": listing.price,
            "created_at": listing.created_at.isoformat(),
        })

    return listings


async def buy_listing(
    session: AsyncSession,
    buyer_id: UUID,
    listing_id: UUID,
) -> dict:
    try:
        listing_result = await session.execute(
            select(MarketListing)
            .where(MarketListing.id == listing_id)
            .with_for_update()
        )
        listing = listing_result.scalar_one_or_none()

        if listing is None or listing.status != "active":
            raise MarketError("Объявление недоступно")

        if listing.seller_id == buyer_id:
            raise MarketError("Нельзя купить собственный подарок")

        gift_result = await session.execute(
            select(UserGift)
            .where(UserGift.id == listing.gift_instance_id)
            .with_for_update()
        )
        gift = gift_result.scalar_one_or_none()

        if (
            gift is None
            or gift.user_id != listing.seller_id
            or not gift.is_verified
        ):
            raise MarketError("Владение подарком не подтверждено")

        duplicate_result = await session.execute(
            select(UserGift.id).where(
                UserGift.user_id == buyer_id,
                UserGift.telegram_gift_id == gift.telegram_gift_id,
            )
        )

        if duplicate_result.scalar_one_or_none() is not None:
            raise MarketError(
                "У покупателя уже есть такой подарок"
            )

        wallet_result = await session.execute(
            select(Wallet)
            .where(
                Wallet.user_id.in_([buyer_id, listing.seller_id])
            )
            .order_by(Wallet.user_id)
            .with_for_update()
        )

        wallets = {
            wallet.user_id: wallet
            for wallet in wallet_result.scalars().all()
        }

        buyer_wallet = wallets.get(buyer_id)
        seller_wallet = wallets.get(listing.seller_id)

        if buyer_wallet is None or seller_wallet is None:
            raise MarketError("Кошелёк пользователя не найден")

        if buyer_wallet.g_coins < listing.price:
            raise MarketError("Недостаточно G-Coins")

        buyer_wallet.g_coins -= listing.price
        seller_wallet.g_coins += listing.price

        gift.user_id = buyer_id
        listing.status = "sold"
        listing.sold_at = datetime.now(timezone.utc)

        await session.commit()

        return {
            "success": True,
            "message": "Подарок приобретён",
            "price": listing.price,
            "gift_instance_id": str(gift.id),
        }

    except Exception:
        await session.rollback()
        raise


async def cancel_listing(
    session: AsyncSession,
    seller_id: UUID,
    listing_id: UUID,
) -> dict:
    try:
        result = await session.execute(
            select(MarketListing)
            .where(MarketListing.id == listing_id)
            .with_for_update()
        )
        listing = result.scalar_one_or_none()

        if listing is None:
            raise MarketError("Объявление не найдено")

        if listing.seller_id != seller_id:
            raise MarketError("Это не твоё объявление")

        if listing.status != "active":
            raise MarketError("Объявление уже закрыто")

        listing.status = "cancelled"

        await session.commit()

        return {
            "success": True,
            "message": "Объявление снято",
        }

    except Exception:
        await session.rollback()
        raise
