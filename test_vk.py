"""Тестирование класса VKClient"""

from vk_client import VKClient
from config import VK_GROUP_TOKEN


def test_vk_client():
    """Тестирование всех методов VKClient"""

    print("🔧 Инициализация VKClient...")
    client = VKClient(VK_GROUP_TOKEN)

    # Тест 1: Получение информации о пользователе
    print("\n" + "="*60)
    print("📝 Тест 1: Получение информации о пользователе")
    print("="*60)
    user_info = client.get_user_info(397812957)  # Твой ID
    if user_info:
        print(f"✅ Имя: {user_info['first_name']} {user_info['last_name']}")
        print(f"✅ Город: {user_info['city']}")
        print(f"✅ Возраст: {user_info['age']}")
        print(f"✅ Пол: {user_info['gender']}")
        print(f"✅ Domain: {user_info['domain']}")
    else:
        print("❌ Не удалось получить информацию")

    # Тест 2: Поиск города через API
    print("\n" + "="*60)
    print("🏙️ Тест 2: Поиск города через VK API")
    print("="*60)
    test_cities = ['Владивосток', 'Москва', 'Уссурийск', 'Находка']

    for city_name in test_cities:
        city_id = client.get_city_id_by_name(city_name)
        if city_id:
            print(f"  ✅ {city_name} → ID: {city_id}")
        else:
            print(f"  ❌ {city_name} → не найден")

    # Тест 3: Поиск кандидатов с ручным вводом возраста
    print("\n" + "="*60)
    print("🔍 Тест 3: Поиск кандидатов")
    print("="*60)

    # Запрашиваем город
    user_city = input("\n🏙️ Введите город для поиска (например, 'Владивосток'): ").strip()
    if not user_city:
        user_city = 'Владивосток'
        print(f"💡 Используем город по умолчанию: {user_city}")

    # Запрашиваем возраст "ОТ"
    age_from_input = input("👤 Возраст ОТ (минимум, Enter = 25): ").strip()
    age_from = int(age_from_input) if age_from_input.isdigit() else 25

    # Запрашиваем возраст "ДО"
    age_to_input = input("👤 Возраст ДО (максимум, Enter = 35): ").strip()
    age_to = int(age_to_input) if age_to_input.isdigit() else 35

    # Пол: 1 - ищем женщин, 2 - ищем мужчин
    print("\n💡 Пол поиска: 1 - ищем женщин, 2 - ищем мужчин")
    gender_input = input("🔢 Кого ищем? (1 - женщин, 2 - мужчин, Enter = 1): ").strip()
    user_gender = int(gender_input) if gender_input.isdigit() else 1

    print(f"\n📋 Параметры поиска:")
    print(f"   Город: {user_city}")
    print(f"   Возраст: {age_from} - {age_to}")
    print(f"   Ищем: {'женщин' if user_gender == 1 else 'мужчин'}")
    print()

    candidates = client.search_candidates(
        user_city=user_city,
        age_from=age_from,
        age_to=age_to,
        user_gender=user_gender,
        count=10
    )

    if candidates:
        print(f"\n✅ Найдено кандидатов: {len(candidates)}")
        print("\n" + "-"*60)

        for i, candidate in enumerate(candidates[:5], 1):
            profile_link = client.get_profile_link(candidate['domain'], candidate['vk_id'])
            print(f"\n  {i}. {candidate['first_name']} {candidate['last_name']}")
            print(f"     Возраст: {candidate['age']}")
            print(f"     Город: {candidate['city']}")
            print(f"     Профиль: {profile_link}")

        # Тест 4: Получение фотографий первых 3 кандидатов
        print("\n" + "="*60)
        print("📸 Тест 4: Получение фотографий (топ-3 по лайкам)")
        print("="*60)

        for i, candidate in enumerate(candidates[:3], 1):
            print(f"\n🔹 Кандидат {i}: {candidate['first_name']} {candidate['last_name']}")

            photos = client.get_top_photos(candidate['vk_id'], count=3)

            if photos:
                print(f"   ✅ Найдено фотографий: {len(photos)}")
                for j, photo in enumerate(photos, 1):
                    print(f"      {j}. Лайков: {photo['likes']}, URL: {photo['url'][:50]}...")

                # Форматируем attachments
                attachments = client.format_photo_attachments(photos)
                print(f"   🔗 Attachments: {attachments}")
            else:
                print(f"   ❌ Фотографии не найдены")

        print("\n" + "="*60)
        print("✅ Тестирование завершено успешно!")
        print("="*60)
    else:
        print("❌ Кандидаты не найдены")
        print("💡 Попробуй:")
        print("   - Расширить возрастной диапазон")
        print("   - Выбрать более крупный город")
        print("   - Проверить токен")


if __name__ == "__main__":
    test_vk_client()
