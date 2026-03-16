import asyncio
import pathlib
from contextlib import asynccontextmanager
from typing import AsyncGenerator

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from fastapi import FastAPI, status
from loguru import logger

from app.config import settings
from app.database import Base, engine
from app.handlers import router
from app.logger import setup_logging


def _create_bot() -> Bot:
    return Bot(
        token=settings.BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )


def _create_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(router)
    return dp


async def _init_database() -> None:
    pathlib.Path("data").mkdir(parents=True, exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("Database tables ensured")


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    pathlib.Path("logs").mkdir(parents=True, exist_ok=True)
    setup_logging(settings.LOG_LEVEL)
    logger.info("Starting application")

    await _init_database()

    bot = _create_bot()
    dp = _create_dispatcher()

    polling_task = asyncio.create_task(
        dp.start_polling(bot, handle_signals=False)
    )
    logger.info("Bot polling started")

    logger.info("Application started successfully")
    yield

    logger.info("Shutting down application")

    polling_task.cancel()
    await asyncio.gather(polling_task, return_exceptions=True)

    await bot.session.close()
    await engine.dispose()
    logger.info("Application shut down cleanly")


app = FastAPI(
    title="Telegram Message Bot",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None,
    redoc_url=None,
)


@app.get("/health", status_code=status.HTTP_200_OK)
async def health() -> dict:
    return {"status": "ok"}
