from database import create_tables, engine

try:
    # Проверяем подключение
    with engine.connect() as connection:
        print("✅ Подключение к базе данных vkindb успешно!")

    # Создаем таблицы
    create_tables()

except Exception as e:
    print(f"❌ Ошибка подключения к базе данных: {e}")
    print("\nВозможные причины:")
    print("1. Неверный пароль в файле .env")
    print("2. База данных vkindb не создана")
    print("3. PostgreSQL не запущен")