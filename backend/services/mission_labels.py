
MISSION_LABELS = {
    "daily_battles_3": "Сыграй 3 сражения",
    "daily_market_1": "Посети Gift Market",
    "daily_profile_1": "Открой свой профиль",
}


def get_mission_label(mission_id: str) -> str:
    return MISSION_LABELS.get(
        mission_id,
        "Ежедневное задание",
    )
