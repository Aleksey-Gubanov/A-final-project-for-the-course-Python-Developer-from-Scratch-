"""
Модуль клавиатур для бота Digital_flirt
Содержит функции создания кнопок для взаимодействия с пользователем

Все клавиатуры используют inline=True для корректного отображения
на всех платформах (десктоп Windows, Android, iOS).
"""

from vk_api.keyboard import VkKeyboard, VkKeyboardColor


def get_start_keyboard():
    """
    Стартовая клавиатура при команде /start

    Returns:
        VkKeyboard: Клавиатура с кнопками главного меню
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    # Первая строка
    keyboard.add_button(
        "🔍 Начать поиск",
        color=VkKeyboardColor.POSITIVE,
    )
    keyboard.add_line()

    # Вторая строка
    keyboard.add_button(
        "❤️ Избранное",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_button(
        "🚫 Черный список",
        color=VkKeyboardColor.NEGATIVE,
    )
    keyboard.add_line()

    # Третья строка
    keyboard.add_button(
        "ℹ️ Помощь",
        color=VkKeyboardColor.SECONDARY,
    )

    print(f"✅ Клавиатура создана: {keyboard.get_keyboard()}")
    return keyboard


def get_search_keyboard():
    """
    Клавиатура для настройки поиска (ввод города и возраста)

    Returns:
        VkKeyboard: Клавиатура с кнопками
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    keyboard.add_button(
        "🏙️ Указать город",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_button(
        "👤 Указать возраст",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_line()
    keyboard.add_button(
        "◀️ Назад в меню",
        color=VkKeyboardColor.SECONDARY,
    )

    return keyboard


def get_candidate_keyboard():
    """
    Клавиатура при показе кандидата

    Returns:
        VkKeyboard: Клавиатура с кнопками навигации и действий
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    # Верхний ряд: действия с текущим кандидатом
    keyboard.add_button(
        "❤️ В избранное",
        color=VkKeyboardColor.POSITIVE,
    )
    keyboard.add_button(
        "🚫 В черный список",
        color=VkKeyboardColor.NEGATIVE,
    )
    keyboard.add_line()

    # Второй ряд: навигация
    keyboard.add_button(
        "➡️ Следующий кандидат",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_line()

    # Третий ряд: быстрый доступ к спискам
    keyboard.add_button(
        "📋 Избранное",
        color=VkKeyboardColor.SECONDARY,
    )
    keyboard.add_button(
        "📋 Черный список",
        color=VkKeyboardColor.SECONDARY,
    )
    keyboard.add_line()

    # Нижний ряд: главное меню
    keyboard.add_button(
        "🏠 Главное меню",
        color=VkKeyboardColor.SECONDARY,
    )

    return keyboard


def get_favorites_keyboard():
    """
    Клавиатура для просмотра избранного

    Returns:
        VkKeyboard: Клавиатура с кнопками
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    keyboard.add_button(
        "📋 Показать избранное",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_line()
    keyboard.add_button(
        "🏠 Главное меню",
        color=VkKeyboardColor.SECONDARY,
    )

    return keyboard


def get_back_to_menu_keyboard():
    """
    Простая клавиатура с кнопкой возврата в меню

    Returns:
        VkKeyboard: Клавиатура
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    keyboard.add_button(
        "🏠 Главное меню",
        color=VkKeyboardColor.SECONDARY,
    )

    return keyboard


def get_age_input_keyboard():
    """
    Клавиатура для ввода возраста

    Returns:
        VkKeyboard: Клавиатура с подсказками по возрастным диапазонам
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    keyboard.add_button(
        "18-25 лет",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_button(
        "25-35 лет",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_line()

    keyboard.add_button(
        "35-45 лет",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_button(
        "45-60 лет",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_line()

    keyboard.add_button(
        "◀️ Назад",
        color=VkKeyboardColor.SECONDARY,
    )

    return keyboard


def get_gender_search_keyboard():
    """
    Клавиатура для выбора пола искомого человека

    Returns:
        VkKeyboard: Клавиатура с кнопками выбора пола
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    keyboard.add_button(
        "👩 Ищу женщину",
        color=VkKeyboardColor.POSITIVE,
    )
    keyboard.add_button(
        "👨 Ищу мужчину",
        color=VkKeyboardColor.PRIMARY,
    )
    keyboard.add_line()

    keyboard.add_button(
        "◀️ Назад",
        color=VkKeyboardColor.SECONDARY,
    )

    return keyboard


def get_favorite_view_keyboard(has_previous=False, has_next=False):
    """
    Клавиатура для просмотра избранного (с навигацией)

    Args:
        has_previous (bool): Есть ли предыдущий кандидат
        has_next (bool): Есть ли следующий кандидат

    Returns:
        VkKeyboard: Клавиатура с кнопками навигации
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    # Кнопки навигации
    if has_previous:
        keyboard.add_button(
            "⬅️ Предыдущий",
            color=VkKeyboardColor.SECONDARY,
        )
    if has_next:
        keyboard.add_button(
            "➡️ Следующий",
            color=VkKeyboardColor.SECONDARY,
        )

    keyboard.add_line()

    # Кнопки действий
    keyboard.add_button(
        "❌ Удалить из избранного",
        color=VkKeyboardColor.NEGATIVE,
    )
    keyboard.add_line()

    keyboard.add_button(
        "🗑️ Очистить всё избранное",
        color=VkKeyboardColor.NEGATIVE,
    )
    keyboard.add_line()

    keyboard.add_button(
        "🏠 Главное меню",
        color=VkKeyboardColor.PRIMARY,
    )

    return keyboard


def get_blacklist_view_keyboard(has_previous=False, has_next=False):
    """
    Клавиатура для просмотра черного списка (с навигацией)

    Args:
        has_previous (bool): Есть ли предыдущий кандидат
        has_next (bool): Есть ли следующий кандидат

    Returns:
        VkKeyboard: Клавиатура с кнопками навигации
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    # Кнопки навигации
    if has_previous:
        keyboard.add_button(
            "⬅️ Предыдущий",
            color=VkKeyboardColor.SECONDARY,
        )
    if has_next:
        keyboard.add_button(
            "➡️ Следующий",
            color=VkKeyboardColor.SECONDARY,
        )

    keyboard.add_line()

    # Кнопки действий
    keyboard.add_button(
        "❌ Удалить из черного списка",
        color=VkKeyboardColor.POSITIVE,
    )
    keyboard.add_line()

    keyboard.add_button(
        "🗑️ Очистить весь список",
        color=VkKeyboardColor.NEGATIVE,
    )
    keyboard.add_line()

    keyboard.add_button(
        "🏠 Главное меню",
        color=VkKeyboardColor.PRIMARY,
    )

    return keyboard


def get_confirm_clear_keyboard(list_type='favorites'):
    """
    Клавиатура подтверждения очистки списка

    Args:
        list_type (str): Тип списка ('favorites' или 'blacklist')

    Returns:
        VkKeyboard: Клавиатура с кнопками подтверждения
    """
    keyboard = VkKeyboard(one_time=False, inline=True)

    keyboard.add_button(
        "✅ Да, очистить",
        color=VkKeyboardColor.NEGATIVE,
    )
    keyboard.add_button(
        "❌ Нет, отмена",
        color=VkKeyboardColor.SECONDARY,
    )

    return keyboard