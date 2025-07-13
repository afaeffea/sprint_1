from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from app.database import create_pool
import logging

router = Router()
logger = logging.getLogger(__name__)

@router.message(F.text == "📦 Информация об инструменте")
async def show_tool_menu(message: Message):
    kb = ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🔍 Все инструменты")],
        [KeyboardButton(text="➕ Добавить инструмент")],
        [KeyboardButton(text="✏️ Редактировать инструмент")],
        [KeyboardButton(text="🗑️ Удалить инструмент")],
        [KeyboardButton(text="⬅️ Назад")]
    ], resize_keyboard=True)
    await message.answer("📦 Выберите действие с инструментом:", reply_markup=kb)


# 🔍 Просмотр всех инструментов
@router.message(F.text == "🔍 Все инструменты")
async def list_all_tools(message: Message):
    pool = await create_pool()
    async with pool.acquire() as conn:
        try:
            rows = await conn.fetch("SELECT * FROM tools ORDER BY id")

            if not rows:
                await message.answer("🔍 Нет инструментов в базе данных.")
                return

            text = "📋 Список инструментов:\n\n"
            for row in rows:
                text += (
                    f"🆔 ID: {row['id']}\n"
                    f"🔧 Название: {row['name']}\n"
                    f"📎 QR: {row['qr_code']}\n"
                    f"📍 Локация: {row['location']}\n"
                    f"📌 Статус: {row['status']}\n"
                    f"🔢 Количество: {row['quantity']}\n\n"
                )
            await message.answer(text)
        except Exception as e:
            logger.error(f"Ошибка при получении инструментов: {e}")
            await message.answer("⚠️ Ошибка при получении списка инструментов")
            
# ✏️ Запрос на редактирование
@router.message(F.text == "✏️ Редактировать инструмент")
async def edit_tool_prompt(message: Message):
    await message.answer(
        "✏️ Введите данные для редактирования в формате:\n"
        "Текущий ID, новое название, новый QR, новая локация, новый статус, новое количество\n"
        "Пример: 3, Дрель, QR789, Склад, в ремонте, 5"
    )

# 🛠️ Обработка редактирования
@router.message(F.text.regexp(r"^\s*\d+\s*,\s*[^,]+\s*,\s*[^,]+\s*,\s*[^,]+\s*,\s*[^,]+\s*,\s*\d+\s*$"))
async def edit_tool(message: Message):
    try:
        parts = [s.strip() for s in message.text.split(",")]
        if len(parts) != 6:
            raise ValueError("Неверное количество параметров")
        
        tool_id = int(parts[0])
        new_name = parts[1]
        new_qr = parts[2]
        new_location = parts[3]
        new_status = parts[4]
        new_quantity = int(parts[5])
    except Exception as e:
        logger.error(f"Ошибка формата редактирования: {e}")
        await message.answer("⚠️ Неверный формат. Используйте: ID, название, QR, локация, статус, количество")
        return

    pool = await create_pool()
    async with pool.acquire() as conn:
        try:
            # Проверка уникальности QR
            existing = await conn.fetchrow(
                "SELECT id FROM tools WHERE qr_code = $1 AND id != $2", 
                new_qr, tool_id
            )
            if existing:
                await message.answer("⚠️ Инструмент с таким QR-кодом уже существует.")
                return

            result = await conn.execute(
                "UPDATE tools SET name=$1, qr_code=$2, location=$3, status=$4, quantity=$5 WHERE id=$6",
                new_name, new_qr, new_location, new_status, new_quantity, tool_id
            )

            if "UPDATE 1" in result:
                await message.answer(f"✅ Инструмент успешно обновлён.\nНовое количество: {new_quantity}")
            else:
                await message.answer("⚠️ Инструмент с таким ID не найден.")
        except Exception as e:
            logger.error(f"Ошибка при обновлении инструмента: {e}")
            await message.answer("⚠️ Ошибка при обновлении инструмента")

# ➕ Запрос на добавление инструмента
@router.message(F.text == "➕ Добавить инструмент")
async def add_tool_prompt(message: Message):
    await message.answer(
        "Введите данные об инструменте в формате:\n"
        "Название, QR-код, Локация, Статус , Количество\n"
        "Пример: Перфоратор, QR123, Стройка А, в ремонте, 5\n"
    )
    
# ➕ Добавление инструмента в базу данных
@router.message(F.text.regexp(r"^[^,]+,[^,]+,[^,]+,[^,]+(,\s*\d+)?$"))
async def add_tool(message: Message):
    try:
        parts = [s.strip() for s in message.text.split(",")]
        
        # Обработка разных форматов
        if len(parts) == 4:
            name, qr_code, location, status = parts
            quantity = 1
        elif len(parts) == 5:
            name, qr_code, location, status, quantity_str = parts
            quantity = int(quantity_str) if quantity_str.strip().isdigit() else 1
        else:
            raise ValueError("Неверное количество параметров")
    except Exception as e:
        logger.error(f"Ошибка формата добавления: {e}")
        await message.answer("⚠️ Неверный формат. Используйте: Название, QR-код, Локация, Статус, Количество")
        return

    pool = await create_pool()
    async with pool.acquire() as conn:
        try:
            # Проверка уникальности QR
            existing = await conn.fetchrow("SELECT id FROM tools WHERE qr_code = $1", qr_code)
            if existing:
                await message.answer("⚠️ Инструмент с таким QR-кодом уже существует.")
                return

            # Добавление в БД
            await conn.execute(
                "INSERT INTO tools (name, qr_code, location, status, quantity) VALUES ($1, $2, $3, $4, $5)",
                name, qr_code, location, status, quantity
            )

            await message.answer(
                f"✅ Инструмент «{name}» добавлен.\n"
                f"📎 QR: {qr_code}\n"
                f"📍 Локация: {location}\n"
                f"📌 Статус: {status}\n"
                f"🔢 Количество: {quantity}"
            )
        except Exception as e:
            logger.error(f"Ошибка при добавлении инструмента: {e}")
            await message.answer("⚠️ Ошибка при добавлении инструмента. Проверьте данные.")

# 🗑️ Запрос на удаление инструмента
@router.message(F.text == "🗑️ Удалить инструмент")
async def delete_tool_prompt(message: Message):
    await message.answer(
        "🗑️ Введите ID инструмента для удаления:\n"
        "Чтобы отменить операцию, введите любой текст кроме ID"
    )

# 🗑️ Обработка удаления инструмента по ID
@router.message(F.text.regexp(r"^\d+$"))
async def delete_tool(message: Message):
    try:
        tool_id = int(message.text.strip())
    except ValueError:
        await message.answer("⚠️ ID должен быть числом.")
        return

    pool = await create_pool()
    async with pool.acquire() as conn:
        try:
            # Проверяем существование инструмента
            tool = await conn.fetchrow("SELECT * FROM tools WHERE id = $1", tool_id)
            if not tool:
                await message.answer("⚠️ Инструмент с таким ID не найден.")
                return

            # Удаляем инструмент
            result = await conn.execute("DELETE FROM tools WHERE id = $1", tool_id)
            
            if "DELETE 1" in result:
                await message.answer(f"✅ Инструмент с ID {tool_id} успешно удалён.")
            else:
                await message.answer("⚠️ Не удалось удалить инструмент.")
        except Exception as e:
            logger.error(f"Ошибка при удалении инструмента: {e}")
            await message.answer("⚠️ Ошибка при удалении инструмента.")
            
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
