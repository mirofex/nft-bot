import uuid

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    UniqueConstraint,
    func,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from database.connection import Base


class GiftCatalogItem(Base):
    __tablename__ = "gift_catalog"

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    telegram_gift_id: Mapped[str] = mapped_column(
        String(150),
        unique=True,
        nullable=False,
        index=True,
    )

    name: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
    )

    collection_name: Mapped[str] = mapped_column(
        String(150),
        nullable=True,
    )

    rarity: Mapped[int] = mapped_column(
        Integer,
        default=1,
        nullable=False,
    )

    power: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False,
    )

    defense: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False,
    )

    speed: Mapped[int] = mapped_column(
        Integer,
        default=10,
        nullable=False,
    )

    luck: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
    )

    image_url: Mapped[str | None] = mapped_column(
        String(500),
        nullable=True,
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        default=True,
        nullable=False,
    )

    created_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )


class UserGift(Base):
    __tablename__ = "user_gifts"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "telegram_gift_id",
            name="uq_user_telegram_gift",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    telegram_gift_id: Mapped[str] = mapped_column(
        String(150),
        ForeignKey(
            "gift_catalog.telegram_gift_id",
            ondelete="CASCADE",
        ),
        nullable=False,
    )

    is_verified: Mapped[bool] = mapped_column(
        Boolean,
        default=False,
        nullable=False,
    )

    acquired_at: Mapped[DateTime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
    )
