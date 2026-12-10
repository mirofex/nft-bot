import json
from uuid import UUID

from fastapi import HTTPException
from redis.exceptions import RedisError
from sqlalchemy.ext.asyncio import AsyncSession

from backend.services.battle_session import BattleSessionService
from backend.services.gift_battle import (
    BattleParticipant,
    BattleMode,
    run_battle,
)
from backend.services.gift_catalog_service import get_verified_user_gifts
from backend.services.league_service import update_match_ratings
from backend.services.redis_matchmaking import matchmaking_redis


class BattleResolutionService:
    @staticmethod
    async def resolve_match(
        session: AsyncSession,
        match_id: str,
        user_id: UUID,
    ) -> dict:
        lock_key = f"giftverse:match:{match_id}:resolve_lock"
        result_key = f"giftverse:match:{match_id}:result"

        # Только один запрос может рассчитывать бой одновременно.
        locked = await matchmaking_redis.redis.set(
            lock_key,
            str(user_id),
            nx=True,
            ex=30,
        )

        if not locked:
            raise HTTPException(
                status_code=409,
                detail="Бой уже рассчитывается",
            )

        try:
            saved_result = await matchmaking_redis.redis.get(result_key)

            if saved_result:
                return json.loads(saved_result)

            match = await BattleSessionService.get_match(match_id)

            if match.get("status") != "active":
                raise HTTPException(
                    status_code=409,
                    detail="Бой ещё не начат или уже завершён",
                )

            players = match.get("players", [])

            if len(players) != 2:
                raise HTTPException(
                    status_code=400,
                    detail="Некорректный состав боя",
                )

            player_ids = [UUID(str(p["user_id"])) for p in players]

            if user_id not in player_ids:
                raise HTTPException(
                    status_code=403,
                    detail="Вы не участвуете в этом бою",
                )

            first_id, second_id = player_ids
            team_size = int(match.get("team_size", 1))

            if team_size not in (1, 2, 3, 5, 7):
                raise HTTPException(
                    status_code=400,
                    detail="Некорректный размер команды",
                )

            first_gifts = await get_verified_user_gifts(
                session, first_id, team_size
            )
            second_gifts = await get_verified_user_gifts(
                session, second_id, team_size
            )

            if len(first_gifts) < team_size or len(second_gifts) < team_size:
                raise HTTPException(
                    status_code=400,
                    detail="Одному из игроков не хватает подтверждённых подарков",
                )

            first = BattleParticipant(
                user_id=str(first_id),
                gifts=tuple(first_gifts),
            )
            second = BattleParticipant(
                user_id=str(second_id),
                gifts=tuple(second_gifts),
            )

            battle_result = run_battle(
                first,
                second,
                mode=BattleMode.QUICK,
            )

            winner_id = (
                UUID(str(battle_result.winner_id))
                if battle_result.winner_id is not None
                else None
            )

            result_data = {
                "match_id": match_id,
                "status": "finished",
                "first_user_id": str(first_id),
                "second_user_id": str(second_id),
                "winner_id": str(winner_id) if winner_id else None,
                "is_draw": battle_result.is_draw,
                "first_total": battle_result.first_total,
                "second_total": battle_result.second_total,
                "rounds": [
                    {
                        "winner_id": (
                            str(round_result.winner_id)
                            if round_result.winner_id is not None
                            else None
                        ),
                        "first_score": round_result.first_score,
                        "second_score": round_result.second_score,
                    }
                    for round_result in battle_result.rounds
                ],
            }

            # Сохраняем результат до начисления рейтинга.
            await matchmaking_redis.redis.set(
                result_key,
                json.dumps(result_data),
                ex=3600,
            )

            await update_match_ratings(
                session=session,
                match_id=match_id,
                first_user_id=first_id,
                second_user_id=second_id,
                winner_user_id=winner_id,
                mode="quick",
            )

            return result_data

        except RedisError:
            raise HTTPException(
                status_code=503,
                detail="Сервис боя временно недоступен",
            )
        finally:
            await matchmaking_redis.redis.delete(lock_key)

