import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    BOT_TOKEN = os.getenv("BOT_TOKEN","7709848755:AAFtNyNwLrElOXvjsckIXj_USr9RDrMHVLo")
    DB_HOST = os.getenv("DB_HOST","localhost")
    DB_PORT = os.getenv("DB_PORT","5432")
    DB_USER = os.getenv("DB_USER","postgres")
    DB_PASS = os.getenv("DB_PASS","123")
    DB_NAME = os.getenv("DB_NAME","octo")
