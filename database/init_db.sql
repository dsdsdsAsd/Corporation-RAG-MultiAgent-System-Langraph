-- Включаем расширение pgvector для работы с векторами
CREATE EXTENSION IF NOT EXISTS vector;

-- Таблица 1: База знаний (векторная БД для документов)
CREATE TABLE IF NOT EXISTS knowledge_base (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    content TEXT NOT NULL,
    embedding VECTOR(1536),  -- OpenAI text-embedding-3-small создает векторы размерности 1536
    metadata JSONB,          -- Метаданные: {"source": "book.pdf", "page": 42, "chunk_index": 5}
    created_at TIMESTAMP DEFAULT NOW()
);

-- Индекс для быстрого векторного поиска (cosine similarity)
CREATE INDEX IF NOT EXISTS knowledge_base_embedding_idx 
ON knowledge_base USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Таблица 2: История чатов пользователей
CREATE TABLE IF NOT EXISTS user_chats (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id VARCHAR(255) NOT NULL,
    thread_id VARCHAR(255) NOT NULL,  -- session_id для LangGraph
    role VARCHAR(50) NOT NULL,        -- 'user' или 'assistant'
    content TEXT NOT NULL,
    metadata JSONB,                   -- Дополнительные данные (источники, токены и т.д.)
    created_at TIMESTAMP DEFAULT NOW()
);

-- Индексы для быстрого поиска истории
CREATE INDEX IF NOT EXISTS user_chats_user_thread_idx 
ON user_chats(user_id, thread_id, created_at DESC);

CREATE INDEX IF NOT EXISTS user_chats_created_at_idx 
ON user_chats(created_at DESC);

-- Таблица 3: Пользователи (простая авторизация)
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(255) UNIQUE NOT NULL,
    session_token VARCHAR(255) UNIQUE,
    created_at TIMESTAMP DEFAULT NOW(),
    last_active TIMESTAMP DEFAULT NOW()
);

-- Индекс для быстрого поиска по токену
CREATE INDEX IF NOT EXISTS users_session_token_idx 
ON users(session_token);

-- Комментарии для документации
COMMENT ON TABLE knowledge_base IS 'Векторная база знаний для RAG (документы, книги)';
COMMENT ON TABLE user_chats IS 'История диалогов пользователей';
COMMENT ON TABLE users IS 'Пользователи системы с session-based авторизацией';
