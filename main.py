import asyncio
from app.bot import bot, dp
from app.handlers import authorization, generate_key, xml_export, qr_code, start, tools, transfer, admin_tools

async def main():
    dp.include_routers(generate_key.router, authorization.router)
    dp.include_router(start.router)
    dp.include_router(tools.router)
    dp.include_router(transfer.router)
    dp.include_router(qr_code.router)
    dp.include_router(xml_export.router)
    dp.include_router(admin_tools.router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
