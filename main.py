import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from config import BOT_TOKEN
from bot.handlers import user_commands
from bot.middlewares.db_session import DbSessionMiddleware 
from bot.handlers import user_commands, account_mgmt, proxy_mgmt, navigation, stock_mgmt, settings_mgmt, orders_mgmt
from bot.database.engine import session_maker
from bot.workers.scheduler import start_scheduler

# Танзими логирование (барои дидани хатогиҳо)
logging.basicConfig(level=logging.INFO)

async def set_main_menu(bot: Bot):
    # Рӯйхати командаҳо барои менюи кабуди Telegram
    main_menu_commands = [
        BotCommand(command="/start", description="Старт"),
        BotCommand(command="/help", description="Помощь"),
        BotCommand(command="/sub", description="Подписка"),
        BotCommand(command="/sub_review", description="Подписка за отзыв"),
        BotCommand(command="/scan", description="Диагностика"),
        BotCommand(command="/free", description="Бесплатная подписка"),
        BotCommand(command="/send_meme", description="Предложить мем"),
        BotCommand(command="/faq", description="FAQ"),
        BotCommand(command="/anon_send", description="Анон. сообщение"),
        BotCommand(command="/policy", description="Политика"),
    ]
    await bot.set_my_commands(main_menu_commands)

async def main():
    # 1. Сохтани объектҳои асосӣ
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    dp.update.middleware(DbSessionMiddleware(session_pool=session_maker))

    # 2. Пайваст кардани роутерҳо (handlers)
    dp.include_router(user_commands.router)
    dp.include_router(account_mgmt.router)
    dp.include_router(proxy_mgmt.router)  
    dp.include_router(navigation.router)
    dp.include_router(stock_mgmt.router)
    dp.include_router(settings_mgmt.router)
    dp.include_router(orders_mgmt.router)
    # 3. Танзими меню
    await set_main_menu(bot)

    asyncio.create_task(start_scheduler())

    # 4. Оғози бот
    print("Бот ба кор даромад...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот хомӯш шуд.")