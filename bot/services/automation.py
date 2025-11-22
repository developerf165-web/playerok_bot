# bot/services/automation.py

import json
import asyncio
from datetime import datetime
from playwright.async_api import async_playwright
from sqlalchemy.ext.asyncio import AsyncSession
from aiogram import Bot

# Импорты из нашего проекта
from bot.database.models import Account
from bot.database.requests import add_order, fetch_valid_key
from bot.utils.security import decrypt_data
from bot.utils.notify_admin import send_alert

# --- 1. ФУНКЦИЯ ДОСТАВКИ ТОВАРА (АВТО-ВЫДАЧА) ---
async def deliver_goods(page, buyer_name: str, goods_data: str):
    """
    Переходит в чат к покупателю и отправляет товар.
    """
    try:
        print(f"[Auto-Delivery] 🚚 Попытка отправки для {buyer_name}...")
        
        # Переходим в чаты
        await page.goto("https://playerok.com/chat", timeout=60000)
        await page.wait_for_timeout(2000)

        # ПОИСК ЧАТА
        # 1. Пробуем найти через поиск (если есть поле поиска)
        search_input = await page.query_selector("input[placeholder*='Поиск']")
        chat_found = False

        if search_input:
            await search_input.fill(buyer_name)
            await page.wait_for_timeout(2000)
            # Кликаем на первый результат
            first_chat = await page.query_selector(".chat-item")
            if first_chat:
                await first_chat.click()
                chat_found = True
        
        # 2. Если поиск не сработал, открываем первый "Непрочитанный" (обычно покупатель пишет первым)
        if not chat_found:
            unread_chat = await page.query_selector(".chat-list .unread")
            if unread_chat:
                await unread_chat.click()
                chat_found = True
        
        if chat_found:
            await page.wait_for_timeout(2000)
            
            # Ввод текста
            textarea = await page.query_selector("textarea")
            if textarea:
                text_to_send = (
                    f"Спасибо за покупку! ✅\n"
                    f"Ваш заказ:\n\n{goods_data}\n\n"
                    f"Буду благодарен за отзыв! ⭐"
                )
                await textarea.fill(text_to_send)
                await page.keyboard.press("Enter")
                print(f"[Auto-Delivery] ✅ Товар успешно отправлен {buyer_name}!")
                return True
            else:
                print("[Auto-Delivery] ❌ Не найдено поле ввода текста.")
        else:
            print(f"[Auto-Delivery] ❌ Чат с {buyer_name} не найден.")
            
        return False

    except Exception as e:
        print(f"[Auto-Delivery] Ошибка: {e}")
        return False


# --- 2. ФУНКЦИЯ ПРОВЕРКИ ПРОДАЖ ---
async def check_orders_on_page(page, account: Account, session: AsyncSession, bot: Bot, user_telegram_id: int):
    try:
        print(f"[Worker] 📦 Проверка продаж для {account.name}...")
        await page.goto("https://playerok.com/profile/history", timeout=60000)
        await page.wait_for_timeout(3000)
        
        # Ищем элементы заказов (Селектор .history-item примерный, нужно проверять на сайте!)
        items = await page.query_selector_all(".history-item") 
        
        if not items:
            print("[Worker] Список заказов пуст или селектор неверный.")
            return

        count_new = 0
        for item in items:
            # Парсинг данных заказа
            id_el = await item.query_selector(".id")
            order_site_id = await id_el.inner_text() if id_el else "Unknown"
            
            title_el = await item.query_selector(".title")
            title = await title_el.inner_text() if title_el else "Товар"
            
            price_el = await item.query_selector(".price")
            price = await price_el.inner_text() if price_el else "0"
            
            buyer_el = await item.query_selector(".user")
            buyer = await buyer_el.inner_text() if buyer_el else "Аноним"
            
            # Сохраняем в базу
            is_new = await add_order(session, account.id, order_site_id, title, price, buyer)
            
            if is_new:
                count_new += 1
                print(f"[Worker] 🔥 НОВАЯ ПРОДАЖА: {title} | {price}")
                
                # 1. Уведомление Админу о продаже
                alert_text = (
                    f"💰 <b>Новый заказ!</b>\n\n"
                    f"📦 Товар: {title}\n"
                    f"💵 Цена: {price}\n"
                    f"👤 Покупатель: {buyer}\n"
                    f"🤖 Аккаунт: {account.name}"
                )
                await send_alert(bot, alert_text, user_telegram_id)

                # 2. ПОПЫТКА АВТО-ВЫДАЧИ (СКЛАД)
                print(f"[Worker] Ищу товар на складе для: {title}...")
                goods_data = await fetch_valid_key(session, title)
                
                if goods_data:
                    print(f"[Worker] 📦 Товар найден! Выполняю доставку...")
                    sent = await deliver_goods(page, buyer, goods_data)
                    
                    if sent:
                        await send_alert(bot, f"✅ <b>Авто-выдача успешна!</b>\nТовар отправлен покупателю {buyer}.", user_telegram_id)
                    else:
                        await send_alert(bot, f"⚠️ <b>Ошибка выдачи!</b>\nТовар списан, но не отправлен (чат не найден).", user_telegram_id)
                else:
                    print("[Worker] Товара нет на складе (или триггер не совпал).")

        if count_new == 0:
            print("[Worker] Новых продаж нет.")

    except Exception as e:
        print(f"[Worker] ❌ Ошибка при проверке заказов: {e}")


