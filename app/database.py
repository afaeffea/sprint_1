import asyncpg
from app.config import Config

async def create_pool():
    return await asyncpg.create_pool(
        user=Config.DB_USER,
        password=Config.DB_PASS,
        database=Config.DB_NAME,
        host=Config.DB_HOST,
        port=Config.DB_PORT
    )
