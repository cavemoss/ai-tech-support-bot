import asyncio
import logging

from aiogram import Bot, Dispatcher

from src.bot.handlers import router
from src.config import TELEGRAM_TOKEN

logging.basicConfig(level=logging.INFO)


async def main() -> None:
    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is not set.")

    bot = Bot(token=TELEGRAM_TOKEN)
    dispatcher = Dispatcher()
    dispatcher.include_router(router)

    await dispatcher.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
