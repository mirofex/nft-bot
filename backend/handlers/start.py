
import logging

from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message
from sqlalchemy import select

from database.connection import AsyncSessionLocal
from database.models import User, Wallet, Profile


router = Router()
logger = logging.getLogger("giftverse.start")


@router.message(CommandStart())
async def start_handler(message: Message):
    telegram_user = message.from_user

    if telegram_user is None:
        return

    async with AsyncSessionLocal() as session:
        result = await session.execute(
            select(User).where(
                User.telegram_id == telegram_user.id
            )
        )

        user = result.scalar_one_or_none()

        if user is None:
            user = User(
                telegram_id=telegram_user.id,
                username=telegram_user.username,
                first_name=telegram_user.first_name,
                language=(
                    telegram_user.language_code[:2]
                    if telegram_user.language_code
                    else "ru"
                ),
                wallet=Wallet(),
                profile=Profile(
                    display_name=telegram_user.first_name
                ),
            )

            session.add(user)
            await session.commit()

            logger.info(
                "New user registered: %s",
                telegram_user.id,
            )

        elif user.is_blocked:
            await message.answer(
                "Ваш аккаунт временно ограничен."
            )
            return

        else:
            user.username = telegram_user.username
            user.first_name = telegram_user.first_name
            await session.commit()

    await message.answer(
        "Добро пожаловать в GIFTVERSE!\n\n"
        "Твоя игровая экосистема Telegram Gifts.\n\n"
        "Твой профиль создан. Скоро здесь появятся "
        "коллекции, соревнования, задания и рынок."
    )
