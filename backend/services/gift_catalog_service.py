from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database.gift_models import GiftCatalogItem, UserGift
from backend.services.gift_battle import GiftStats


async def get_verified_user_gifts(
    session: AsyncSession,
    user_id: UUID,
    limit: int = 7,
) -> list[GiftStats]:
    """
    Возвращает подтверждённые подарки пользователя,
    которые доступны для Gift Battle.
    """

    limit = max(1, min(limit, 7))

    query = (
        select(GiftCatalogItem, UserGift)
        .join(
            UserGift,
            UserGift.telegram_gift_id == GiftCatalogItem.telegram_gift_id,
        )
        .where(
            UserGift.user_id == user_id,
            UserGift.is_verified.is_(True),
            GiftCatalogItem.is_active.is_(True),
        )
        .order_by(UserGift.acquired_at.asc())
        .limit(limit)
    )

    result = await session.execute(query)
    rows = result.all()

    gifts = []

    for catalog_item, user_gift in rows:
        gift = GiftStats(
            gift_id=catalog_item.telegram_gift_id,
            name=catalog_item.name,
            rarity=catalog_item.rarity,
            power=catalog_item.power,
            defense=catalog_item.defense,
            speed=catalog_item.speed,
            luck=catalog_item.luck,
        )

        gift.validate()
        gifts.append(gift)

    return gifts


async def get_user_gift_count(
    session: AsyncSession,
    user_id: UUID,
) -> int:
    """
    Возвращает количество подтверждённых подарков пользователя.
    """

    query = (
        select(UserGift.id)
        .join(
            GiftCatalogItem,
            UserGift.telegram_gift_id == GiftCatalogItem.telegram_gift_id,
        )
        .where(
            UserGift.user_id == user_id,
            UserGift.is_verified.is_(True),
            GiftCatalogItem.is_active.is_(True),
        )
    )

    result = await session.execute(query)
    return len(result.all())
