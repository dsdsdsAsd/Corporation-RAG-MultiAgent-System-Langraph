
import os
from sqlalchemy import create_engine, text
from langchain_openai import OpenAIEmbeddings
from backend.config.settings import settings

# 1. Проверка подключения и данных в БД
url = settings.postgres_db_url
print(f"--- Checking Database at: {url.split('@')[1]} ---")

try:
    engine = create_engine(url)
    with engine.connect() as conn:
        # Считаем чанки в базе знаний
        result = conn.execute(text("SELECT count(*) FROM knowledge_base"))
        count = result.scalar()
        print(f"✅ Total chunks in knowledge_base Table: {count}")
        
        # Смотрим последние 5 документов
        if count > 0:
            result = conn.execute(text("SELECT DISTINCT metadata->>'source' FROM knowledge_base LIMIT 5"))
            sources = [row[0] for row in result]
            print(f"✅ Unique sources found: {sources}")
        else:
            print("⚠️ The knowledge_base table is EMPTY.")

except Exception as e:
    print(f"❌ Database error: {e}")

# 2. Проверка Embedding модели (OpenAI)
print("\n--- Testing OpenAI Embeddings ---")
try:
    embeddings = OpenAIEmbeddings(
        model=settings.embedding_model,
        openai_api_key=settings.openai_api_key
    )
    test_vector = embeddings.embed_query("Привет, это тестовый запрос для векторизации.")
    print(f"✅ Embedding Success! Vector dimension: {len(test_vector)}")
except Exception as e:
    print(f"❌ Embedding Error: {e}")
