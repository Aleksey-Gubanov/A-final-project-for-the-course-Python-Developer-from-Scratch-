"""
Модуль для работы с VK API
Содержит класс VKClient для взаимодействия с ВКонтакте
"""

import vk_api
from datetime import datetime


class VKClient:
    """Класс для работы с VK API"""

    def __init__(self, token):
        """
        Инициализация клиента VK API

        Args:
            token (str): Токен доступа ВКонтакте
        """
        self.vk_session = vk_api.VkApi(token=token)
        self.vk = self.vk_session.get_api()

    def get_user_info(self, user_id):
        """
        Получение информации о пользователе по его ID

        Args:
            user_id (int): ID пользователя ВКонтакте

        Returns:
            dict: Информация о пользователе или None при ошибке
        """
        try:
            response = self.vk.users.get(
                user_ids=user_id,
                fields='city, bdate, sex, domain'
            )

            if not response:
                return None

            user = response[0]

            # Определяем город
            city = 'Не указан'
            if user.get('city') and user['city'].get('title'):
                city = user['city']['title']

            # Вычисляем возраст
            age = self._calculate_age(user.get('bdate'))

            return {
                'vk_id': user['id'],
                'first_name': user['first_name'],
                'last_name': user.get('last_name', ''),
                'city': city,
                'age': age,
                'gender': user.get('sex', 0),
                'domain': user.get('domain')
            }

        except Exception as e:
            print(f"❌ Ошибка получения информации о пользователе {user_id}: {e}")
            return None

    def _calculate_age(self, bdate):
        """
        Вычисление возраста из даты рождения

        Args:
            bdate (str): Дата рождения в формате "DD.MM.YYYY" или "DD.MM"

        Returns:
            int or None: Возраст или None, если не удалось вычислить
        """
        if not bdate:
            return None

        try:
            parts = bdate.split('.')
            if len(parts) == 3:
                birth_year = int(parts[2])
                current_year = datetime.now().year
                return current_year - birth_year
        except (ValueError, IndexError):
            pass

        return None

    def get_city_id_by_name(self, city_name):
        """
        Получение ID города по названию через VK API

        Args:
            city_name (str): Название города

        Returns:
            int or None: ID города или None, если не найден
        """
        try:
            # Россия имеет country_id = 1
            country_id = 1

            response = self.vk.database.getCities(
                country_id=country_id,
                q=city_name,
                count=10
            )

            cities = response.get('items', [])

            if not cities:
                print(f"⚠️ Город '{city_name}' не найден")
                return None

            # Ищем точное совпадение (без учета регистра)
            # ВАЖНО: VK API возвращает поле 'title', а не 'name'!
            for city in cities:
                city_title = city.get('title', '')
                if city_title.lower() == city_name.lower():
                    print(f"✅ Найден город: {city_title} (ID: {city['id']})")
                    return city['id']

            # Если точного совпадения нет, берем первый результат
            first_city = cities[0]
            first_title = first_city.get('title', 'Неизвестно')
            print(f"✅ Найден похожий город: {first_title} (ID: {first_city['id']})")
            return first_city['id']

        except Exception as e:
            print(f"❌ Ошибка поиска города '{city_name}': {e}")
            return None

    def search_candidates(self, user_city, age_from, age_to, user_gender, count=20):
        """
        Поиск кандидатов для знакомств

        Args:
            user_city (str): Название города пользователя
            age_from (int): Минимальный возраст кандидата
            age_to (int): Максимальный возраст кандидата
            user_gender (int): Пол ИСКОМОГО человека (1 - женский, 2 - мужской)
            count (int): Количество кандидатов для поиска

        Returns:
            list: Список кандидатов
        """
        try:
            # ВАЖНО: user_gender - это пол искомого человека (НЕ инвертируем!)
            # 1 - ищем женщин, 2 - ищем мужчин
            search_gender = user_gender

            # Валидация возраста
            age_from = max(18, min(99, age_from))
            age_to = max(18, min(99, age_to))

            if age_from > age_to:
                print(f"⚠️ Возраст 'от' ({age_from}) больше, чем 'до' ({age_to}). Меняем местами.")
                age_from, age_to = age_to, age_from

            # Получаем ID города по названию
            city_id = self.get_city_id_by_name(user_city)

            if not city_id:
                print(f"❌ Не удалось найти город '{user_city}'")
                return []

            gender_text = 'женщин' if search_gender == 1 else 'мужчин'
            print(f"🔍 Поиск: город={user_city} (ID:{city_id}), "
                  f"возраст={age_from}-{age_to}, ищем {gender_text}")

            # Поиск пользователей через VK API
            response = self.vk.users.search(
                count=count,
                sex=search_gender,
                age_from=age_from,
                age_to=age_to,
                city=city_id,
                status=6,
                has_photo=1,
                fields='city, bdate, sex, domain'
            )

            candidates = []

            for item in response.get('items', []):
                # Пропускаем удаленные или заблокированные профили
                if item.get('deactivated'):
                    continue

                # Определяем город
                city = 'Не указан'
                if item.get('city') and item['city'].get('title'):
                    city = item['city']['title']

                # Вычисляем возраст
                age = self._calculate_age(item.get('bdate'))

                # Если last_name пустой или совпадает с городом - ставим прочерк
                last_name = item.get('last_name', '')
                if not last_name or last_name == city:
                    last_name = '—'

                candidate = {
                    'vk_id': item['id'],
                    'first_name': item['first_name'],
                    'last_name': last_name,
                    'city': city,
                    'age': age,
                    'gender': item.get('sex', 0),
                    'domain': item.get('domain')
                }
                candidates.append(candidate)

            print(f"✅ Найдено кандидатов: {len(candidates)}")
            return candidates

        except Exception as e:
            print(f"❌ Ошибка поиска кандидатов: {e}")
            return []

    def get_top_photos(self, user_id, count=3):
        """
        Получение топ-N самых популярных фотографий пользователя
        (сортировка по количеству лайков)

        Args:
            user_id (int): ID пользователя
            count (int): Количество фотографий (по умолчанию 3)

        Returns:
            list: Список словарей с информацией о фото
        """
        try:
            response = self.vk.photos.get(
                owner_id=user_id,
                album_id='profile',
                extended=1,
                count=200,
                photo_sizes=1
            )

            photos = []

            for photo in response.get('items', []):
                # Получаем URL самого большого размера
                sizes = photo.get('sizes', [])
                if not sizes:
                    continue

                max_size = max(sizes, key=lambda x: x['width'] * x['height'])
                photo_url = max_size['url']

                photos.append({
                    'url': photo_url,
                    'likes': photo.get('likes', {}).get('count', 0),
                    'id': photo['id'],
                    'owner_id': photo['owner_id']
                })

            # Сортируем по количеству лайков (по убыванию)
            photos.sort(key=lambda x: x['likes'], reverse=True)

            # Берем топ-N фотографий
            top_photos = photos[:count]

            return top_photos

        except Exception as e:
            print(f"❌ Ошибка получения фотографий пользователя {user_id}: {e}")
            return []

    def get_profile_link(self, domain, vk_id=None):
        """
        Получение ссылки на профиль пользователя

        Args:
            domain (str): Короткое имя пользователя (domain)
            vk_id (int): ID пользователя (используется, если domain не указан)

        Returns:
            str: Ссылка на профиль
        """
        if domain:
            return f"https://vk.com/{domain}"
        elif vk_id:
            return f"https://vk.com/id{vk_id}"
        return None

    def format_photo_attachments(self, photos):
        """
        Форматирование фотографий для отправки в сообщения ВК
        Формат: photo{owner_id}_{photo_id}

        Args:
            photos (list): Список словарей с информацией о фото

        Returns:
            str: Строка с attachments для messages.send
        """
        if not photos:
            return ""

        attachments = []
        for photo in photos:
            attachment = f"photo{photo['owner_id']}_{photo['id']}"
            attachments.append(attachment)

        return ",".join(attachments)