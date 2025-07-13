from aiogram import Router, F
from aiogram.types import Message
from app.database import create_pool
from app.utils.qr_reader import decode_qr_from_image
import tempfile
import os

router = Router()

@router.message(F.text == "📷 Отправить QR-код")
async def prompt_qr(message: Message):
    await message.answer("Пожалуйста, отправьте изображение с QR-кодом.")

@router.message(F.photo)
async def qr_from_photo(message: Message, bot):
    photo = message.photo[-1]

    file_info = await bot.get_file(photo.file_id)

    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as tmp:
        await bot.download_file(file_info.file_path, tmp.name)

    qr_data = decode_qr_from_image(tmp.name)

    os.unlink(tmp.name)

    if "Не удалось распознать" in qr_data:
        await message.answer("QR-код не распознан.")
        return

    pool = await create_pool()
    async with pool.acquire() as conn:
        tool = await conn.fetchrow("SELECT * FROM tools WHERE qr_code=$1", qr_data)
        if tool:
            await message.answer(f"🔍 Найден инструмент:\n🛠 {tool['name']}\n📍 {tool['location']}\n📌 {tool['status']}")
        else:
            await message.answer("Инструмент по QR не найден.")
