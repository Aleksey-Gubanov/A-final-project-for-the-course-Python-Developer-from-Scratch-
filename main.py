"""
Точка входа для запуска бота Digital_flirt
"""

from config import check_config
from database import create_tables
from bot import Bot


def main():
    """Главная функция запуска бота"""
    print("="*60)
    print("🎭 Digital_flirt — бот для знакомств ВКонтакте")
    print("="*60)

    # Проверяем конфигурацию
    print("\n🔍 Проверка конфигурации...")
    if not check_config():
        print("\n❌ Ошибки в конфигурации! Проверь файл .env")
        return

    # Создаем таблицы в БД
    print("\n🗄️ Проверка базы данных...")
    try:
        create_tables()
    except Exception as e:
        print(f"\n❌ Ошибка создания таблиц: {e}")
        return

    # Запускаем бота
    print("\n🚀 Запуск бота...")
    try:
        bot = Bot()
        bot.run()
    except Exception as e:
        print(f"\n❌ Ошибка запуска бота: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()