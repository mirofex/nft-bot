import asyncio
import hmac
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from alembic import command
from alembic.config import Config
from aiogram import Bot, Dispatcher
from aiogram.types import Update
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

from config.settings import get_settings
from database.connection import check_database, close_database
from backend.handlers.start import router as start_router
from backend.routers.gift_hunt import router as gift_hunt_router
from backend.routers.gift_battle import router as gift_battle_router
from backend.routers.gift_league import router as gift_league_router
settings = get_settings()

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("giftverse")

bot = Bot(token=settings.bot_token)
dispatcher = Dispatcher()
dispatcher.include_router(start_router)


def run_migrations():
    project_root = Path(__file__).resolve().parent.parent
    alembic_config = Config(str(project_root / "alembic.ini"))
    command.upgrade(alembic_config, "head")


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting GIFTVERSE")

    try:
        await asyncio.to_thread(run_migrations)
        logger.info("Database migrations applied")

        await check_database()
        logger.info("Database connection established")

        if settings.app_url:
            await bot.set_webhook(
                url=f"{settings.app_url}/telegram/webhook",
                secret_token=settings.webhook_secret,
                allowed_updates=dispatcher.resolve_used_update_types(),
                drop_pending_updates=False,
            )
            logger.info("Telegram webhook configured")

        yield

    finally:
        await bot.session.close()
        await close_database()
        logger.info("GIFTVERSE stopped")


app = FastAPI(
    title="GIFTVERSE API",
    description="Telegram Gifts gaming and social ecosystem",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(gift_hunt_router)
app.include_router(gift_battle_router)
app.include_router(gift_league_router)
@app.get("/")
async def root():
    return {
        "project": "GIFTVERSE",
        "status": "online",
        "version": "1.0.0",
    }


@app.get("/health")
async def health():
    return {
        "status": "healthy",
        "service": "giftverse-api",
    }


@app.post("/telegram/webhook")
async def telegram_webhook(
    request: Request,
    secret_header: str | None = Header(
        default=None,
        alias="X-Telegram-Bot-Api-Secret-Token",
    ),
):
    if not secret_header or not hmac.compare_digest(
        secret_header,
        settings.webhook_secret,
    ):
        raise HTTPException(
            status_code=403,
            detail="Invalid webhook secret",
        )

    try:
        update_data = await request.json()
        update = Update.model_validate(
            update_data,
            context={"bot": bot},
        )

        await dispatcher.feed_update(bot, update)
        return JSONResponse({"ok": True})

    except Exception:
        logger.exception("Failed to process Telegram update")
        raise HTTPException(
            status_code=500,
            detail="Update processing failed",
        )

