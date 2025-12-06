"""
Идоракунии Auto-Reply аз Telegram
Командаҳо барои фаъол/ғайрифаъол кардан ва танзими матни ҷавоб
"""
from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from sqlalchemy.ext.asyncio import AsyncSession
from bot.database.requests.accounts import get_accounts
from bot.locales.ru import (
    AUTO_REPLY_STATUS,
    AUTO_REPLY_ACCOUNT_STATUS,
    AUTO_REPLY_ENABLED,
    AUTO_REPLY_DISABLED,
    AUTO_REPLY_SET_WELCOME_PROMPT,
    AUTO_REPLY_WELCOME_SAVED,
    ERROR_NO_ACCOUNTS,
    ERROR_ACCOUNT_NOT_FOUND,
    ERROR_INVALID_USAGE,
    ERROR_NO_WELCOME_TEXT,
    ERROR_TEXT_TOO_LONG,
    STATUS_ENABLED,
    STATUS_DISABLED,
    STATUS_NOT_SET
)


router = Router()


class AutoReplyStates(StatesGroup):
    """Ҳолатҳо барои FSM"""
    waiting_for_welcome_text = State()


@router.message(Command("auto_reply"))
async def cmd_auto_reply(message: Message, session: AsyncSession):
    """
    Нишон додани статуси Auto-Reply
    
    Истифода: /auto_reply
    """
    user_id = message.from_user.id
    
    # Гирифтани аккаунтҳо
    accounts = await get_accounts(session, user_id=user_id)
    
    if not accounts:
        await message.answer(
            "❌ Шумо ҳеҷ аккаунт надоред.\n"
            "Аввал аккаунт илова кунед: /add_account"
        )
        return
    
    # Нишон додани статус
    text = "🤖 <b>Auto-Reply (Ҷавоби автоматӣ)</b>\n\n"
    
    for acc in accounts:
        status = "🟢 Фаъол" if acc.auto_reply_enabled else "🔴 Ғайрифаъол"
        
        if acc.welcome_text:
            welcome = acc.welcome_text[:30] + "..." if len(acc.welcome_text) > 30 else acc.welcome_text
        else:
            welcome = "❌ Танзим нашуда"
        
        text += f"👤 <b>{acc.name}</b>\n"
        text += f"   Статус: {status}\n"
        text += f"   Матн: <i>{welcome}</i>\n\n"
    
    text += "<b>Командаҳо:</b>\n"
    text += "• /auto_reply_on &lt;аккаунт&gt; - Фаъол кардан\n"
    text += "• /auto_reply_off &lt;аккаунт&gt; - Ғайрифаъол кардан\n"
    text += "• /set_welcome &lt;аккаунт&gt; - Танзими матни ҷавоб"
    
    await message.answer(text)


@router.message(Command("auto_reply_on"))
async def cmd_auto_reply_on(message: Message, session: AsyncSession):
    """
    Фаъол кардани Auto-Reply
    
    Истифода: /auto_reply_on <номи аккаунт>
    """
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer(
            "❌ Истифода нодуруст!\n\n"
            "Дуруст: /auto_reply_on &lt;номи аккаунт&gt;\n"
            "Мисол: /auto_reply_on davlat97"
        )
        return
    
    account_name = args[1].strip()
    user_id = message.from_user.id
    
    # Ёфтани аккаунт
    accounts = await get_accounts(session, user_id=user_id)
    account = next((a for a in accounts if a.name.lower() == account_name.lower()), None)
    
    if not account:
        await message.answer(
            f"❌ Аккаунт '<b>{account_name}</b>' ёфт нашуд\n\n"
            f"Аккаунтҳои шумо: {', '.join([a.name for a in accounts])}"
        )
        return
    
    # Санҷиш: Оё матни ҷавоб ҳаст?
    if not account.welcome_text:
        await message.answer(
            f"⚠️ Аввал матни ҷавобро танзим кунед!\n\n"
            f"Истифода: /set_welcome {account.name}"
        )
        return
    
    # Фаъол кардан
    from bot.database.requests.accounts import update_account_auto_reply
    await update_account_auto_reply(session, account.id, enabled=True)
    
    await message.answer(
        f"✅ Auto-Reply барои <b>{account.name}</b> фаъол шуд!\n\n"
        f"📝 Матни ҷавоб:\n<i>{account.welcome_text}</i>\n\n"
        f"Ҳар 60 сония чатҳо санҷида мешаванд."
    )


