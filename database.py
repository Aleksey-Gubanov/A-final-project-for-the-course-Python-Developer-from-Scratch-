from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, sessionmaker
from datetime import datetime
from config import DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

# Создаем подключение к базе данных
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


# Модель таблицы users
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    vk_id = Column(Integer, unique=True, nullable=False, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    city = Column(String)
    age = Column(Integer)
    gender = Column(Integer)
    last_activity = Column(DateTime, default=datetime.utcnow)

    # Связи с другими таблицами
    favorites = relationship("Favorite", back_populates="user")
    blacklist = relationship("Blacklist", back_populates="user")


# Модель таблицы candidates
class Candidate(Base):
    __tablename__ = "candidates"

    id = Column(Integer, primary_key=True, index=True)
    vk_id = Column(Integer, unique=True, nullable=False, index=True)
    first_name = Column(String, nullable=False)
    last_name = Column(String, nullable=False)
    city = Column(String)
    age = Column(Integer)
    gender = Column(Integer)
    profile_link = Column(String)
    top_photos = Column(JSON)  # Храним JSON с топ-3 фото

    # Связи с другими таблицами
    favorites = relationship("Favorite", back_populates="candidate")
    blacklist = relationship("Blacklist", back_populates="candidate")


# Модель таблицы favorites
class Favorite(Base):
    __tablename__ = "favorites"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    added_at = Column(DateTime, default=datetime.utcnow)

    # Связи
    user = relationship("User", back_populates="favorites")
    candidate = relationship("Candidate", back_populates="favorites")


# Модель таблицы blacklist
class Blacklist(Base):
    __tablename__ = "blacklist"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    candidate_id = Column(Integer, ForeignKey("candidates.id"), nullable=False)
    added_at = Column(DateTime, default=datetime.utcnow)

    # Связи
    user = relationship("User", back_populates="blacklist")
    candidate = relationship("Candidate", back_populates="blacklist")


# Функция для создания всех таблиц
def create_tables():
    Base.metadata.create_all(bind=engine)
    print("✅ Таблицы успешно созданы в базе данных vkindb")


# Функция для получения сессии
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()