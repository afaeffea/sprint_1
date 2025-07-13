from aiogram import Router, F
from aiogram.types import Message, FSInputFile
from app.database import create_pool
from app.utils.xml_exchange import export_tools_to_xml
import os

router = Router()

@router.message(F.text.startswith("🗂️ Экспорт XML"))
async def export_xml(message: Message):
    parts = message.text.split(maxsplit=2)
    if len(parts) == 3:
        export_dir = parts[2]
    else:
        export_dir = "exports/xml"

    pool = await create_pool()
    async with pool.acquire() as conn:
        tools = await conn.fetch("SELECT * FROM tools")
    if not tools:
        await message.answer("Нет инструментов для экспорта.")
        return

    xml_bytes = export_tools_to_xml([dict(row) for row in tools])

    os.makedirs(export_dir, exist_ok=True)

    file_name = "tools_export.xml"
    file_path = os.path.join(export_dir, file_name)
    with open(file_path, "wb") as f:
        f.write(xml_bytes)

    await message.answer_document(FSInputFile(file_path),caption=f"📂 XML-файл экспортирован")
