import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.types import BotCommand

from config import BOT_TOKEN
from config.logging import setup_logging
from config.settings import print_config
from bot.handlers import user_commands, proxy_mgmt, navigation, stock_mgmt, settings_mgmt, orders_mgmt, chats_mgmt, stats_mgmt, auto_reply_mgmt, order_mgmt, customer_mgmt
from bot.handlers.account_steps import router as account_mgmt
from bot.middlewares.db_session import DbSessionMiddleware
from bot.database.engine import session_maker
from bot.workers.scheduler import start_scheduler

async def set_main_menu(bot: Bot):
    """Установка главного меню команд бота"""
    main_menu_commands = [
        BotCommand(command="/start", description="🏠 Главное меню"),
        BotCommand(command="/help", description="❓ Справка по командам"),
        BotCommand(command="/faq", description="💡 Частые вопросы"),
        BotCommand(command="/sub", description="💎 Подписка"),
        BotCommand(command="/sub_review", description="⭐ Подписка за отзыв"),
        BotCommand(command="/free", description="🎁 Бесплатная подписка"),
        BotCommand(command="/scan", description="🔍 Диагностика системы"),
        BotCommand(command="/send_meme", description="😄 Предложить мем"),
        BotCommand(command="/anon_send", description="📨 Анонимное сообщение"),
        BotCommand(command="/policy", description="📜 Политика конфиденциальности"),
    ]
    await bot.set_my_commands(main_menu_commands)

async def main():
    """Главная функция запуска бота"""
    # 1. Создание основных объектов
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # 2. Подключение middleware для работы с БД
    dp.update.middleware(DbSessionMiddleware(session_pool=session_maker))

    # 3. Подключение роутеров (handlers)
    dp.include_router(user_commands.router)
    dp.include_router(account_mgmt)
    dp.include_router(proxy_mgmt.router)  
    dp.include_router(navigation.router)
    dp.include_router(stock_mgmt.router)
    dp.include_router(settings_mgmt.router)
    dp.include_router(orders_mgmt.router)
    dp.include_router(chats_mgmt.router)
    dp.include_router(stats_mgmt.router)
    dp.include_router(auto_reply_mgmt.router)  # 🆕 Auto-Reply
    dp.include_router(order_mgmt.router)  # 🆕 Order Monitoring
    dp.include_router(customer_mgmt.router)  # 🆕 Customer Management
    
    # 4. Установка главного меню команд
    await set_main_menu(bot)

    # 5. Запуск планировщика задач (мониторинг Playerok)
    asyncio.create_task(start_scheduler())

    # 6. Запуск бота
    print("🚀 Бот успешно запущен и готов к работе!")
    await dp.start_polling(bot)

if __name__ == "__main__":
    # Танзими логинг
    setup_logging()
    
    # Нишон додани конфигуратсия
    print_config()
    
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("⏹ Бот остановлен пользователем")
    except Exception as e:
        print(f"❌ Критическая ошибка: {e}")