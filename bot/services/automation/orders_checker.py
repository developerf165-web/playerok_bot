"""
Проверка новых заказов на сайте - главный координатор
Объединяет парсинг и обработку заказов
"""
from playwright.async_api import Page
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram import Bot

from bot.database.models import Account
from bot.database.requests import add_order, fetch_valid_key
from bot.services.automation.delivery import deliver_goods
from bot.services.automation.orders_parser_1_navigate import navigate_to_orders_page
from bot.services.automation.orders_parser_2_extract import parse_orders_from_page
from bot.utils.notify_admin import send_alert


async def check_orders_on_page(
    page: Page, 
    account: Account, 
    session: AsyncSession, 
    bot: Bot, 
    user_telegram_id: int
):
    """
    Проверка продаж на странице истории заказов
    
    Полный процесс:
    1. Переход на страницу истории
    2. Парсинг элементов заказов
    3. Проверка каждого заказа в БД
    4. Отправка уведомлений о новых
    5. Попытка авто-выдачи товара
    
    Args:
        page: Страница браузера
        account: Аккаунт для проверки
        session: Сессия базы данных
        bot: Экземпляр бота для уведомлений
        user_telegram_id: ID пользователя Telegram
    """
    print(f"\n{'#'*70}")
    print(f"# ПРОВЕРКА ЗАКАЗОВ: {account.name}")
    print(f"{'#'*70}\n")
    
    # ═══════════════════════════════════════════════════════════════
    #  ЭТАП 1: ПЕРЕХОД НА СТРАНИЦУ
    # ═══════════════════════════════════════════════════════════════
    
    success = await navigate_to_orders_page(page, account.name)
    
    if not success:
        print(f"[Orders Checker] ❌ Не удалось перейти на страницу заказов")
        return
    
    # ═══════════════════════════════════════════════════════════════
    #  ЭТАП 2: ПАРСИНГ ЗАКАЗОВ
    # ═══════════════════════════════════════════════════════════════
    
    orders_data = await parse_orders_from_page(page, account.name)
    
    if not orders_data:
        print(f"[Orders Checker] 📭 Заказов не найдено или список пуст")
        return
    
    # ═══════════════════════════════════════════════════════════════
    #  ЭТАП 3: ОБРАБОТКА КАЖДОГО ЗАКАЗА
    # ═══════════════════════════════════════════════════════════════
    
    print(f"\n[Orders Checker] 🔄 Обрабатываю заказы...")
    
    count_new = 0
    
    for i, order_data in enumerate(orders_data, 1):
        print(f"\n[Orders Checker] 📦 [{i}/{len(orders_data)}] Проверяю заказ...")
        print(f"[Orders Checker]    └─ ID: {order_data['order_id']}")
        print(f"[Orders Checker]    └─ Товар: {order_data['title'][:30]}...")
        
        # Добавляем в БД (вернет True если новый)
        is_new = await add_order(
            session, 
            account.id, 
            order_data['order_id'],
            order_data['title'], 
            order_data['price'], 
            order_data['buyer']
        )
        
        if is_new:
            count_new += 1
            
            print(f"[Orders Checker] 🔥 НОВАЯ ПРОДАЖА!")
            print(f"[Orders Checker]    └─ Товар: {order_data['title']}")
            print(f"[Orders Checker]    └─ Цена: {order_data['price']}")
            print(f"[Orders Checker]    └─ Покупатель: {order_data['buyer']}")
            
            # ═══════════════════════════════════════════════════════════
            #  ЭТАП 3.1: УВЕДОМЛЕНИЕ О ПРОДАЖЕ
            # ═══════════════════════════════════════════════════════════
            
            alert_text = (
                f"💰 <b>Новый заказ!</b>\n\n"
                f"📦 Товар: {order_data['title']}\n"
                f"💵 Цена: {order_data['price']}\n"
                f"👤 Покупатель: {order_data['buyer']}\n"
                f"🤖 Аккаунт: {account.name}"
            )
            
            await send_alert(bot, alert_text, user_telegram_id)
            
            print(f"[Orders Checker] 📤 Уведомление отправлено")
            
            # ═══════════════════════════════════════════════════════════
            #  ЭТАП 3.2: ПОПЫТКА АВТО-ВЫДАЧИ
            # ═══════════════════════════════════════════════════════════
            
            print(f"\n[Orders Checker] 🔍 Ищу товар на складе...")
            print(f"[Orders Checker]    └─ Триггер: {order_data['title']}")
            
            goods_data = await fetch_valid_key(session, order_data['title'])
            
            if goods_data:
                print(f"[Orders Checker] ✅ Товар найден на складе!")
                print(f"[Orders Checker]    └─ Данные: {goods_data[:20]}...")
                print(f"[Orders Checker] 📤 Начинаю доставку...")
                
                sent = await deliver_goods(
                    page, 
                    order_data['buyer'], 
                    goods_data
                )
                
                if sent:
                    print(f"[Orders Checker] ✅ Товар доставлен!")
                    
                    await send_alert(
                        bot, 
                        f"✅ <b>Авто-выдача успешна!</b>\n"
                        f"Товар отправлен покупателю {order_data['buyer']}.", 
                        user_telegram_id
                    )
                else:
                    print(f"[Orders Checker] ⚠️ Не удалось доставить товар")
                    
                    await send_alert(
                        bot, 
                        f"⚠️ <b>Ошибка выдачи!</b>\n"
                        f"Товар списан, но не отправлен (чат не найден).", 
                        user_telegram_id
                    )
            else:
                print(f"[Orders Checker] 📭 Товара нет на складе")
                print(f"[Orders Checker]    └─ Или триггер не совпал")
        else:
            print(f"[Orders Checker]    └─ Уже есть в БД")
    
    # ═══════════════════════════════════════════════════════════════
    #  ФИНАЛ: СТАТИСТИКА
    # ═══════════════════════════════════════════════════════════════
    
    print(f"\n{'='*70}")
    print(f"[Orders Checker] 📊 ИТОГИ ПРОВЕРКИ:")
    print(f"[Orders Checker]    └─ Всего заказов: {len(orders_data)}")
    print(f"[Orders Checker]    └─ Новых продаж: {count_new}")
    print(f"{'='*70}\n")
    
    if count_new == 0:
        print(f"[Orders Checker] ✅ Новых продаж нет\n")

