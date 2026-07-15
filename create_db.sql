-- ============================================================
-- Digital_flirt — SQL-скрипт создания базы данных
-- База данных: PostgreSQL
-- Автор: Алексей Губанов
-- Дата: 2026
-- ============================================================

-- Удаление таблиц, если они существуют (в правильном порядке из-за внешних ключей)
DROP TABLE IF EXISTS blacklist CASCADE;
DROP TABLE IF EXISTS favorites CASCADE;
DROP TABLE IF EXISTS candidates CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ============================================================
-- Таблица: users (Пользователи бота)
-- Хранит информацию о пользователях, которые взаимодействуют с ботом
-- ============================================================
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    vk_id INTEGER UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    city VARCHAR(100),
    age INTEGER,
    gender INTEGER,
    last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индексы для ускорения поиска
CREATE INDEX idx_users_vk_id ON users(vk_id);
CREATE INDEX idx_users_city ON users(city);
CREATE INDEX idx_users_gender ON users(gender);

COMMENT ON TABLE users IS 'Пользователи бота Digital_flirt';
COMMENT ON COLUMN users.vk_id IS 'ID пользователя ВКонтакте';
COMMENT ON COLUMN users.gender IS 'Пол: 1 - женский, 2 - мужской';

-- ============================================================
-- Таблица: candidates (Кандидаты для знакомств)
-- Хранит информацию о найденных кандидатах
-- ============================================================
CREATE TABLE candidates (
    id SERIAL PRIMARY KEY,
    vk_id INTEGER UNIQUE NOT NULL,
    first_name VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    city VARCHAR(100),
    age INTEGER,
    gender INTEGER,
    profile_link VARCHAR(255),
    top_photos TEXT,  -- JSON-строка со списком фотографий
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Индексы для ускорения поиска
CREATE INDEX idx_candidates_vk_id ON candidates(vk_id);
CREATE INDEX idx_candidates_city ON candidates(city);
CREATE INDEX idx_candidates_age ON candidates(age);
CREATE INDEX idx_candidates_gender ON candidates(gender);

COMMENT ON TABLE candidates IS 'Кандидаты для знакомств, найденные через VK API';
COMMENT ON COLUMN candidates.profile_link IS 'Ссылка на профиль ВКонтакте';
COMMENT ON COLUMN candidates.top_photos IS 'JSON со списком топ-3 фотографий (по лайкам)';

-- ============================================================
-- Таблица: favorites (Избранные кандидаты)
-- Связывает пользователей с их избранными кандидатами
-- ============================================================
CREATE TABLE favorites (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    candidate_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Внешние ключи
    CONSTRAINT fk_favorites_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_favorites_candidate FOREIGN KEY (candidate_id)
        REFERENCES candidates(id) ON DELETE CASCADE,

    -- Уникальное ограничение: один кандидат может быть в избранном у пользователя только один раз
    CONSTRAINT uq_favorites_user_candidate UNIQUE (user_id, candidate_id)
);

-- Индексы для ускорения поиска
CREATE INDEX idx_favorites_user_id ON favorites(user_id);
CREATE INDEX idx_favorites_candidate_id ON favorites(candidate_id);

COMMENT ON TABLE favorites IS 'Избранные кандидаты пользователей';

-- ============================================================
-- Таблица: blacklist (Черный список)
-- Связывает пользователей с кандидатами, которых они заблокировали
-- ============================================================
CREATE TABLE blacklist (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    candidate_id INTEGER NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    -- Внешние ключи
    CONSTRAINT fk_blacklist_user FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT fk_blacklist_candidate FOREIGN KEY (candidate_id)
        REFERENCES candidates(id) ON DELETE CASCADE,

    -- Уникальное ограничение: один кандидат может быть в ЧС у пользователя только один раз
    CONSTRAINT uq_blacklist_user_candidate UNIQUE (user_id, candidate_id)
);

-- Индексы для ускорения поиска
CREATE INDEX idx_blacklist_user_id ON blacklist(user_id);
CREATE INDEX idx_blacklist_candidate_id ON blacklist(candidate_id);

COMMENT ON TABLE blacklist IS 'Черный список пользователей (заблокированные кандидаты)';

-- ============================================================
-- Проверка создания таблиц
-- ============================================================
DO $$
BEGIN
    RAISE NOTICE '✅ База данных Digital_flirt успешно создана!';
    RAISE NOTICE '   Таблицы: users, candidates, favorites, blacklist';
END $$;

-- ============================================================
-- Примеры данных для тестирования (опционально)
-- ============================================================
-- INSERT INTO users (vk_id, first_name, last_name, city, age, gender)
-- VALUES (397812957, 'Alexey', 'Gubanov', 'Владивосток', 35, 2);
--
-- INSERT INTO candidates (vk_id, first_name, last_name, city, age, gender, profile_link)
-- VALUES (123456789, 'Анна', 'Иванова', 'Владивосток', 28, 1, 'https://vk.com/id123456789');
--
-- INSERT INTO favorites (user_id, candidate_id)
-- VALUES (1, 1);