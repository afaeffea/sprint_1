from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from app.database import create_pool

router = Router()

@router.message(F.text == "/start")
async def start(message: Message):
    pool = await create_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow("SELECT * FROM users WHERE telegram_id=$1", message.from_user.id)
        if not user:
            await message.answer("Вы не зарегистрированы.")
            return
        role = user['role']

    kb_buttons = [
        [KeyboardButton(text="📦 Информация об инструменте")],
        [KeyboardButton(text="📝 Запрос на перемещение")],
        [KeyboardButton(text="📷 Отправить QR-код")],
        [KeyboardButton(text="🗂️ Экспорт XML")],
        [KeyboardButton(text="🔑 Сгенерировать ключ")]
    ]
    if role == "admin":
        kb_buttons.append([KeyboardButton(text="📢 Уведомить всех")])
    kb = ReplyKeyboardMarkup(keyboard=kb_buttons, resize_keyboard=True)
    await message.answer(f"Привет, {user['full_name']}! Выберите действие:", reply_markup=kb)