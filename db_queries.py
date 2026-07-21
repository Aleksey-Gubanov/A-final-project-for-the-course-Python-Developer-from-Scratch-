"""
Модуль для работы с базой данных Digital_flirt
Содержит функции CRUD для управления данными
"""
import json
from datetime import datetime
from database import User, Favorite, Blacklist
from db_utils import db_session


@db_session
def get_or_create_user(session, vk_id, first_name, last_name, city=None, age=None, gender=None):
    """Получение пользователя из БД или создание нового (помечается как is_bot_user=True)"""
    user = session.query(User).filter_by(vk_id=vk_id).first()

    if not user:
        user = User(
            vk_id=vk_id,
            first_name=first_name,
            last_name=last_name,
            city=city,
            age=age,
            gender=gender,
            is_bot_user=True,
            last_activity=datetime.utcnow()
        )
        session.add(user)
        print(f"✅ Создан новый пользователь: {first_name} {last_name} (ID: {vk_id})")
    else:
        user.last_activity = datetime.utcnow()
        user.first_name = first_name
        user.last_name = last_name

    return user


@db_session
def get_or_create_candidate(session, vk_id, first_name, last_name, city=None, age=None,
                            gender=None, profile_link=None, top_photos=None):
    """Получение кандидата из БД или создание нового"""
    candidate = session.query(User).filter_by(vk_id=vk_id).first()

    # ВАЖНО: Преобразуем список словарей в JSON-строку для базы данных
    top_photos_json = json.dumps(top_photos) if top_photos else None

    if not candidate:
        candidate = User(
            vk_id=vk_id,
            first_name=first_name,
            last_name=last_name,
            city=city,
            age=age,
            gender=gender,
            profile_link=profile_link,
            top_photos=top_photos_json,  # <-- Сохраняем как строку JSON
            is_bot_user=False
        )
        session.add(candidate)
        print(f"✅ Создан новый кандидат: {first_name} {last_name} (ID: {vk_id})")
    else:
        # Обновляем данные, если они изменились
        if profile_link:
            candidate.profile_link = profile_link
        if top_photos:
            candidate.top_photos = json.dumps(top_photos)  # <-- Обновляем как строку JSON

    return candidate


@db_session
def add_to_favorites(session, user_vk_id, candidate_vk_id):
    """Добавление кандидата в избранное. Возвращает bool."""
    existing = session.query(Favorite).filter_by(
        user_vk_id=user_vk_id,
        candidate_vk_id=candidate_vk_id
    ).first()

    if existing:
        print(f"⚠️ Кандидат уже в избранном")
        return False

    favorite = Favorite(user_vk_id=user_vk_id, candidate_vk_id=candidate_vk_id)
    session.add(favorite)
    print(f"✅ Кандидат добавлен в избранное")
    return True


@db_session
def add_to_blacklist(session, user_vk_id, candidate_vk_id):
    """Добавление кандидата в черный список. Возвращает bool."""
    existing = session.query(Blacklist).filter_by(
        user_vk_id=user_vk_id,
        candidate_vk_id=candidate_vk_id
    ).first()

    if existing:
        print(f"⚠️ Кандидат уже в черном списке")
        return False

    blacklist_item = Blacklist(user_vk_id=user_vk_id, candidate_vk_id=candidate_vk_id)
    session.add(blacklist_item)
    print(f"✅ Кандидат добавлен в черный список")
    return True


@db_session
def get_user_favorites(session, user_vk_id):
    """Получение списка избранных кандидатов для пользователя."""
    favorites = session.query(User).join(
        Favorite,
        Favorite.candidate_vk_id == User.vk_id
    ).filter(
        Favorite.user_vk_id == user_vk_id
    ).all()

    return favorites if favorites else []


@db_session
def get_user_blacklist(session, user_vk_id):
    """Получение черного списка для пользователя (возвращает список vk_id)."""
    blacklist = session.query(User).join(
        Blacklist,
        Blacklist.candidate_vk_id == User.vk_id
    ).filter(
        Blacklist.user_vk_id == user_vk_id
    ).all()

    return [candidate.vk_id for candidate in blacklist] if blacklist else []


@db_session
def is_in_blacklist(session, user_vk_id, candidate_vk_id):
    """Проверка, находится ли кандидат в черном списке пользователя"""
    exists = session.query(Blacklist).filter_by(
        user_vk_id=user_vk_id,
        candidate_vk_id=candidate_vk_id
    ).first()

    return exists is not None


@db_session
def remove_from_favorites(session, user_vk_id, candidate_vk_id):
    """Удаление кандидата из избранного. Возвращает bool."""
    favorite = session.query(Favorite).filter_by(
        user_vk_id=user_vk_id,
        candidate_vk_id=candidate_vk_id
    ).first()

    if favorite:
        session.delete(favorite)
        print(f"✅ Кандидат {candidate_vk_id} удален из избранного")
        return True

    return False


@db_session
def remove_from_blacklist(session, user_vk_id, candidate_vk_id):
    """Удаление кандидата из черного списка. Возвращает bool."""
    blacklist_item = session.query(Blacklist).filter_by(
        user_vk_id=user_vk_id,
        candidate_vk_id=candidate_vk_id
    ).first()

    if blacklist_item:
        session.delete(blacklist_item)
        print(f"✅ Кандидат {candidate_vk_id} удален из черного списка")
        return True

    return False


@db_session
def clear_favorites(session, user_vk_id):
    """Полная очистка избранного пользователя. Возвращает int."""
    deleted_count = session.query(Favorite).filter_by(user_vk_id=user_vk_id).delete()
    print(f"✅ Избранное очищено. Удалено записей: {deleted_count}")
    return deleted_count


@db_session
def clear_blacklist(session, user_vk_id):
    """Полная очистка черного списка пользователя. Возвращает int."""
    deleted_count = session.query(Blacklist).filter_by(user_vk_id=user_vk_id).delete()
    print(f"✅ Черный список очищен. Удалено записей: {deleted_count}")
    return deleted_count