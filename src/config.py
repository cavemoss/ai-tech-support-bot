import json
import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
REPOS_DIR = os.getenv("REPOS_DIR", "/app/repos")
SSH_KEY_PATH = os.getenv("GIT_SSH_KEY_PATH", "/root/.ssh/id_rsa")
PRODUCTS_CONFIG = os.getenv("PRODUCTS_CONFIG", "products.json")


def _load_products() -> list[dict]:
    config_path = Path(PRODUCTS_CONFIG)
    if not config_path.exists():
        return []

    with config_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    return data.get("products", [])


PRODUCTS = _load_products()
