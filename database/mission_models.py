
import uuid

from sqlalchemy import (
    BigInteger,
    Date,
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


class UserMission(Base):
    __tablename__ = "user_missions"

    __table_args__ = (
        UniqueConstraint(
            "user_id",
            "mission_id",
            "period_start",
            name="uq_user_mission_period",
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

    mission_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
    )

    mission_type: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
    )

    period_start: Mapped[object] = mapped_column(
        Date,
        nullable=False,
    )

    progress: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    target: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="active",
    )

    reward_coins: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        default=0,
    )

    reward_gems: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        default=0,
    )

    reward_experience: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
    )

    expires_at: Mapped[object | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    claimed_at: Mapped[object | None] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )

    created_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