@router.message(Command("auto_reply_off"))
async def cmd_auto_reply_off(message: Message, session: AsyncSession):
    """
    Ғайрифаъол кардани Auto-Reply
    
    Истифода: /auto_reply_off <номи аккаунт>
    """
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer(
            "❌ Истифода нодуруст!\n\n"
            "Дуруст: /auto_reply_off &lt;номи аккаунт&gt;\n"
            "Мисол: /auto_reply_off davlat97"
        )
        return
    
    account_name = args[1].strip()
    user_id = message.from_user.id
    
    accounts = await get_accounts(session, user_id=user_id)
    account = next((a for a in accounts if a.name.lower() == account_name.lower()), None)
    
    if not account:
        await message.answer(
            f"❌ Аккаунт '<b>{account_name}</b>' ёфт нашуд\n\n"
            f"Аккаунтҳои шумо: {', '.join([a.name for a in accounts])}"
        )
        return
    
    from bot.database.requests.accounts import update_account_auto_reply
    await update_account_auto_reply(session, account.id, enabled=False)
    
    await message.answer(
        f"🔴 Auto-Reply барои <b>{account.name}</b> ғайрифаъол шуд"
    )


@router.message(Command("set_welcome"))
async def cmd_set_welcome(message: Message, state: FSMContext, session: AsyncSession):
    """
    Танзими матни ҷавоб
    
    Истифода: /set_welcome <номи аккаунт>
    """
    args = message.text.split(maxsplit=1)
    
    if len(args) < 2:
        await message.answer(
            "❌ Истифода нодуруст!\n\n"
            "Дуруст: /set_welcome &lt;номи аккаунт&gt;\n"
            "Мисол: /set_welcome davlat97"
        )
        return
    
    account_name = args[1].strip()
    user_id = message.from_user.id
    
    # Санҷиш: Оё аккаунт ҳаст?
    accounts = await get_accounts(session, user_id=user_id)
    account = next((a for a in accounts if a.name.lower() == account_name.lower()), None)
    
    if not account:
        await message.answer(
            f"❌ Аккаунт '<b>{account_name}</b>' ёфт нашуд\n\n"
            f"Аккаунтҳои шумо: {', '.join([a.name for a in accounts])}"
        )
        return
    
    await state.update_data(account_name=account.name, account_id=account.id)
    await state.set_state(AutoReplyStates.waiting_for_welcome_text)
    
    await message.answer(
        f"📝 Матни ҷавобро барои <b>{account.name}</b> фиристед:\n\n"
        f"<b>Мисол:</b>\n"
        f"<i>Салом! Ман ҳозир дастрас нестам, зуд ҷавоб медиҳам. Ташаккур!</i>\n\n"
        f"⚠️ Матн бояд кӯтоҳ ва мӯҳташам бошад."
    )


@router.message(AutoReplyStates.waiting_for_welcome_text)
async def process_welcome_text(message: Message, state: FSMContext, session: AsyncSession):
    """Коркарди матни ҷавоб"""
    data = await state.get_data()
    account_name = data.get("account_name")
    account_id = data.get("account_id")
    welcome_text = message.text.strip()
    
    # Санҷиш: Дарозии матн
    if len(welcome_text) > 500:
        await message.answer(
            "❌ Матн хеле дароз!\n"
            "Максимум 500 аломат.\n\n"
            "Лутфан матни кӯтоҳтар фиристед."
        )
        return
    
    # Сабт кардан
    from bot.database.requests.accounts import update_account_welcome_text
    await update_account_welcome_text(session, account_id, welcome_text)
    
    await message.answer(
        f"✅ Матни ҷавоб сабт шуд!\n\n"
        f"<b>Аккаунт:</b> {account_name}\n"
        f"<b>Матн:</b>\n<i>{welcome_text}</i>\n\n"
        f"Барои фаъол кардан:\n"
        f"/auto_reply_on {account_name}"
    )
    
    await state.clear()
