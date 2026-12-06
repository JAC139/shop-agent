"""配置：密钥和地址都从环境变量读取，代码里不写明文。"""
import os
from pathlib import Path

from openai import OpenAI

BASE_DIR = Path(__file__).parent
CHAT_MODEL = os.getenv("CHAT_MODEL", "qwen-plus")
EMBED_MODEL = os.getenv("EMBED_MODEL", "text-embedding-v4")


def get_client() -> OpenAI:
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        raise SystemExit("没有读到环境变量 DASHSCOPE_API_KEY，设置后请重启 PyCharm")
    base_url = os.getenv("DASHSCOPE_BASE_URL",
                         "https://dashscope.aliyuncs.com/compatible-mode/v1")
    return OpenAI(api_key=api_key, base_url=base_url)
