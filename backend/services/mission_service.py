
from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from database.mission_models import UserMission
from backend.services.gift_hunt import create_daily_missions


async def get_daily_missions(
    session: AsyncSession,
    user_id: UUID,
) -> list[UserMission]:
    now = datetime.now(timezone.utc)
    today = now.date()
    tomorrow = datetime.combine(
        today + timedelta(days=1),
        datetime.min.time(),
        tzinfo=timezone.utc,
    )

    missions = create_daily_missions()

    for mission in missions:
        statement = (
            insert(UserMission)
            .values(
                user_id=user_id,
                mission_id=mission.id,
                mission_type=mission.mission_type.value,
                period_start=today,
                progress=0,
                target=mission.target,
                status="active",
                reward_coins=mission.reward.coins,
                reward_gems=mission.reward.gems,
                reward_experience=mission.reward.experience,
                expires_at=tomorrow,
            )
            .on_conflict_do_nothing(
                constraint="uq_user_mission_period"
            )
        )

        await session.execute(statement)

    await session.commit()

    result = await session.execute(
        select(UserMission)
        .where(
            UserMission.user_id == user_id,
            UserMission.period_start == today,
        )
        .order_by(UserMission.mission_id)
    )

    return list(result.scalars().all())


async def add_mission_progress(
    session: AsyncSession,
    user_id: UUID,
    mission_id: str,
    amount: int = 1,
) -> UserMission | None:
    if amount <= 0:
        return None

    today = datetime.now(timezone.utc).date()

    result = await session.execute(
        select(UserMission)
        .where(
            UserMission.user_id == user_id,
            UserMission.mission_id == mission_id,
            UserMission.period_start == today,
        )
        .with_for_update()
    )

    mission = result.scalar_one_or_none()

    if mission is None:
        return None

    if mission.status != "active":
        return mission

    now = datetime.now(timezone.utc)

    if mission.expires_at and now >= mission.expires_at:
        mission.status = "expired"
        await session.commit()
        return mission

    mission.progress = min(
        mission.target,
        mission.progress + amount,
    )

    if mission.progress >= mission.target:
        mission.status = "completed"

    await session.commit()
    await session.refresh(mission)

    return mission
