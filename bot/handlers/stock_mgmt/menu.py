"""
Модуль для главного меню склада и просмотра категорий
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import get_goods_list, get_auto_item_by_id, get_keys_by_item
from bot.utils.debug_logger import log_info, log_error

router = Router()


@router.message(F.text == "📦 Склад")
@router.message(F.command("stock"))
async def show_stock(message: Message, session: AsyncSession):
    """Показ главного меню склада с категориями"""
    user_id = message.from_user.id
    log_info(f"Пользователь {user_id} открыл склад")
    
    try:
        items = await get_goods_list(session)
        
        if not items:
            text = (
                "<b>📦 Склад (Авто-выдача)</b>\n\n"
                "📭 <i>Склад пуст</i>\n\n"
                "Создайте категорию товаров для автоматической выдачи."
            )
            kb = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="➕ Создать категорию", callback_data="new_cat")]
            ])
        else:
            # Подсчет статистики
            total_keys = 0
            used_keys = 0
            for item in items:
                keys = await get_keys_by_item(session, item.id)
                total_keys += len(keys)
                used_keys += len([k for k in keys if k.is_used])
            
            text = (
                "<b>📦 Склад (Авто-выдача)</b>\n\n"
                f"📊 <b>Статистика:</b>\n"
                f"📂 Категорий: <b>{len(items)}</b>\n"
                f"📦 Всего товаров: <b>{total_keys}</b>\n"
                f"✅ Использовано: <b>{used_keys}</b>\n"
                f"🆕 Доступно: <b>{total_keys - used_keys}</b>\n\n"
                f"<b>Категории:</b>"
            )
            
            kb = InlineKeyboardMarkup(inline_keyboard=[])
            for item in items:
                # Подсчет товаров в категории
                keys = await get_keys_by_item(session, item.id)
                available = len([k for k in keys if not k.is_used])
                total = len(keys)
                
                kb.inline_keyboard.append([
                    InlineKeyboardButton(
                        text=f"📂 {item.name} ({available}/{total})",
                        callback_data=f"stock_item_{item.id}"
                    )
                ])
            
            kb.inline_keyboard.append([InlineKeyboardButton(text="➕ Создать категорию", callback_data="new_cat")])
        
        await message.answer(text, reply_markup=kb, parse_mode="HTML")
        
    except Exception as e:
        log_error(f"Ошибка при показе склада: {e}")
        await message.answer(f"❌ Ошибка: {e}")


@router.callback_query(F.data.startswith("stock_item_"))
async def show_item_details(callback: CallbackQuery, session: AsyncSession):
    """Показ деталей категории с товарами"""
    item_id = int(callback.data.split("_")[2])
    
    try:
        item = await get_auto_item_by_id(session, item_id)
        if not item:
            await callback.answer("❌ Категория не найдена", show_alert=True)
            return
        
        # Получаем все ключи категории
        keys = await get_keys_by_item(session, item_id)
        available_keys = [k for k in keys if not k.is_used]
        used_keys = [k for k in keys if k.is_used]
        
        text = (
            f"<b>📂 {item.name}</b>\n\n"
            f"🔑 <b>Триггер:</b> <code>{item.trigger_word}</code>\n"
            f"📊 <b>Статистика:</b>\n"
            f"🆕 Доступно: <b>{len(available_keys)}</b>\n"
            f"✅ Использовано: <b>{len(used_keys)}</b>\n"
            f"📦 Всего: <b>{len(keys)}</b>\n\n"
            f"<b>Действия:</b>"
        )
        
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="➕ Добавить товар", callback_data=f"add_k_{item_id}")],
            [InlineKeyboardButton(text="📋 Просмотр товаров", callback_data=f"view_keys_{item_id}")],
            [
                InlineKeyboardButton(text="🗑 Удалить категорию", callback_data=f"del_cat_{item_id}"),
                InlineKeyboardButton(text="🔙 Назад", callback_data="stock_back")
            ]
        ])
        
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        await callback.answer()
        
    except Exception as e:
        log_error(f"Ошибка при показе категории: {e}")
        await callback.answer("❌ Ошибка", show_alert=True)


@router.callback_query(F.data == "stock_back")
async def back_to_stock_menu(callback: CallbackQuery, session: AsyncSession):
    """Возврат к главному меню склада"""
    # Используем функцию show_stock из этого же модуля
    await show_stock(callback.message, session)
    await callback.answer()

