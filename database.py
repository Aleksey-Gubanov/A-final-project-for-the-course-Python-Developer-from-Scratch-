"""
Модуль с ORM-моделями базы данных Digital_flirt
Единая таблица users для пользователей бота и кандидатов
"""
from sqlalchemy import create_engine, Column, Integer, String, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base, relationship, sessionmaker
from config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD
from datetime import datetime

# Подключение к базе данных
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"
engine = create_engine(DATABASE_URL)

Base = declarative_base()


class User(Base):
    """Единая таблица для всех людей: и пользователей бота, и кандидатов"""
    __tablename__ = 'users'

    # vk_id теперь является Первичным Ключом (Primary Key)
    vk_id = Column(Integer, primary_key=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    city = Column(String(100))
    age = Column(Integer)
    gender = Column(Integer)
    profile_link = Column(String(255))
    top_photos = Column(Text)  # JSON строка с фото

    # Флаг: True, если этот человек писал боту (реальный пользователь)
    is_bot_user = Column(Boolean, default=False)
    last_activity = Column(DateTime, default=datetime.utcnow)

    # Связи для избранного
    favorites_sent = relationship("Favorite", foreign_keys="Favorite.user_vk_id", back_populates="user")
    favorites_received = relationship("Favorite", foreign_keys="Favorite.candidate_vk_id", back_populates="candidate")

    # Связи для черного списка
    blacklist_sent = relationship("Blacklist", foreign_keys="Blacklist.user_vk_id", back_populates="user")
    blacklist_received = relationship("Blacklist", foreign_keys="Blacklist.candidate_vk_id", back_populates="candidate")


class Favorite(Base):
    """Таблица избранных"""
    __tablename__ = 'favorites'

    id = Column(Integer, primary_key=True)
    user_vk_id = Column(Integer, ForeignKey('users.vk_id'), nullable=False)
    candidate_vk_id = Column(Integer, ForeignKey('users.vk_id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", foreign_keys=[user_vk_id], back_populates="favorites_sent")
    candidate = relationship("User", foreign_keys=[candidate_vk_id], back_populates="favorites_received")


class Blacklist(Base):
    """Таблица черного списка"""
    __tablename__ = 'blacklist'

    id = Column(Integer, primary_key=True)
    user_vk_id = Column(Integer, ForeignKey('users.vk_id'), nullable=False)
    candidate_vk_id = Column(Integer, ForeignKey('users.vk_id'), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", foreign_keys=[user_vk_id], back_populates="blacklist_sent")
    candidate = relationship("User", foreign_keys=[candidate_vk_id], back_populates="blacklist_received")


# Создаем все таблицы
Base.metadata.create_all(engine)

# Фабрика сессий
Session = sessionmaker(bind=engine, expire_on_commit=False)
def create_tables():
    """
    Создание всех таблиц в базе данных.
    Вызывается автоматически при импорте, но можно вызвать явно.
    """
    Base.metadata.create_all(engine)
    print("✅ Таблицы проверены/созданы в базе данных")