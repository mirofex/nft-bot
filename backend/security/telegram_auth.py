
import hashlib
import hmac
import json
import time
from urllib.parse import parse_qsl

from fastapi import HTTPException

from config.settings import get_settings


def verify_telegram_init_data(
    init_data: str,
    max_age_seconds: int = 86400,
) -> dict:
    if not init_data:
        raise HTTPException(
            status_code=401,
            detail="Missing Telegram authentication data",
        )

    try:
        parsed = dict(parse_qsl(init_data, keep_blank_values=True))
        received_hash = parsed.pop("hash", None)

        if not received_hash:
            raise ValueError("Missing hash")

        data_check_string = "\n".join(
            f"{key}={value}"
            for key, value in sorted(parsed.items())
        )

        secret_key = hmac.new(
            b"WebAppData",
            get_settings().bot_token.encode(),
            hashlib.sha256,
        ).digest()

        calculated_hash = hmac.new(
            secret_key,
            data_check_string.encode(),
            hashlib.sha256,
        ).hexdigest()

        if not hmac.compare_digest(calculated_hash, received_hash):
            raise ValueError("Invalid signature")

        auth_date = int(parsed["auth_date"])
        current_time = int(time.time())

        if auth_date > current_time + 60:
            raise ValueError("Invalid authentication date")

        if current_time - auth_date > max_age_seconds:
            raise ValueError("Authentication data expired")

        user = json.loads(parsed["user"])

        if not isinstance(user.get("id"), int):
            raise ValueError("Invalid Telegram user")

        return user

    except (ValueError, KeyError, TypeError, json.JSONDecodeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired Telegram authentication",
        )
