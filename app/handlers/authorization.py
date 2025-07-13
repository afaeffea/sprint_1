from aiogram import Router
from aiogram.types import Message
from aiogram.filters import Command
from app.database import create_pool

router = Router()
role_hierarchy = {
    "admin": ["admin","worker"],
    "worker": ["worker"]
}
@router.message(Command("auth"))
async def auth_user(message: Message):
    args = message.text.strip().split()
    if len(args) != 2:
        await message.answer("Использование: /auth <код>")
        return

    code = args[1]
    pool = await create_pool()
    async with pool.acquire() as conn:
        invite = await conn.fetchrow("SELECT * FROM invite_codes WHERE code=$1", code)

        if not invite:
            await message.answer("❌ Неверный или просроченный код.")
            return

        user = await conn.fetchrow("SELECT * FROM users WHERE telegram_id=$1", message.from_user.id)
        if user:
            await message.answer("✅ Вы уже зарегистрированы.")
            return

        inviter = await conn.fetchrow("SELECT * FROM users WHERE id=$1", invite["created_by"])
        if not inviter:
            await message.answer("⚠️ Ошибка: приглашённый не найден.")
            return

        allowed_roles = role_hierarchy.get(inviter["role"], [])
        if invite["role"] not in allowed_roles:
            await message.answer(f"🚫 Роль {inviter['role']} не может пригласить роль {invite['role']}.")
            return

        await conn.execute("""
            INSERT INTO users (full_name, telegram_id, role, invited_by)
            VALUES ($1, $2, $3, $4)
        """, message.from_user.full_name, message.from_user.id, invite["role"], inviter["id"])

        await conn.execute("UPDATE invite_codes SET used_by=(SELECT id FROM users WHERE telegram_id=$1) WHERE code=$2",
                           message.from_user.id, code)

        await message.answer(f"✅ Регистрация завершена. Ваша роль: {invite['role'].capitalize()}")
