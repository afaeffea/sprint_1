from aiogram.types import Message
from app.database import create_pool

async def get_user_role(user_id):
    pool = await create_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow("SELECT role FROM users WHERE telegram_id=$1", user_id)
        return user["role"] if user else None

async def role_required(message: Message, allowed_roles):
    role = await get_user_role(message.from_user.id)
    if role not in allowed_roles:
        await message.answer("Нет доступа.")
        return False
    return True
