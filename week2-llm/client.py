import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

# 获取当前 client.py 所在目录
BASE_DIR = Path(__file__).resolve().parent

# 加载 second_project/.env
load_dotenv(BASE_DIR / ".env")

client = OpenAI(
    api_key=os.getenv("DEEPSEEK_API_KEY"),
    base_url="https://api.deepseek.com"
)

MODEL = "deepseek-flash"