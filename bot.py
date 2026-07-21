"""
Основной модуль бота Digital_flirt
Содержит класс Bot для обработки сообщений и взаимодействия с пользователями
"""
import vk_api
from vk_api.longpoll import VkLongPoll, VkEventType
from config import VK_GROUP_TOKEN, VK_USER_TOKEN, VK_GROUP_ID
from vk_client import VKClient
from database import User
from keyboards import (
    get_start_keyboard,
    get_search_keyboard,
    get_candidate_keyboard,
    get_favorites_keyboard,
    get_back_to_menu_keyboard,
    get_age_input_keyboard,
    get_gender_search_keyboard,
    get_favorite_view_keyboard,
    get_blacklist_view_keyboard,
    get_confirm_clear_keyboard
)
from db_queries import (
    get_or_create_user,
    get_or_create_candidate,
    add_to_favorites,
    add_to_blacklist,
    get_user_favorites,
    get_user_blacklist,
    is_in_blacklist,
    remove_from_favorites,
    remove_from_blacklist,
    clear_favorites,
    clear_blacklist,
    )

class Bot:
    """Класс бота для работы с ВКонтакте"""
    def __init__(self):
        """Инициализация бота"""
        self.vk_session = vk_api.VkApi(token=VK_GROUP_TOKEN)
        self.vk = self.vk_session.get_api()
        self.longpoll = VkLongPoll(self.vk_session)
        self.vk_client = VKClient(VK_USER_TOKEN)
        self.user_states = {}
        print("✅ Бот инициализирован")
        print(f"   - ID группы: {VK_GROUP_ID}")
        print(f"   - Long Poll: активен")

    def send_message(self, user_id, message, keyboard=None, attachments=None):
        """Отправка сообщения пользователю"""
        try:
            params = {
                'user_id': user_id,
                'message': message,
                'random_id': vk_api.utils.get_random_id()
            }
            if keyboard is not None:
                params['keyboard'] = keyboard.get_keyboard()
            if attachments:
                params['attachment'] = attachments

            response = self.vk.messages.send(**params)
            print(f"✅ Сообщение успешно отправлено (msg_id: {response})")
        except vk_api.exceptions.ApiError as e:
            print(f"❌ Ошибка API ВКонтакте при отправке: {e}")
            if e.code == 901:
                print("💡 ПОДСКАЗКА: Пользователь не подписан на сообщество!")
        except Exception as e:
            print(f"❌ Неизвестная ошибка отправки: {e}")

    def get_user_state(self, user_id):
        if user_id not in self.user_states:
            self.user_states[user_id] = {'state': 'start', 'data': {}}
        return self.user_states[user_id]

    def set_user_state(self, user_id, state, data=None):
        self.user_states[user_id] = {'state': state, 'data': data or {}}

    def handle_message(self, event):
        user_id = event.user_id
        text = event.text.lower() if event.text else ''

        user_info = self.vk_client.get_user_info(user_id)
        if not user_info:
            self.send_message(user_id, "❌ Ошибка получения информации о пользователе")
            return

        get_or_create_user(
            vk_id=user_id, first_name=user_info['first_name'],
            last_name=user_info['last_name'], city=user_info['city'],
            age=user_info['age'], gender=user_info['gender']
        )

        state_data = self.get_user_state(user_id)
        current_state = state_data['state']

        # ГЛАВНЫЕ КОМАНДЫ
        if text in ['начать', '/start', '🏠 главное меню']:
            self.handle_start(user_id, user_info)
            return
        if text == 'ℹ️ помощь':
            self.handle_help(user_id)
            return

        # ПРОСМОТР СПИСКОВ
        if current_state == 'viewing_favorites':
            if text == '➡️ следующий':
                if state_data['data']['current_index'] < len(state_data['data']['favorites']) - 1:
                    state_data['data']['current_index'] += 1
                self._show_current_favorite(user_id)
                return
            if text == '⬅️ предыдущий':
                if state_data['data']['current_index'] > 0:
                    state_data['data']['current_index'] -= 1
                self._show_current_favorite(user_id)
                return
            if text == '❌ удалить из избранного':
                self.handle_remove_from_favorites(user_id)
                return
            if text == '🗑️ очистить всё избранное':
                self.handle_clear_favorites(user_id)
                return

        if current_state == 'viewing_blacklist':
            if text == '➡️ следующий':
                if state_data['data']['current_index'] < len(state_data['data']['blacklist']) - 1:
                    state_data['data']['current_index'] += 1
                self._show_current_blacklist(user_id)
                return
            if text == '⬅️ предыдущий':
                if state_data['data']['current_index'] > 0:
                    state_data['data']['current_index'] -= 1
                self._show_current_blacklist(user_id)
                return
            if text == '❌ удалить из черного списка':
                self.handle_remove_from_blacklist(user_id)
                return
            if text == '🗑️ очистить весь список':
                self.handle_clear_blacklist(user_id)
                return

        if current_state in ['confirm_clear_favorites', 'confirm_clear_blacklist']:
            self.handle_confirm_clear(user_id, text)
            return

        # ПОИСК
        if 'начать поиск' in text:
            self.handle_start_search(user_id, user_info)
            return
        if text in ['❤️ избранное', '📋 показать избранное', '📋 избранное']:
            self.handle_show_favorites(user_id, user_info)
            return
        # ИСПРАВЛЕННАЯ СТРОКА (было ==, стало in):
        if text in ['🚫 черный список', '📋 черный список']:
            self.handle_show_blacklist(user_id, user_info)
            return
        if text == '🏙️ указать город':
            self.set_user_state(user_id, 'waiting_city')
            self.send_message(user_id, "🏙️ Введите название города:", keyboard=get_back_to_menu_keyboard())
            return
        if text == '👤 указать возраст':
            self.send_message(user_id, "👤 Выберите возрастной диапазон:", keyboard=get_age_input_keyboard())
            return

        if 'ищу женщину' in text or 'ищу мужчину' in text:
            self.handle_gender_selection(user_id, text)
            return
        if text in ['18-25 лет', '25-35 лет', '35-45 лет', '45-60 лет']:
            self.handle_age_selection(user_id, text)
            return

        if text == '➡️ следующий кандидат':
            self.handle_next_candidate(user_id, user_info)
            return
        if text == '❤️ в избранное':
            self.handle_add_to_favorites(user_id)
            return
        if text == '🚫 в черный список':
            self.handle_add_to_blacklist(user_id)
            return

        if current_state == 'waiting_city':
            self.handle_city_input(user_id, event.text, user_info)
            return

        if text in ['◀️ назад', '◀️ назад в меню']:
            self.handle_start(user_id, user_info)
            return

        self.send_message(user_id, "🤔 Не понимаю команду. Нажмите 'ℹ️ Помощь'.", keyboard=get_start_keyboard())

    def handle_start(self, user_id, user_info):
        self.set_user_state(user_id, 'start')
        message = (
            f"👋 Привет, {user_info['first_name']}!\n\n"
            f"Я бот для знакомств Digital_flirt 💕\n\n"
            f"📋 Что я умею:\n"
            f"• 🔍 Искать кандидатов по городу, полу и возрасту\n"
            f"• ❤️ Добавлять в избранное\n"
            f"• 🚫 Добавлять в черный список\n\n"
            f"Выбери действие:"
        )
        self.send_message(user_id, message, keyboard=get_start_keyboard())

    def handle_start_search(self, user_id, user_info):
        if user_info['city'] == 'Не указан':
            self.set_user_state(user_id, 'waiting_city')
            self.send_message(user_id, "🏙️ В вашем профиле не указан город.\n\nВведите название города для поиска:", keyboard=get_back_to_menu_keyboard())
        else:
            self.set_user_state(user_id, 'waiting_gender', {'city': user_info['city']})
            self.send_message(user_id, f"🏙️ Город: {user_info['city']}\n\n👤 Кого вы хотите найти?", keyboard=get_gender_search_keyboard())

    def handle_city_input(self, user_id, city, user_info):
        city_id = self.vk_client.get_city_id_by_name(city)
        if not city_id:
            self.send_message(user_id, f"❌ Город '{city}' не найден.\n\nПопробуй еще раз:", keyboard=get_back_to_menu_keyboard())
            return
        self.set_user_state(user_id, 'waiting_gender', {'city': city})
        self.send_message(user_id, f"✅ Город: {city}\n\n👤 Кого вы хотите найти?", keyboard=get_gender_search_keyboard())

    def handle_gender_selection(self, user_id, text):
        """Обработка выбора пола для поиска"""
        # Используем 'in' для надежной проверки, игнорируя эмодзи
        if 'женщину' in text:
            search_gender, gender_text = 1, 'женщину'
        elif 'мужчину' in text:
            search_gender, gender_text = 2, 'мужчину'
        else:
            return

        state_data = self.get_user_state(user_id)
        city = state_data['data'].get('city')
        if not city:
            self.send_message(user_id, "❌ Сначала укажите город!", keyboard=get_start_keyboard())
            return

        state_data['data']['search_gender'] = search_gender
        self.set_user_state(user_id, 'waiting_age', state_data['data'])
        self.send_message(user_id, f"✅ Ищем: {gender_text}\n\n👤 Выберите возрастной диапазон:", keyboard=get_age_input_keyboard())

    def handle_age_selection(self, user_id, age_range):
        age_ranges = {'18-25 лет': (18, 25), '25-35 лет': (25, 35), '35-45 лет': (35, 45), '45-60 лет': (45, 60)}
        age_from, age_to = age_ranges.get(age_range, (25, 35))

        state_data = self.get_user_state(user_id)
        city = state_data['data'].get('city')
        search_gender = state_data['data'].get('search_gender')

        if not city:
            self.send_message(user_id, "❌ Сначала укажите город!", keyboard=get_search_keyboard())
            return
        if not search_gender:
            self.send_message(user_id, "❌ Сначала выберите, кого ищете!", keyboard=get_gender_search_keyboard())
            return

        self.set_user_state(user_id, 'searching', {
            'city': city, 'age_from': age_from, 'age_to': age_to,
            'search_gender': search_gender, 'candidates': [], 'current_index': 0
        })
        gender_text = 'женщину' if search_gender == 1 else 'мужчину'
        self.send_message(user_id, f"🔍 Ищу {gender_text} в городе {city}, возраст {age_from}-{age_to}...")
        self.handle_next_candidate(user_id, None)

    def handle_next_candidate(self, user_id, user_info):
        state_data = self.get_user_state(user_id)
        if state_data['state'] != 'searching':
            self.send_message(user_id, "❌ Сначала начните поиск!", keyboard=get_start_keyboard())
            return

        city = state_data['data']['city']
        age_from = state_data['data']['age_from']
        age_to = state_data['data']['age_to']
        search_gender = state_data['data']['search_gender']
        candidates = state_data['data']['candidates']
        current_index = state_data['data']['current_index']

        if not candidates or current_index >= len(candidates):
            new_candidates = self.vk_client.search_candidates(user_city=city, age_from=age_from, age_to=age_to, user_gender=search_gender, count=10)
            if not new_candidates:
                self.send_message(user_id, " Кандидаты не найдены.", keyboard=get_start_keyboard())
                self.set_user_state(user_id, 'start')
                return

            blacklist = get_user_blacklist(user_id)
            new_candidates = [c for c in new_candidates if c['vk_id'] not in blacklist]
            if not new_candidates:
                self.send_message(user_id, "😔 Все кандидаты в черном списке.", keyboard=get_start_keyboard())
                self.set_user_state(user_id, 'start')
                return

            state_data['data']['candidates'] = new_candidates
            state_data['data']['current_index'] = 0
            candidates = new_candidates
            current_index = 0

        candidate = candidates[current_index]
        photos = self.vk_client.get_top_photos(candidate['vk_id'], count=3)
        profile_link = self.vk_client.get_profile_link(candidate['domain'], candidate['vk_id'])

        message = (
            f"👤 {candidate['first_name']} {candidate['last_name']}\n"
            f"🎂 Возраст: {candidate['age'] or 'не указан'}\n"
            f"🏙️ Город: {candidate['city']}\n"
            f"🔗 Профиль: {profile_link}\n\n"
            f"📸 Топ-3 фотографии (по лайкам):"
        )
        attachments = self.vk_client.format_photo_attachments(photos) if photos else ""

        self.send_message(user_id, message, keyboard=get_candidate_keyboard(), attachments=attachments)

        get_or_create_candidate(
            vk_id=candidate['vk_id'], first_name=candidate['first_name'],
            last_name=candidate['last_name'], city=candidate['city'],
            age=candidate['age'], gender=candidate['gender'],
            profile_link=profile_link, top_photos=photos
        )
        state_data['data']['current_candidate_id'] = candidate['vk_id']
        state_data['data']['current_index'] = current_index + 1

    def handle_add_to_favorites(self, user_id):
        state_data = self.get_user_state(user_id)
        candidate_id = state_data['data'].get('current_candidate_id')
        if not candidate_id:
            self.send_message(user_id, "❌ Нет кандидата!", keyboard=get_start_keyboard())
            return
        if add_to_favorites(user_id, candidate_id):
            self.send_message(user_id, "❤️ Кандидат добавлен в избранное!", keyboard=get_candidate_keyboard())
        else:
            self.send_message(user_id, "⚠️ Кандидат уже в избранном!", keyboard=get_candidate_keyboard())

    def handle_add_to_blacklist(self, user_id):
        state_data = self.get_user_state(user_id)
        candidate_id = state_data['data'].get('current_candidate_id')
        if not candidate_id:
            self.send_message(user_id, "❌ Нет кандидата!", keyboard=get_start_keyboard())
            return
        if add_to_blacklist(user_id, candidate_id):
            self.send_message(user_id, "🚫 Кандидат добавлен в черный список!", keyboard=get_start_keyboard())
            self.handle_next_candidate(user_id, None)
        else:
            self.send_message(user_id, "⚠️ Кандидат уже в черном списке!", keyboard=get_candidate_keyboard())

    def handle_show_favorites(self, user_id, user_info):
        favorites = get_user_favorites(user_id)
        if not favorites:
            self.send_message(user_id, "📭 У вас пока нет избранных кандидатов.", keyboard=get_start_keyboard())
            return
        self.set_user_state(user_id, 'viewing_favorites', {
            'favorites': [{'vk_id': c.vk_id, 'first_name': c.first_name, 'last_name': c.last_name, 'city': c.city, 'age': c.age, 'domain': None, 'gender': c.gender} for c in favorites],
            'current_index': 0
        })
        self._show_current_favorite(user_id)

    def handle_show_blacklist(self, user_id, user_info):
        blacklist_ids = get_user_blacklist(user_id)
        if not blacklist_ids:
            self.send_message(user_id, " Черный список пуст.", keyboard=get_start_keyboard())
            return
        blacklist_candidates = [self.vk_client.get_user_info(vk_id) for vk_id in blacklist_ids if self.vk_client.get_user_info(vk_id)]
        if not blacklist_candidates:
            self.send_message(user_id, "📭 Черный список пуст.", keyboard=get_start_keyboard())
            return
        self.set_user_state(user_id, 'viewing_blacklist', {'blacklist': blacklist_candidates, 'current_index': 0})
        self._show_current_blacklist(user_id)

    def _show_current_favorite(self, user_id):
        state_data = self.get_user_state(user_id)
        favorites = state_data['data']['favorites']
        current_index = state_data['data']['current_index']
        if not favorites or current_index >= len(favorites):
            self.send_message(user_id, " Избранное пусто.", keyboard=get_start_keyboard())
            self.set_user_state(user_id, 'start')
            return

        candidate = favorites[current_index]
        photos = self.vk_client.get_top_photos(candidate['vk_id'], count=3)
        profile_link = self.vk_client.get_profile_link(candidate.get('domain'), candidate['vk_id'])

        message = (
            f"❤️ Избранное ({current_index + 1}/{len(favorites)})\n\n"
            f"👤 {candidate['first_name']} {candidate['last_name']}\n"
            f"🎂 Возраст: {candidate.get('age') or 'не указан'}\n"
            f"🏙️ Город: {candidate.get('city') or 'не указан'}\n"
            f"🔗 Профиль: {profile_link}\n\n"
            f"📸 Топ-3 фотографии (по лайкам):"
        )
        attachments = self.vk_client.format_photo_attachments(photos) if photos else ""
        has_previous = current_index > 0
        has_next = current_index < len(favorites) - 1

        self.send_message(user_id, message, keyboard=get_favorite_view_keyboard(has_previous, has_next), attachments=attachments)

    def _show_current_blacklist(self, user_id):
        state_data = self.get_user_state(user_id)
        blacklist = state_data['data']['blacklist']
        current_index = state_data['data']['current_index']
        if not blacklist or current_index >= len(blacklist):
            self.send_message(user_id, "📭 Черный список пуст.", keyboard=get_start_keyboard())
            self.set_user_state(user_id, 'start')
            return

        candidate = blacklist[current_index]
        profile_link = self.vk_client.get_profile_link(candidate.get('domain'), candidate['vk_id'])

        message = (
            f" Черный список ({current_index + 1}/{len(blacklist)})\n\n"
            f"👤 {candidate['first_name']} {candidate['last_name']}\n"
            f" Возраст: {candidate.get('age') or 'не указан'}\n"
            f"🏙️ Город: {candidate.get('city') or 'не указан'}\n"
            f"🔗 Профиль: {profile_link}\n\n"
            f"Этот человек не будет появляться в поиске."
        )
        has_previous = current_index > 0
        has_next = current_index < len(blacklist) - 1

        self.send_message(user_id, message, keyboard=get_blacklist_view_keyboard(has_previous, has_next))

    def handle_remove_from_favorites(self, user_id):
        state_data = self.get_user_state(user_id)
        favorites = state_data['data'].get('favorites', [])
        current_index = state_data['data'].get('current_index', 0)
        if not favorites or current_index >= len(favorites):
            self.send_message(user_id, "❌ Нет кандидата для удаления!", keyboard=get_start_keyboard())
            return
        candidate = favorites[current_index]
        if remove_from_favorites(user_id, candidate['vk_id']):
            favorites.pop(current_index)
            if not favorites:
                self.send_message(user_id, "✅ Удален. Избранное пусто.", keyboard=get_start_keyboard())
                self.set_user_state(user_id, 'start')
            else:
                if current_index >= len(favorites): state_data['data']['current_index'] = len(favorites) - 1
                self.send_message(user_id, "✅ Кандидат удален из избранного!")
                self._show_current_favorite(user_id)
        else:
            self.send_message(user_id, "❌ Ошибка удаления!", keyboard=get_start_keyboard())

    def handle_remove_from_blacklist(self, user_id):
        state_data = self.get_user_state(user_id)
        blacklist = state_data['data'].get('blacklist', [])
        current_index = state_data['data'].get('current_index', 0)
        if not blacklist or current_index >= len(blacklist):
            self.send_message(user_id, "❌ Нет кандидата для удаления!", keyboard=get_start_keyboard())
            return
        candidate = blacklist[current_index]
        if remove_from_blacklist(user_id, candidate['vk_id']):
            blacklist.pop(current_index)
            if not blacklist:
                self.send_message(user_id, "✅ Удален. Черный список пуст.", keyboard=get_start_keyboard())
                self.set_user_state(user_id, 'start')
            else:
                if current_index >= len(blacklist): state_data['data']['current_index'] = len(blacklist) - 1
                self.send_message(user_id, "✅ Кандидат удален из черного списка!")
                self._show_current_blacklist(user_id)
        else:
            self.send_message(user_id, "❌ Ошибка удаления!", keyboard=get_start_keyboard())

    def handle_clear_favorites(self, user_id):
        self.set_user_state(user_id, 'confirm_clear_favorites')
        self.send_message(user_id, "⚠️ Очистить ВСЁ избранное?\nЭто нельзя отменить!", keyboard=get_confirm_clear_keyboard('favorites'))

    def handle_clear_blacklist(self, user_id):
        self.set_user_state(user_id, 'confirm_clear_blacklist')
        self.send_message(user_id, "⚠️ Очистить ВЕСЬ черный список?\nЭто нельзя отменить!", keyboard=get_confirm_clear_keyboard('blacklist'))

    def handle_confirm_clear(self, user_id, text):
        state_data = self.get_user_state(user_id)
        current_state = state_data['state']
        if text == '✅ да, очистить':
            if current_state == 'confirm_clear_favorites':
                count = clear_favorites(user_id)
                self.send_message(user_id, f"✅ Избранное очищено! Удалено: {count}.", keyboard=get_start_keyboard())
            elif current_state == 'confirm_clear_blacklist':
                count = clear_blacklist(user_id)
                self.send_message(user_id, f"✅ Черный список очищен! Удалено: {count}.", keyboard=get_start_keyboard())
            self.set_user_state(user_id, 'start')
        elif text == '❌ нет, отмена':
            if current_state == 'confirm_clear_favorites':
                self.handle_show_favorites(user_id, self.vk_client.get_user_info(user_id))
            elif current_state == 'confirm_clear_blacklist':
                self.handle_show_blacklist(user_id, self.vk_client.get_user_info(user_id))

    def handle_help(self, user_id):
        message = "ℹ️ Помощь по боту Digital_flirt\n\n📋 Команды:\n• 🔍 Начать поиск\n• ❤️ Избранное\n• 🚫 Черный список\n• ℹ️ Помощь"
        self.send_message(user_id, message, keyboard=get_start_keyboard())

    def run(self):
        print("\n" + "="*60)
        print("🚀 Бот Digital_flirt запущен!")
        print("="*60 + "\n")
        try:
            for event in self.longpoll.listen():
                if event.type == VkEventType.MESSAGE_NEW and event.to_me:
                    print(f" Новое сообщение от пользователя {event.user_id}")
                    self.handle_message(event)
        except KeyboardInterrupt:
            print("\n\n⚠️ Бот остановлен пользователем")
        except Exception as e:
            print(f"\n❌ Критическая ошибка: {e}")
            import traceback
            traceback.print_exc()