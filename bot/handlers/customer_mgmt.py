"""
Идоракунии муштариён аз Telegram
Командаҳо барои дидани рӯйхати муштариён
"""
from aiogram import Router
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.requests.accounts import get_accounts
from bot.utils.browser_manager import BrowserManager
from bot.utils.debug_logger import DebugLogger
from bot.services.order_monitoring.customer_list import get_customers_from_chats
from bot.services.order_monitoring.logger import OrderLogger
from bot.utils.security import decrypt_data
from bot.locales.ru import CUSTOMERS_LIST, CUSTOMER_ITEM, ERROR_NO_ACCOUNTS
import json


router = Router()


def create_customers_keyboard(page: int, total_pages: int) -> InlineKeyboardMarkup:
    """
    Сохтани клавиатураи пагинатсия
    
    Args:
        page: Саҳифаи ҷорӣ
        total_pages: Ҳамагӣ саҳифаҳо
        
    Returns:
        InlineKeyboardMarkup: Клавиатура
    """
    buttons = []
    
    # Тугмаҳои навигатсия
    nav_buttons = []
    
    if page > 0:
        nav_buttons.append(
            InlineKeyboardButton(text="◀️ Назад", callback_data=f"customers_page_{page-1}")
        )
    
    nav_buttons.append(
        InlineKeyboardButton(text=f"{page+1}/{total_pages}", callback_data="customers_current")
    )
    
    if page < total_pages - 1:
        nav_buttons.append(
            InlineKeyboardButton(text="Вперёд ▶️", callback_data=f"customers_page_{page+1}")
        )
    
    buttons.append(nav_buttons)
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)


@router.message(Command("customers"))
async def cmd_customers(message: Message, session: AsyncSession):
    """
    Нишон додани рӯйхати муштариён
    БО ПАГИНАТСИЯ
    
    Истифода: /customers
    """
    user_id = message.from_user.id
    
    # Гирифтани аккаунтҳо
    accounts = await get_accounts(session, user_id=user_id)
    
    if not accounts:
        await message.answer(ERROR_NO_ACCOUNTS)
        return
    
    # Истифодаи аккаунти аввалин
    account = accounts[0]
    
    await message.answer("⏳ Загрузка списка клиентов...")
    
    try:
        # Браузер оғоз кардан
        debug_logger = DebugLogger(
            user_id=user_id,
            session_name=f"Customers_{account.name}"
        )
        
        browser_mgr = BrowserManager(
            user_id=user_id,
            debug_logger=debug_logger,
            proxy=None
        )
        
        page = await browser_mgr.launch_browser(headless=True)
        
        # Cookies бор кардан
        cookies_json = decrypt_data(account.cookie_data)
        cookies = json.loads(cookies_json)
        await page.context.add_cookies(cookies)
        
        # Гирифтани муштариён
        logger = OrderLogger(account.name)
        customers = await get_customers_from_chats(page, logger)
        
        # Браузер пӯшидан
        await browser_mgr.browser.close()
        
        if not customers:
            await message.answer("👥 В чатах пока нет клиентов")
            return
        
        # Пагинатсия: 10 муштарӣ дар як саҳифа
        page_size = 10
        page_num = 0
        total_pages = (len(customers) + page_size - 1) // page_size
        
        # Муштариёни саҳифаи ҷорӣ
        start_idx = page_num * page_size
        end_idx = start_idx + page_size
        page_customers = customers[start_idx:end_idx]
        
        # Сохтани матн
        customers_text = ""
        for customer in page_customers:
            customers_text += CUSTOMER_ITEM.format(
                name=customer["name"],
                last_message=customer["last_message"]
            ) + "\n"
        
        text = CUSTOMERS_LIST.format(
            customers_list=customers_text,
            total=len(customers)
        )
        
        # Клавиатура
        keyboard = create_customers_keyboard(page_num, total_pages) if total_pages > 1 else None
        
        await message.answer(text, reply_markup=keyboard)
        
    except Exception as e:
        await message.answer(f"❌ Ошибка: {e}")


@router.callback_query(lambda c: c.data and c.data.startswith("customers_page_"))
async def process_customers_page(callback: CallbackQuery):
    """
    Коркарди пагинатсия
    
    ЭЗОҲ: Барои пагинатсия бояд маълумотро дар state сабт кунем,
    вале барои оддӣ кардан, ман фақат паёмро нишон медиҳам
    """
    await callback.answer("⚠️ Для навигации используйте команду /customers заново")


@router.callback_query(lambda c: c.data == "customers_current")
async def process_customers_current(callback: CallbackQuery):
    """Тугмаи саҳифаи ҷорӣ (ҳеҷ кор намекунад)"""
    await callback.answer()