# --- 3. ФУНКЦИЯ АВТО-ОТВЕТЧИКА ---
async def check_chats_and_reply(page, account: Account):
    try:
        print(f"[Worker] 💬 Проверка чатов для {account.name}...")
        await page.goto("https://playerok.com/chat", timeout=60000)
        
        if "login" in page.url:
            print(f"[Worker] ❌ {account.name}: Cookie expired во время проверки чатов!")
            return

        # Ищем непрочитанные (селектор примерный)
        unread_chats = await page.query_selector_all(".chat-list .unread")
        
        if unread_chats:
            print(f"[Worker] Найдено {len(unread_chats)} новых диалогов.")
            
            # Открываем первый
            chat = unread_chats[0]
            await chat.click()
            await page.wait_for_timeout(2000)
            
            # Пишем ответ
            input_box = await page.query_selector("textarea") 
            
            if input_box:
                await input_box.fill(account.welcome_text)
                await page.keyboard.press("Enter")
                print(f"[Worker] ✉️ Авто-ответ отправлен!")
                await page.wait_for_timeout(1000)
            else:
                print("[Worker] Не найдено поле ввода сообщения.")
        else:
            print("[Worker] Новых сообщений нет.")
            
    except Exception as e:
        print(f"[Worker] ❌ Ошибка авто-ответчика: {e}")


# --- 4. ГЛАВНАЯ ФУНКЦИЯ (ЗАПУСКАЕТСЯ ИЗ SCHEDULER) ---
async def process_one_account(account: Account, session: AsyncSession, bot: Bot, user_telegram_id: int):
    """
    Основная функция, которая запускает браузер и вызывает остальные проверки.
    """
    print(f"[Worker] 🚀 Запуск сессии: {account.name}...")

    # Настройка прокси
    proxy_config = None
    if account.proxy:
        parts = account.proxy.ip_port.split(":")
        if len(parts) == 4:
            proxy_config = {"server": f"http://{parts[0]}:{parts[1]}", "username": parts[2], "password": parts[3]}
        elif len(parts) == 2:
            proxy_config = {"server": f"http://{parts[0]}:{parts[1]}"}

    async with async_playwright() as p:
        # headless=True для работы на сервере (без окна)
        browser = await p.chromium.launch(headless=True)
        
        context_args = {"user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"}
        if proxy_config:
            context_args["proxy"] = proxy_config
            
        context = await browser.new_context(**context_args)
        
        try:
            # Проверка наличия куки
            if not account.cookie_data:
                print(f"[Worker] ❌ Нет cookies для {account.name}")
                return

            # Загрузка куки
            cookies = json.loads(decrypt_data(account.cookie_data))
            await context.add_cookies(cookies)
            
            page = await context.new_page()
            
            # Проверка входа
            await page.goto("https://playerok.com/profile", timeout=60000)
            
            if "login" in page.url:
                print(f"[Worker] ❌ Аккаунт {account.name}: Cookies истекли")
                
                # Деактивация аккаунта и уведомление
                account.is_active = False
                await session.commit()
                await send_alert(bot, f"⚠️ <b>Аккаунт {account.name} отключен!</b>\nПричина: Истекли Cookies. Обновите их.", user_telegram_id)
                return

            print(f"[Worker] ✅ {account.name} Online.")
            
            # 1. ПРОВЕРКА ПРОДАЖ И ВЫДАЧА
            await check_orders_on_page(page, account, session, bot, user_telegram_id)
            
            # 2. АВТО-ОТВЕТЧИК
            if account.auto_reply_enabled and account.welcome_text:
                await check_chats_and_reply(page, account)

            # Обновление времени
            account.last_check = datetime.now()
            await session.commit()

        except Exception as e:
            print(f"[Worker] 💥 Критическая ошибка на аккаунте {account.name}: {e}")
        
        finally:
            await browser.close()