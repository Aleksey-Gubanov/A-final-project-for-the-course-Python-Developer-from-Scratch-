"""
Конфигурация проекта Digital_flirt
Загрузка переменных окружения из файла .env
"""

import os
from dotenv import load_dotenv

# Загружаем переменные из .env
load_dotenv()

# Токены ВКонтакте
VK_USER_TOKEN = os.getenv("VK_USER_TOKEN")   # Для поиска кандидатов
VK_GROUP_TOKEN = os.getenv("VK_GROUP_TOKEN") # Для работы бота
VK_GROUP_ID = int(os.getenv("VK_GROUP_ID", "0"))  # ID группы

# Настройки базы данных
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "vkindb")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD")

# Проверка, что все токены загружены
def check_config():
    """Проверка наличия всех необходимых переменных окружения"""
    errors = []

    if not VK_USER_TOKEN:
        errors.append("❌ Не указан VK_USER_TOKEN в .env")
    if not VK_GROUP_TOKEN:
        errors.append("❌ Не указан VK_GROUP_TOKEN в .env")
    if not VK_GROUP_ID:
        errors.append("❌ Не указан VK_GROUP_ID в .env")
    if not DB_PASSWORD:
        errors.append("❌ Не указан DB_PASSWORD в .env")

    if errors:
        for error in errors:
            print(error)
        return False

    print("✅ Все настройки загружены корректно")
    print(f"   - ID группы: {VK_GROUP_ID}")
    print(f"   - База данных: {DB_NAME}@{DB_HOST}:{DB_PORT}")
    return True


if __name__ == "__main__":
    check_config()