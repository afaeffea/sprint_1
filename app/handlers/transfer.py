from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from app.database import create_pool
from app.utils.roles import role_required

router = Router()

# 📝 Главное меню запросов
@router.message(F.text == "📝 Запрос на перемещение")
async def tool_requests_menu(message: Message):
    kb = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="➕ Добавить запрос")],
        [KeyboardButton(text="🔍 Просмотреть запросы")],
        [KeyboardButton(text="⬅️ Назад")]
    ], resize_keyboard=True)
    await message.answer("📝 Что вы хотите сделать с перемещениями?", reply_markup=kb)

# ➕ Добавление запроса
@router.message(F.text == "➕ Добавить запрос")
async def add_tool_requests_prompt(message: Message):
    await message.answer(
        "Введите данные для перемещения  в формате:\n"
        "ID инструмента, Откуда, Куда\n"
        "Пример: 5, Склад, Объект А"
    )

# 📥 Обработка добавления перемещения
@router.message(F.text.regexp(r"^\d+,[^,]+,[^,]+$"))
async def add_tool_requests(message: Message):
    try:
        tool_id_str, from_loc, to_loc = [s.strip() for s in message.text.split(",")]
        tool_id = int(tool_id_str)
    except Exception:
        await message.answer("⚠️ Неверный формат. Используйте: ID, Откуда, Куда")
        return

    pool = await create_pool()
    async with pool.acquire() as conn:
        tool = await conn.fetchrow("SELECT name FROM tools WHERE id = $1", tool_id)
        if not tool:
            await message.answer("⚠️ с таким ID не найден.")
            return

        await conn.execute(
            """
            INSERT INTO tool_requests (tool_id, from_location, to_location)
            VALUES ($1, $2, $3)
            """,
            tool_id, from_loc, to_loc
        )

        await message.answer(
            f"📤 Запрос на перемещение инструмента «{tool['name']}» создан:\n"
            f"🔁 {from_loc} → {to_loc}\n"
            f"Статус: ожидает"
        )

# 🔍 Просмотр всех запросов
@router.message(F.text == "🔍 Просмотреть запросы")
async def list_tool_requests(message: Message):
    pool = await create_pool()
    async with pool.acquire() as conn:
        rows = await conn.fetch("""
            SELECT t.id, tools.name, t.from_location, t.to_location, t.status
            FROM tool_requests t
            JOIN tools ON t.tool_id = tools.id
            ORDER BY t.id
        """)

        if not rows:
            await message.answer("📭 Нет активных запросов на перемещение.")
            return

        text = "📋 Список запросов на перемещение:\n\n"
        for row in rows:
            text += (
                f"🆔 ID запроса: {row['id']}\n"
                f"🔧 Инструмент: {row['name']}\n"
                f"📍 Откуда: {row['from_location']}\n"
                f"📦 Куда: {row['to_location']}\n"
                f"📌 Статус: {row['status']}\n\n"
            )
        await message.answer(text)

# ⬅️ Назад
@router.message(F.text == "⬅️ Назад")
async def back_to_main(message: Message):
    pool = await create_pool()
    async with pool.acquire() as conn:
        user = await conn.fetchrow("SELECT * FROM users WHERE telegram_id=$1", message.from_user.id)
        role = user["role"] if user else None
    kb_buttons = [
        [KeyboardButton(text="📦 Информация об инструменте")],
        [KeyboardButton(text="📝 Запрос на перемещение")],
        [KeyboardButton(text="📷 Отправить QR-код")],
        [KeyboardButton(text="🗂️ Экспорт XML")],
        [KeyboardButton(text="🔐 Сгенерировать ключ")]
    ]
    if role == "admin":
        kb_buttons.append([KeyboardButton(text="📢 Уведомить всех")])
    kb = ReplyKeyboardMarkup(keyboard=kb_buttons, resize_keyboard=True)
    await message.answer("🔙 Главное меню:", reply_markup=kb)
