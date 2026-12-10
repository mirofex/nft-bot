
import json
from datetime import datetime, timezone

from redis.asyncio import Redis

from config.settings import get_settings
from backend.services.matchmaking import QueuePlayer


class RedisMatchmaking:
    def __init__(self):
        self.redis = Redis.from_url(
            get_settings().redis_url,
            decode_responses=True,
        )

    @staticmethod
    def _queue_key(team_size: int) -> str:
        return f"giftverse:matchmaking:queue:{team_size}"

    @staticmethod
    def _player_key(user_id: str) -> str:
        return f"giftverse:matchmaking:player:{user_id}"

    async def enqueue(self, player: QueuePlayer) -> None:
        if player.team_size not in (1, 2, 3, 5, 7):
            raise ValueError("Unsupported team size")

        if player.rating < 0:
            raise ValueError("Rating cannot be negative")

        data = {
            "user_id": player.user_id,
            "rating": player.rating,
            "league": player.league,
            "queued_at": player.queued_at.astimezone(
                timezone.utc
            ).isoformat(),
            "team_size": player.team_size,
        }

        pipeline = self.redis.pipeline(transaction=True)

        pipeline.set(
            self._player_key(player.user_id),
            json.dumps(data),
            ex=3600,
        )

        pipeline.zadd(
            self._queue_key(player.team_size),
            {player.user_id: player.rating},
        )

        await pipeline.execute()

    async def remove(
        self,
        user_id: str,
        team_size: int,
    ) -> None:
        pipeline = self.redis.pipeline(transaction=True)

        pipeline.zrem(
            self._queue_key(team_size),
            user_id,
        )

        pipeline.delete(
            self._player_key(user_id)
        )

        await pipeline.execute()

    async def get_candidates(
        self,
        player: QueuePlayer,
        rating_range: int,
    ) -> list[QueuePlayer]:
        queue_key = self._queue_key(player.team_size)

        user_ids = await self.redis.zrangebyscore(
            queue_key,
            max(0, player.rating - rating_range),
            player.rating + rating_range,
        )

        candidates = []

        for user_id in user_ids:
            if user_id == player.user_id:
                continue

            raw_data = await self.redis.get(
                self._player_key(user_id)
            )

            if raw_data is None:
                await self.redis.zrem(queue_key, user_id)
                continue

            try:
                data = json.loads(raw_data)

                candidate = QueuePlayer(
                    user_id=data["user_id"],
                    rating=int(data["rating"]),
                    league=data["league"],
                    queued_at=datetime.fromisoformat(
                        data["queued_at"]
                    ),
                    team_size=int(data["team_size"]),
                )

                candidates.append(candidate)

            except (ValueError, KeyError, TypeError):
                await self.remove(
                    user_id,
                    player.team_size,
                )

        return sorted(
            candidates,
            key=lambda candidate: (
                abs(candidate.rating - player.rating),
                candidate.queued_at,
            ),
        )

    async def close(self) -> None:
        await self.redis.aclose()


matchmaking_redis = RedisMatchmaking()
