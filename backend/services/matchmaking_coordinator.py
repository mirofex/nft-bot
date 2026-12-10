import json
import uuid
from datetime import datetime, timezone

from backend.services.matchmaking import (
    QueuePlayer,
    get_rating_range,
)
from backend.services.redis_matchmaking import matchmaking_redis


class MatchmakingCoordinator:
    LOCK_TTL_SECONDS = 10
    MATCH_TTL_SECONDS = 3600

    async def find_match(
        self,
        player: QueuePlayer,
    ) -> dict | None:
        redis = matchmaking_redis.redis

        lock_key = (
            f"giftverse:matchmaking:lock:{player.team_size}"
        )
        lock_token = str(uuid.uuid4())

        acquired = await redis.set(
            lock_key,
            lock_token,
            nx=True,
            ex=self.LOCK_TTL_SECONDS,
        )

        if not acquired:
            return None

        try:
            now = datetime.now(timezone.utc)

            rating_range = get_rating_range(
                player.queued_at,
                now,
            )

            candidates = await matchmaking_redis.get_candidates(
                player,
                rating_range,
            )

            if not candidates:
                return None

            opponent = candidates[0]
            match_id = str(uuid.uuid4())

            match_data = {
                "match_id": match_id,
                "status": "ready",
                "team_size": player.team_size,
                "created_at": now.isoformat(),
                "players": [
                    {
                        "user_id": player.user_id,
                        "rating": player.rating,
                    },
                    {
                        "user_id": opponent.user_id,
                        "rating": opponent.rating,
                    },
                ],
            }

            match_key = f"giftverse:match:{match_id}"

            pipeline = redis.pipeline(transaction=True)

            pipeline.zrem(
                matchmaking_redis._queue_key(player.team_size),
                player.user_id,
                opponent.user_id,
            )

            pipeline.delete(
                matchmaking_redis._player_key(player.user_id),
                matchmaking_redis._player_key(opponent.user_id),
            )

            pipeline.set(
                match_key,
                json.dumps(match_data),
                ex=self.MATCH_TTL_SECONDS,
            )

            await pipeline.execute()

            return match_data

        finally:
            release_lock_script = """
            if redis.call("GET", KEYS[1]) == ARGV[1] then
                return redis.call("DEL", KEYS[1])
            end
            return 0
            """

            await redis.eval(
                release_lock_script,
                1,
                lock_key,
                lock_token,
            )


matchmaking_coordinator = MatchmakingCoordinator()

