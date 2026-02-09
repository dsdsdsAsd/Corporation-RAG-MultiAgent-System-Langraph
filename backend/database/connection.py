"""
Подключение к базам данных: PostgreSQL и Supabase.
Инициализация клиентов для работы с векторным хранилищем.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from supabase import create_client, Client
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings
from typing import Generator
import os

from backend.config.settings import settings


# SQLAlchemy Engine для PostgreSQL
engine = create_engine(
    settings.postgres_db_url,
    pool_pre_ping=True,  # Проверка соединения перед использованием
    pool_size=5,
    max_overflow=10,
    echo=settings.environment == "development"  # Логирование SQL в dev режиме
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    Dependency для получения сессии БД в FastAPI.
    
    Yields:
        Session: SQLAlchemy сессия
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Supabase клиент
_supabase_client: Client | None = None


def get_supabase_client() -> Client:
    """
    Получить Supabase клиент (singleton).
    
    Returns:
        Client: Supabase клиент
    """
    global _supabase_client
    
    if _supabase_client is None:
        _supabase_client = create_client(
            settings.supabase_url,
            settings.supabase_key
        )
    
    return _supabase_client


# OpenAI Embeddings
_embeddings: OpenAIEmbeddings | None = None


def get_embeddings() -> OpenAIEmbeddings:
    """
    Получить OpenAI Embeddings модель (singleton).
    
    Returns:
        OpenAIEmbeddings: Модель для создания эмбеддингов
    """
    global _embeddings
    
    if _embeddings is None:
        _embeddings = OpenAIEmbeddings(
            model=settings.embedding_model,
            openai_api_key=settings.openai_api_key
        )
    
    return _embeddings


# Vector Store
_vector_store: SupabaseVectorStore | None = None


def get_vector_store() -> SupabaseVectorStore:
    """
    Получить Supabase Vector Store (singleton).
    
    Returns:
        SupabaseVectorStore: Векторное хранилище для RAG
    """
    global _vector_store
    
    if _vector_store is None:
        supabase_client = get_supabase_client()
        embeddings = get_embeddings()
        
        _vector_store = SupabaseVectorStore(
            client=supabase_client,
            embedding=embeddings,
            table_name="knowledge_base",
            query_name="match_documents"  # RPC функция для векторного поиска
        )
    
    return _vector_store


def test_connections() -> dict[str, bool]:
    """
    Тестирование подключений к БД.
    
    Returns:
        dict: Статус подключений
    """
    results = {
        "postgres": False,
        "supabase": False,
        "embeddings": False
    }
    
    # Тест PostgreSQL
    try:
        with engine.connect() as conn:
            conn.execute("SELECT 1")
        results["postgres"] = True
    except Exception as e:
        print(f"PostgreSQL connection failed: {e}")
    
    # Тест Supabase
    try:
        client = get_supabase_client()
        # Простой запрос для проверки
        client.table("users").select("id").limit(1).execute()
        results["supabase"] = True
    except Exception as e:
        print(f"Supabase connection failed: {e}")
    
    # Тест Embeddings
    try:
        embeddings = get_embeddings()
        # Создаем тестовый эмбеддинг
        embeddings.embed_query("test")
        results["embeddings"] = True
    except Exception as e:
        print(f"OpenAI Embeddings failed: {e}")
    
    return results
