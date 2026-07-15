"""
Модуль для работы с базой данных Digital_flirt
Содержит функции CRUD для управления данными
"""

from sqlalchemy.orm import sessionmaker
from database import engine, User, Candidate, Favorite, Blacklist
from datetime import datetime


# Создаем сессию для работы с БД
# ВАЖНО: expire_on_commit=False позволяет использовать объекты после закрытия сессии
Session = sessionmaker(bind=engine, expire_on_commit=False)

def get_or_create_user(vk_id, first_name, last_name, city=None, age=None, gender=None):
    """
    Получение пользователя из БД или создание нового

    Args:
        vk_id (int): ID пользователя ВКонтакте
        first_name (str): Имя
        last_name (str): Фамилия
        city (str): Город
        age (int): Возраст
        gender (int): Пол

    Returns:
        User: Объект пользователя
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=vk_id).first()

        if not user:
            user = User(
                vk_id=vk_id,
                first_name=first_name,
                last_name=last_name,
                city=city,
                age=age,
                gender=gender,
                last_activity=datetime.utcnow()
            )
            session.add(user)
            session.commit()
            print(f"✅ Создан новый пользователь: {first_name} {last_name} (ID: {vk_id})")
        else:
            user.last_activity = datetime.utcnow()
            session.commit()

        return user

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка работы с пользователем: {e}")
        return None
    finally:
        session.close()


def get_or_create_candidate(vk_id, first_name, last_name, city=None, age=None,
                            gender=None, profile_link=None, top_photos=None):
    """
    Получение кандидата из БД или создание нового

    Args:
        vk_id (int): ID кандидата ВКонтакте
        first_name (str): Имя
        last_name (str): Фамилия
        city (str): Город
        age (int): Возраст
        gender (int): Пол
        profile_link (str): Ссылка на профиль
        top_photos (list): Список топ-3 фотографий

    Returns:
        Candidate: Объект кандидата
    """
    session = Session()
    try:
        candidate = session.query(Candidate).filter_by(vk_id=vk_id).first()

        if not candidate:
            candidate = Candidate(
                vk_id=vk_id,
                first_name=first_name,
                last_name=last_name,
                city=city,
                age=age,
                gender=gender,
                profile_link=profile_link,
                top_photos=top_photos
            )
            session.add(candidate)
            session.commit()
            print(f"✅ Создан новый кандидат: {first_name} {last_name} (ID: {vk_id})")

        return candidate

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка работы с кандидатом: {e}")
        return None
    finally:
        session.close()


def add_to_favorites(user_vk_id, candidate_vk_id):
    """
    Добавление кандидата в избранное

    Args:
        user_vk_id (int): ID пользователя
        candidate_vk_id (int): ID кандидата

    Returns:
        bool: True если успешно, False если уже в избранном
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()
        candidate = session.query(Candidate).filter_by(vk_id=candidate_vk_id).first()

        if not user or not candidate:
            print(f"❌ Пользователь или кандидат не найдены")
            return False

        # Проверяем, нет ли уже в избранном
        existing = session.query(Favorite).filter_by(
            user_id=user.id,
            candidate_id=candidate.id
        ).first()

        if existing:
            print(f"⚠️ Кандидат уже в избранном")
            return False

        # Добавляем в избранное
        favorite = Favorite(
            user_id=user.id,
            candidate_id=candidate.id
        )
        session.add(favorite)
        session.commit()
        print(f"✅ Кандидат добавлен в избранное")
        return True

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка добавления в избранное: {e}")
        return False
    finally:
        session.close()


def add_to_blacklist(user_vk_id, candidate_vk_id):
    """
    Добавление кандидата в черный список

    Args:
        user_vk_id (int): ID пользователя
        candidate_vk_id (int): ID кандидата

    Returns:
        bool: True если успешно, False если уже в черном списке
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()
        candidate = session.query(Candidate).filter_by(vk_id=candidate_vk_id).first()

        if not user or not candidate:
            print(f"❌ Пользователь или кандидат не найдены")
            return False

        # Проверяем, нет ли уже в черном списке
        existing = session.query(Blacklist).filter_by(
            user_id=user.id,
            candidate_id=candidate.id
        ).first()

        if existing:
            print(f"⚠️ Кандидат уже в черном списке")
            return False

        # Добавляем в черный список
        blacklist_item = Blacklist(
            user_id=user.id,
            candidate_id=candidate.id
        )
        session.add(blacklist_item)
        session.commit()
        print(f"✅ Кандидат добавлен в черный список")
        return True

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка добавления в черный список: {e}")
        return False
    finally:
        session.close()


def get_user_favorites(user_vk_id):
    """
    Получение списка избранных кандидатов для пользователя

    Args:
        user_vk_id (int): ID пользователя

    Returns:
        list: Список объектов Candidate
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()

        if not user:
            return []

        favorites = session.query(Candidate).join(Favorite).filter(
            Favorite.user_id == user.id
        ).all()

        return favorites

    except Exception as e:
        print(f"❌ Ошибка получения избранного: {e}")
        return []
    finally:
        session.close()


