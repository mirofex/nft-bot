
import hmac
import logging
from contextlib import asynccontextmanager

from aiogram import Bot, Dispatcher
from aiogram.types import Update
from fastapi import FastAPI, Header, HTTPException, Request
from fastapi.responses import JSONResponse

from config.settings import get_settings


settings = get_settings()

logging.basicConfig(
    level=settings.log_level,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger("giftverse")

bot = Bot(token=settings.bot_token)
dispatcher = Dispatcher()
from backend.handlers.start import router as start_router

dispatcher.include_router(start_router)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting GIFTVERSE")

    if settings.app_url:
        webhook_url = f"{settings.app_url}/telegram/webhook"

        await bot.set_webhook(
            url=webhook_url,
            secret_token=settings.webhook_secret,
            allowed_updates=dispatcher.resolve_used_update_types(),
            drop_pending_updates=False,
        )

        logger.info("Telegram webhook configured")

    yield

    logger.info("Stopping GIFTVERSE")

    await bot.session.close()


app = FastAPI(
    title="GIFTVERSE API",
    description="Telegram Gifts gaming and social ecosystem",
    version="1.0.0",
    lifespan=lifespan,
)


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
