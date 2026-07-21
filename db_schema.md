# Схема базы данных Digital_flirt (Версия 2.0)

## Описание
Единая таблица `users` хранит как пользователей бота (флаг `is_bot_user = TRUE`), так и кандидатов (флаг `is_bot_user = FALSE`). Это устраняет дублирование структуры и позволяет кандидату в любой момент стать пользователем.

```mermaid
erDiagram
    USERS ||--o{ FAVORITES : "has favorites"
    USERS ||--o{ BLACKLIST : "has blacklist"
    USERS ||--o{ FAVORITES : "is favorite of"
    USERS ||--o{ BLACKLIST : "is blocked by"

    USERS {
        int vk_id PK "Уникальный ID ВКонтакте"
        string first_name "Имя"
        string last_name "Фамилия"
        string city "Город"
        int age "Возраст"
        int gender "Пол: 1=жен, 2=муж"
        string profile_link "Ссылка на профиль"
        text top_photos "JSON с топ-3 фото"
        boolean is_bot_user "TRUE=пользователь бота"
        timestamp last_activity "Последняя активность"
    }

    FAVORITES {
        int id PK "Первичный ключ"
        int user_vk_id FK "ID пользователя"
        int candidate_vk_id FK "ID кандидата"
        timestamp created_at "Дата добавления"
    }

    BLACKLIST {
        int id PK "Первичный ключ"
        int user_vk_id FK "ID пользователя"
        int candidate_vk_id FK "ID кандидата"
        timestamp created_at "Дата добавления"
    }