def get_user_blacklist(user_vk_id):
    """
    Получение черного списка для пользователя

    Args:
        user_vk_id (int): ID пользователя

    Returns:
        list: Список ID кандидатов в черном списке
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()

        if not user:
            return []

        blacklist = session.query(Candidate).join(Blacklist).filter(
            Blacklist.user_id == user.id
        ).all()

        return [candidate.vk_id for candidate in blacklist]

    except Exception as e:
        print(f"❌ Ошибка получения черного списка: {e}")
        return []
    finally:
        session.close()


def is_in_blacklist(user_vk_id, candidate_vk_id):
    """
    Проверка, находится ли кандидат в черном списке пользователя

    Args:
        user_vk_id (int): ID пользователя
        candidate_vk_id (int): ID кандидата

    Returns:
        bool: True если в черном списке
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()
        candidate = session.query(Candidate).filter_by(vk_id=candidate_vk_id).first()

        if not user or not candidate:
            return False

        exists = session.query(Blacklist).filter_by(
            user_id=user.id,
            candidate_id=candidate.id
        ).first()

        return exists is not None

    except Exception as e:
        print(f"❌ Ошибка проверки черного списка: {e}")
        return False
    finally:
        session.close()

def remove_from_favorites(user_vk_id, candidate_vk_id):
    """
    Удаление кандидата из избранного

    Args:
        user_vk_id (int): ID пользователя
        candidate_vk_id (int): ID кандидата

    Returns:
        bool: True если успешно удален
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()
        candidate = session.query(Candidate).filter_by(vk_id=candidate_vk_id).first()

        if not user or not candidate:
            return False

        favorite = session.query(Favorite).filter_by(
            user_id=user.id,
            candidate_id=candidate.id
        ).first()

        if favorite:
            session.delete(favorite)
            session.commit()
            print(f"✅ Кандидат {candidate_vk_id} удален из избранного")
            return True

        return False

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка удаления из избранного: {e}")
        return False
    finally:
        session.close()


def remove_from_blacklist(user_vk_id, candidate_vk_id):
    """
    Удаление кандидата из черного списка

    Args:
        user_vk_id (int): ID пользователя
        candidate_vk_id (int): ID кандидата

    Returns:
        bool: True если успешно удален
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()
        candidate = session.query(Candidate).filter_by(vk_id=candidate_vk_id).first()

        if not user or not candidate:
            return False

        blacklist_item = session.query(Blacklist).filter_by(
            user_id=user.id,
            candidate_id=candidate.id
        ).first()

        if blacklist_item:
            session.delete(blacklist_item)
            session.commit()
            print(f"✅ Кандидат {candidate_vk_id} удален из черного списка")
            return True

        return False

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка удаления из черного списка: {e}")
        return False
    finally:
        session.close()


def clear_favorites(user_vk_id):
    """
    Полная очистка избранного пользователя

    Args:
        user_vk_id (int): ID пользователя

    Returns:
        int: Количество удаленных записей
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()

        if not user:
            return 0

        deleted_count = session.query(Favorite).filter_by(
            user_id=user.id
        ).delete()

        session.commit()
        print(f"✅ Избранное очищено. Удалено записей: {deleted_count}")
        return deleted_count

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка очистки избранного: {e}")
        return 0
    finally:
        session.close()


def clear_blacklist(user_vk_id):
    """
    Полная очистка черного списка пользователя

    Args:
        user_vk_id (int): ID пользователя

    Returns:
        int: Количество удаленных записей
    """
    session = Session()
    try:
        user = session.query(User).filter_by(vk_id=user_vk_id).first()

        if not user:
            return 0

        deleted_count = session.query(Blacklist).filter_by(
            user_id=user.id
        ).delete()

        session.commit()
        print(f"✅ Черный список очищен. Удалено записей: {deleted_count}")
        return deleted_count

    except Exception as e:
        session.rollback()
        print(f"❌ Ошибка очистки черного списка: {e}")
        return 0
    finally:
        session.close()