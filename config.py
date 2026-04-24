"""
config.py — Загрузка конфигурации из CSV файла
================================================
Токен бота и ID администраторов хранятся в config.csv
Никогда не добавляйте config.csv в git репозиторий!
"""

import csv
import os
import sys
import logging

log = logging.getLogger("config")

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "config.csv")

# Шаблон config.csv если файл не существует
CONFIG_TEMPLATE = """key,value
BOT_TOKEN,ВАШ_ТОКЕН_БОТА
ADMIN_IDS,123456789
"""

# ─────────────────────────────────────────────


def create_template():
    """Создаёт шаблон config.csv если не существует."""
    with open(CONFIG_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(CONFIG_TEMPLATE)
    print(f"""
╔══════════════════════════════════════════════════════╗
║          LolzLoader Support Bot — НАСТРОЙКА          ║
╠══════════════════════════════════════════════════════╣
║                                                      ║
║  Файл config.csv создан. Заполните его:              ║
║                                                      ║
║  1. BOT_TOKEN  — токен от @BotFather                 ║
║  2. ADMIN_IDS  — Telegram ID через запятую           ║
║                  (узнать ID: @userinfobot)            ║
║                                                      ║
║  Пример ADMIN_IDS: 123456789,987654321               ║
║                                                      ║
║  После заполнения запустите бота снова.              ║
╚══════════════════════════════════════════════════════╝
""")


def load_config() -> dict[str, str]:
    """Загружает конфиг из CSV. При отсутствии — создаёт шаблон."""
    if not os.path.exists(CONFIG_PATH):
        create_template()
        sys.exit(0)

    config = {}
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                key = row.get("key", "").strip()
                value = row.get("value", "").strip()
                if key:
                    config[key] = value
    except Exception as e:
        log.critical(f"Ошибка чтения config.csv: {e}")
        sys.exit(1)

    return config


def validate_config(config: dict[str, str]) -> tuple[str, list[int]]:
    """
    Валидирует и возвращает (BOT_TOKEN, ADMIN_IDS).
    Завершает программу при ошибках.
    """
    errors = []

    # BOT_TOKEN
    token = config.get("BOT_TOKEN", "").strip()
    if not token or token == "ВАШ_ТОКЕН_БОТА":
        errors.append("  ✗ BOT_TOKEN не заполнен")
    elif ":" not in token or len(token) < 30:
        errors.append("  ✗ BOT_TOKEN выглядит неверным (формат: 123456:ABC-DEF...)")

    # ADMIN_IDS
    admin_ids = []
    raw_ids = config.get("ADMIN_IDS", "").strip()
    if not raw_ids or raw_ids == "123456789":
        errors.append("  ✗ ADMIN_IDS не заполнен — укажите ваш Telegram ID")
    else:
        for part in raw_ids.replace(" ", "").split(","):
            part = part.strip()
            if part.isdigit():
                admin_ids.append(int(part))
            else:
                errors.append(f"  ✗ ADMIN_IDS содержит невалидный ID: '{part}'")

    if errors:
        print("\n❌ Ошибки в config.csv:\n")
        for e in errors:
            print(e)
        print("\nОткройте config.csv и исправьте ошибки.\n")
        sys.exit(1)

    log.info(f"✅ Конфиг загружен. Админов: {len(admin_ids)}")
    return token, admin_ids


def get_config() -> tuple[str, list[int], str]:
    """Основная точка входа: загрузить и провалидировать конфиг."""
    raw = load_config()
    token, admin_ids = validate_config(raw)
    cryptobot_token = raw.get("CRYPTOBOT_TOKEN", "").strip()
    if not cryptobot_token or cryptobot_token == "ВАШ_ТОКЕН_CRYPTOBOT":
        log.warning("⚠️ CRYPTOBOT_TOKEN не настроен — оплата будет недоступна")
        cryptobot_token = ""
    return token, admin_ids, cryptobot_token


# ─────────────────────────────────────────────
#  .gitignore — защита токена
# ─────────────────────────────────────────────

def ensure_gitignore():
    """Добавляет config.csv и support.db в .gitignore."""
    gitignore_path = os.path.join(os.path.dirname(__file__), ".gitignore")
    entries = ["config.csv", "support.db", "*.log", "__pycache__/", "*.pyc"]

    existing = set()
    if os.path.exists(gitignore_path):
        with open(gitignore_path, "r") as f:
            existing = set(line.strip() for line in f)

    to_add = [e for e in entries if e not in existing]
    if to_add:
        with open(gitignore_path, "a") as f:
            f.write("\n# LolzLoader Bot — auto-generated\n")
            for e in to_add:
                f.write(e + "\n")
        log.info(f".gitignore обновлён: добавлено {len(to_add)} записей")
