-- ============================================================
-- Digital_flirt — SQL-скрипт создания базы данных (Версия 2.0)
-- Единая таблица users для пользователей и кандидатов
-- База данных: PostgreSQL
-- Автор: Алексей Губанов
-- Дата: 2026
-- ============================================================

-- Удаление старых таблиц (если существуют)
DROP TABLE IF EXISTS blacklist CASCADE;
DROP TABLE IF EXISTS favorites CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ============================================================
-- Единая таблица: users (Пользователи бота и кандидаты)
-- vk_id является первичным ключом (уникальный ID ВКонтакте)
-- is_bot_user: TRUE если человек писал боту, FALSE если кандидат
-- ============================================================
CREATE TABLE users (
    vk_id INTEGER PRIMARY KEY,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    city VARCHAR(100),
    age INTEGER,
    gender INTEGER,
    profile_link VARCHAR(255),
    top_photos TEXT,
    is_bot_user BOOLEAN DEFAULT FALSE,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индексы для ускорения поиска
CREATE INDEX idx_users_city ON users(city);
CREATE INDEX idx_users_gender ON users(gender);
CREATE INDEX idx_users_age ON users(age);
CREATE INDEX idx_users_is_bot_user ON users(is_bot_user);

COMMENT ON TABLE users IS 'Единая таблица для пользователей бота и кандидатов';
COMMENT ON COLUMN users.vk_id IS 'Уникальный ID пользователя ВКонтакте (Primary Key)';
COMMENT ON COLUMN users.is_bot_user IS 'TRUE = пользователь бота, FALSE = кандидат';
COMMENT ON COLUMN users.top_photos IS 'JSON со списком топ-3 фотографий (по лайкам)';

-- ============================================================
-- Таблица: favorites (Избранные кандидаты)
-- Связывает пользователей с их избранными кандидатами
-- ============================================================
CREATE TABLE favorites (
    id SERIAL PRIMARY KEY,
    user_vk_id INTEGER NOT NULL,
    candidate_vk_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Внешние ключи с каскадным удалением
    CONSTRAINT fk_favorites_user FOREIGN KEY (user_vk_id)
        REFERENCES users(vk_id) ON DELETE CASCADE,
    CONSTRAINT fk_favorites_candidate FOREIGN KEY (candidate_vk_id)
        REFERENCES users(vk_id) ON DELETE CASCADE,

    -- Уникальное ограничение: один кандидат может быть в избранном только один раз
    CONSTRAINT uq_favorites_user_candidate UNIQUE (user_vk_id, candidate_vk_id)
);

-- Индексы для ускорения поиска
CREATE INDEX idx_favorites_user_vk_id ON favorites(user_vk_id);
CREATE INDEX idx_favorites_candidate_vk_id ON favorites(candidate_vk_id);

COMMENT ON TABLE favorites IS 'Избранные кандидаты пользователей';

-- ============================================================
-- Таблица: blacklist (Черный список)
-- Связывает пользователей с кандидатами, которых они заблокировали
-- ============================================================
CREATE TABLE blacklist (
    id SERIAL PRIMARY KEY,
    user_vk_id INTEGER NOT NULL,
    candidate_vk_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Внешние ключи с каскадным удалением
    CONSTRAINT fk_blacklist_user FOREIGN KEY (user_vk_id)
        REFERENCES users(vk_id) ON DELETE CASCADE,
    CONSTRAINT fk_blacklist_candidate FOREIGN KEY (candidate_vk_id)
        REFERENCES users(vk_id) ON DELETE CASCADE,

    -- Уникальное ограничение: один кандидат может быть в ЧС только один раз
    CONSTRAINT uq_blacklist_user_candidate UNIQUE (user_vk_id, candidate_vk_id)
);

-- Индексы для ускорения поиска
CREATE INDEX idx_blacklist_user_vk_id ON blacklist(user_vk_id);
CREATE INDEX idx_blacklist_candidate_vk_id ON blacklist(candidate_vk_id);

COMMENT ON TABLE blacklist IS 'Черный список пользователей (заблокированные кандидаты)';

-- ============================================================
-- Проверка создания таблиц
-- ============================================================
DO $$
BEGIN
    RAISE NOTICE '✅ База данных Digital_flirt (v2.0) успешно создана!';
    RAISE NOTICE '   Таблицы: users (единая), favorites, blacklist';
    RAISE NOTICE '   Связи: 1:N (users -> favorites), 1:N (users -> blacklist)';
END $$;

-- ============================================================
-- Примеры данных для тестирования (опционально)
-- ============================================================
-- INSERT INTO users (vk_id, first_name, last_name, city, age, gender, is_bot_user)
-- VALUES (397812957, 'Alexey', 'Gubanov', 'Владивосток', 35, 2, TRUE);
--
-- INSERT INTO users (vk_id, first_name, last_name, city, age, gender, is_bot_user, profile_link)
-- VALUES (123456789, 'Анна', 'Иванова', 'Владивосток', 28, 1, FALSE, 'https://vk.com/id123456789');
--
-- INSERT INTO favorites (user_vk_id, candidate_vk_id)
-- VALUES (397812957, 123456789);