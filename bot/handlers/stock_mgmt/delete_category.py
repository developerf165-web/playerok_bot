"""
Модуль для удаления категорий товаров
"""
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import get_auto_item_by_id, get_keys_by_item, delete_auto_item
from bot.utils.debug_logger import log_error

router = Router()


@router.callback_query(F.data.startswith("del_cat_"))
async def confirm_delete_category(callback: CallbackQuery, session: AsyncSession):
    """Подтверждение удаления категории"""
    item_id = int(callback.data.split("_")[2])
    item = await get_auto_item_by_id(session, item_id)
    
    if not item:
        await callback.answer("❌ Категория не найдена", show_alert=True)
        return
    
    keys = await get_keys_by_item(session, item_id)
    available = len([k for k in keys if not k.is_used])
    
    text = (
        f"⚠️ <b>Удаление категории: {item.name}</b>\n\n"
        f"📦 Товаров в категории: <b>{len(keys)}</b>\n"
        f"🆕 Доступно: <b>{available}</b>\n\n"
        f"<b>ВНИМАНИЕ!</b> Все товары будут удалены безвозвратно!\n\n"
        f"Вы уверены?"
    )
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"confirm_del_cat_{item_id}"),
            InlineKeyboardButton(text="❌ Отмена", callback_data=f"stock_item_{item_id}")
        ]
    ])
    
    await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
    await callback.answer()


@router.callback_query(F.data.startswith("confirm_del_cat_"))
async def delete_category(callback: CallbackQuery, session: AsyncSession):
    """Окончательное удаление категории со всеми товарами"""
    item_id = int(callback.data.split("_")[3])
    
    try:
        item = await get_auto_item_by_id(session, item_id)
        if not item:
            await callback.answer("❌ Категория не найдена", show_alert=True)
            return
        
        # Получаем статистику перед удалением
        keys = await get_keys_by_item(session, item_id)
        keys_count = len(keys)
        
        # Удаляем категорию (функция delete_auto_item удалит и все ключи)
        await delete_auto_item(session, item_id)
        
        await callback.answer(
            f"✅ Категория '{item.name}' удалена\n"
            f"📦 Удалено товаров: {keys_count}",
            show_alert=True
        )
        
        # Возвращаемся к главному меню склада
        from bot.handlers.stock_mgmt.menu import show_stock
        await show_stock(callback.message, session)
        
    except Exception as e:
        log_error(f"Ошибка при удалении категории: {e}")
        await callback.answer(
            f"❌ Ошибка при удалении: {str(e)[:100]}",
            show_alert=True
        )

