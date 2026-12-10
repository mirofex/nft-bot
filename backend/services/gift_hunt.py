
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Optional


class MissionType(str, Enum):
    DAILY = "daily"
    WEEKLY = "weekly"
    SECRET = "secret"
    SEASONAL = "seasonal"


class MissionStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    CLAIMED = "claimed"
    EXPIRED = "expired"


@dataclass(frozen=True)
class MissionReward:
    coins: int = 0
    gems: int = 0
    experience: int = 0


@dataclass
class Mission:
    id: str
    title: str
    description: str
    mission_type: MissionType
    target: int
    reward: MissionReward
    progress: int = 0
    status: MissionStatus = MissionStatus.ACTIVE
    expires_at: Optional[datetime] = None

    @property
    def progress_percent(self) -> int:
        if self.target <= 0:
            return 0

        return min(100, int(self.progress / self.target * 100))

    @property
    def is_completed(self) -> bool:
        return self.progress >= self.target

    def add_progress(self, amount: int = 1) -> bool:
        if amount <= 0:
            return False

        if self.status != MissionStatus.ACTIVE:
            return False

        if self.expires_at and datetime.now(timezone.utc) >= self.expires_at:
            self.status = MissionStatus.EXPIRED
            return False

        self.progress = min(self.target, self.progress + amount)

        if self.is_completed:
            self.status = MissionStatus.COMPLETED
            return True

        return False

    def claim(self) -> Optional[MissionReward]:
        if self.status != MissionStatus.COMPLETED:
            return None

        self.status = MissionStatus.CLAIMED
        return self.reward


def create_daily_missions() -> list[Mission]:
    tomorrow = datetime.now(timezone.utc) + timedelta(days=1)

    return [
        Mission(
            id="daily_battles_3",
            title="Первые сражения",
            description="Заверши 3 игровых сражения.",
            mission_type=MissionType.DAILY,
            target=3,
            reward=MissionReward(coins=100, experience=50),
            expires_at=tomorrow,
        ),
        Mission(
            id="daily_market_1",
            title="Торговый день",
            description="Совершить одно действие на виртуальном рынке.",
            mission_type=MissionType.DAILY,
            target=1,
            reward=MissionReward(coins=75, experience=35),
            expires_at=tomorrow,
        ),
        Mission(
            id="daily_profile_1",
            title="Знакомство",
            description="Открой свой профиль GIFTVERSE.",
            mission_type=MissionType.DAILY,
            target=1,
            reward=MissionReward(coins=50, experience=20),
            expires_at=tomorrow,
        ),
    ]
