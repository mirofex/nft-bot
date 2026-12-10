import json
from datetime import datetime, timezone

from fastapi import HTTPException

from backend.services.redis_matchmaking import matchmaking_redis
from backend.services.gift_battle import (
    BattleParticipant,
    BattleMode,
    run_battle,
    GiftStats,
)


class BattleSessionService:
    MATCH_TTL_SECONDS = 3600

    def _match_key(self, match_id: str) -> str:
        return f"giftverse:match:{match_id}"

    async def get_match(self, match_id: str) -> dict:
        if not match_id or len(match_id) > 100:
            raise HTTPException(400, "Invalid match ID")

        raw = await matchmaking_redis.redis.get(
            self._match_key(match_id)
        )

        if raw is None:
            raise HTTPException(404, "Match not found")

        return json.loads(raw)

    async def start_match(
        self,
        match_id: str,
        user_id: str,
    ) -> dict:
        redis = matchmaking_redis.redis
        key = self._match_key(match_id)

        async with redis.pipeline(transaction=True) as pipe:
            while True:
                try:
                    await pipe.watch(key)

                    raw = await pipe.get(key)

                    if raw is None:
                        raise HTTPException(404, "Match not found")

                    match = json.loads(raw)

                    if user_id not in [
                        player["user_id"]
                        for player in match["players"]
                    ]:
                        raise HTTPException(403, "Not your match")

                    if match["status"] == "finished":
                        raise HTTPException(409, "Match finished")

                    if match["status"] == "ready":
                        match["status"] = "active"
                        match["started_at"] = (
                            datetime.now(timezone.utc).isoformat()
                        )

                    pipe.multi()
                    pipe.set(
                        key,
                        json.dumps(match),
                        ex=self.MATCH_TTL_SECONDS,
                    )
                    await pipe.execute()

                    return match

                except HTTPException:
                    raise
                except Exception:
                    await pipe.reset()
                    continue

    async def finish_match(
        self,
        match_id: str,
        user_id: str,
        winner_user_id: str | None,
    ) -> dict:
        redis = matchmaking_redis.redis
        key = self._match_key(match_id)

        async with redis.pipeline(transaction=True) as pipe:
            while True:
                try:
                    await pipe.watch(key)

                    raw = await pipe.get(key)

                    if raw is None:
                        raise HTTPException(404, "Match not found")

                    match = json.loads(raw)

                    player_ids = [
                        player["user_id"]
                        for player in match["players"]
                    ]

                    if user_id not in player_ids:
                        raise HTTPException(403, "Not your match")

                    if match["status"] != "active":
                        raise HTTPException(409, "Match is not active")

                    if winner_user_id not in player_ids + [None]:
                        raise HTTPException(400, "Invalid winner")

                    match["status"] = "finished"
                    match["winner_user_id"] = winner_user_id
                    match["finished_at"] = (
                        datetime.now(timezone.utc).isoformat()
                    )

                    pipe.multi()
                    pipe.set(
                        key,
                        json.dumps(match),
                        ex=self.MATCH_TTL_SECONDS,
                    )
                    await pipe.execute()

                    return match

                except HTTPException:
                    raise
                except Exception:
                    await pipe.reset()
                    continue


battle_session_service = BattleSessionService()
