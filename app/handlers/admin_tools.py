from aiogram.types import Message
from app.database import create_pool
from aiogram import Router, F
router = Router()

# Хендлер для рассылки уведомления всем пользователям (только для админа)
@router.message(F.text == "📢 Уведомить всех")
async def notify_all(message: Message):
    pool = await create_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow("SELECT * FROM users WHERE telegram_id=$1", message.from_user.id)
        if not user or user["role"] != "admin":
            await message.answer("⛔ Только админ может отправлять массовые уведомления.")
            return
        await message.answer("Введите текст уведомления для всех пользователей:")
        global notify_waiting
        notify_waiting = notify_waiting if 'notify_waiting' in globals() else set()
        notify_waiting.add(message.from_user.id)

# Обработка следующего сообщения от админа как текст уведомления
@router.message()
async def process_notify_text(message: Message):
    global notify_waiting
    if 'notify_waiting' in globals() and message.from_user.id in notify_waiting:
        pool = await create_pool()
        async with pool.acquire() as conn:
            users = await conn.fetch("SELECT telegram_id FROM users")
            for u in users:
                try:
                    if u["telegram_id"] != message.from_user.id:
                        await message.bot.send_message(u["telegram_id"], f"📢 Админ: {message.text}")
                except Exception:
                    pass
        await message.answer("✅ Уведомление отправлено всем пользователям.")
        notify_waiting.remove(message.from_user.id)
        return
