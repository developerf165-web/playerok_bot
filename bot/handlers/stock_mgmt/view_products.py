"""
Модуль для просмотра товаров в категории
"""
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from sqlalchemy.ext.asyncio import AsyncSession

from bot.database.requests import get_auto_item_by_id, get_keys_by_item
from bot.utils.debug_logger import log_error

router = Router()


@router.callback_query(F.data.startswith("view_keys_"))
async def view_keys_in_item(callback: CallbackQuery, session: AsyncSession):
    """Просмотр товаров в категории"""
    item_id = int(callback.data.split("_")[2])
    
    try:
        item = await get_auto_item_by_id(session, item_id)
        keys = await get_keys_by_item(session, item_id)
        
        if not keys:
            await callback.answer("Товаров нет в этой категории", show_alert=True)
            return
        
        # Показываем первые 10 товаров
        text = f"<b>📋 Товары: {item.name}</b>\n\n"
        
        for i, key in enumerate(keys[:10], 1):
            status = "✅" if key.is_used else "🆕"
            # Показываем только первые 30 символов для безопасности
            data_preview = key.data[:30] + "..." if len(key.data) > 30 else key.data
            text += f"{status} {i}. <code>{data_preview}</code>\n"
        
        if len(keys) > 10:
            text += f"\n<i>Показано 10 из {len(keys)} товаров</i>"
        
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 Назад к категории", callback_data=f"stock_item_{item_id}")]
        ])
        
        await callback.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
        await callback.answer()
        
    except Exception as e:
        log_error(f"Ошибка при просмотре товаров: {e}")
        await callback.answer("❌ Ошибка", show_alert=True)



