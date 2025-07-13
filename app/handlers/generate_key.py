import secrets
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from app.database import create_pool
from app.handlers.authorization import role_hierarchy
router = Router()

@router.message(F.text.startswith("🔑 Сгенерировать ключ"))
async def show_roles_menu(message: Message):
    pool = await create_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow("SELECT * FROM users WHERE telegram_id=$1", message.from_user.id)
        if not user:
            await message.answer("Вы не зарегистрированы.")
            return
        allowed_roles = role_hierarchy.get(user["role"], [])
        if not allowed_roles:
            await message.answer("У вас нет прав для генерации ключей.")
            return
        keyboard = InlineKeyboardMarkup(
            inline_keyboard=[
                [InlineKeyboardButton(text=role.capitalize(), callback_data=f"genkey:{role}")]
                for role in allowed_roles
            ]
        )
        await message.answer("Выберите роль для генерации ключа:", reply_markup=keyboard)

@router.callback_query(F.data.startswith("genkey:"))
async def generate_key_callback(callback: CallbackQuery):
    role = callback.data.split(":", 1)[1]
    pool = await create_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow("SELECT * FROM users WHERE telegram_id=$1", callback.from_user.id)
        if not user:
            await callback.answer("Вы не зарегистрированы.", show_alert=True)
            return
        allowed = role_hierarchy.get(user["role"], [])
        if role not in allowed:
            await callback.answer(f"🚫 Вы не можете создать приглашение для роли '{role}'.", show_alert=True)
            return
        code = secrets.token_hex(4)
        await conn.execute(
            """
            INSERT INTO invite_codes(code, role, created_by)
            VALUES ($1, $2, $3)
            """, code, role, user["id"]
        )
        await callback.message.answer(f"🔑 Пригласительный код для роли '{role}': `{code}`", parse_mode="Markdown")
        await callback.answer("Код сгенерирован!", show_alert=False)
