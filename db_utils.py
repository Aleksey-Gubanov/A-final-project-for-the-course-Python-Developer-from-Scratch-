"""
Утилиты для работы с базой данных.
Содержит декоратор для автоматического управления транзакциями.
"""
from functools import wraps
from database import Session


def db_session(func):
    """
    Декоратор для автоматического управления сессией БД.
    Автоматически делает commit при успехе и rollback при ошибке.
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        # Создаем новую сессию для каждого вызова функции
        session = Session()
        try:
            # Передаем сессию первым аргументом в функцию
            result = func(session, *args, **kwargs)
            session.commit()  # Сохраняем изменения, если всё прошло успешно
            return result
        except Exception as e:
            session.rollback()  # Отменяем изменения при критической ошибке
            print(f"❌ Ошибка БД в функции {func.__name__}: {e}")
            return None
        finally:
            session.close()  # Всегда закрываем сессию, чтобы не было утечек памяти
    return wrapper