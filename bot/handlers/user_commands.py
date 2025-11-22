from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import CommandStart, Command

# Импорт кардани клавиатурае ки сохтем
from bot.keyboards.main_kbs import get_main_menu

router = Router()

@router.message(CommandStart())
async def cmd_start(message: Message):
    await message.answer(
        "Салом! Хуш омадед ба панели идоракунӣ.",
        reply_markup=get_main_menu()
    )

@router.message(Command("help"))
async def cmd_help(message: Message):
    text = (
        "🆘 <b>Помощь (Help):</b>\n\n"
        "/start - Оғоз\n"
        "/sub - Подписка\n"
        "/sub_review - Подписка за отзыв\n"
        "/scan - Диагностика\n"
        "/free - Бесплатная подписка\n"
        "/send_meme - Предложить мем\n"
        "/faq - Савол ва ҷавоб\n"
        "/anon_send - Отправь сообщение продавцу\n"
        "/policy - Политика"
    )
    await message.answer(text, parse_mode="HTML")

# Дигар командаҳоро ҳамчун заглушка (placeholder) мемонем ҳозир:
@router.message(Command("sub"))
async def cmd_sub(message: Message):
    await message.answer("Ин бахши Подписка аст.")

@router.message(Command("faq"))
async def cmd_faq(message: Message):
    await message.answer("Ин бахши FAQ аст.")