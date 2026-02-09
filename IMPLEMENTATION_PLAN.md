# План Реализации: Agentic RAG System

Создание многопользовательской системы для общения с документами на основе LangGraph, FastAPI и OpenAI с интеллектуальной маршрутизацией запросов.

## 🎯 Детальный Технический Стек

### Core Framework & Language
- **Python**: 3.10+ (async/await поддержка)
- **FastAPI**: 0.115.6 - современный async веб-фреймворк
- **Uvicorn**: 0.34.0 - ASGI сервер с поддержкой WebSockets и SSE

### LangChain & LangGraph Ecosystem
- **langchain**: 0.3.13 - базовый фреймворк
- **langchain-core**: 0.3.28 - core компоненты
- **langchain-openai**: 0.2.14 - интеграция с OpenAI
- **langchain-community**: 0.3.13 - community компоненты (Supabase, PostgreSQL)
- **langgraph**: 0.2.59 - граф для агентской логики

### LLM & Embeddings
- **OpenAI API**:
  - **LLM модель**: `gpt-4o-mini` (быстрая и дешевая)
  - **Embedding модель**: `text-embedding-3-small` (1536 размерность)
- **openai**: 1.59.5 - официальный SDK
- **tiktoken**: 0.8.0 - подсчет токенов

### Database & Vector Store
- **PostgreSQL** (через Supabase):
  - **Долгосрочная память**: история чатов, пользователи
  - **Векторное хранилище**: pgvector для embeddings
- **supabase**: 2.11.0 - Python клиент
- **pgvector**: 0.3.6 - расширение для векторного поиска
- **psycopg2-binary**: 2.9.10 - PostgreSQL адаптер
- **sqlalchemy**: 2.0.36 - ORM
- **alembic**: 1.14.0 - миграции БД (опционально)

### Document Processing
- **pypdf**: 5.1.0 - обработка PDF
- **python-docx**: 1.1.2 - обработка DOCX
- **unstructured**: 0.16.14 - универсальный парсер документов

### Utilities & Validation
- **pydantic**: 2.10.4 - валидация данных
- **pydantic-settings**: 2.7.0 - управление настройками
- **python-dotenv**: 1.0.1 - загрузка .env файлов
- **loguru**: 0.7.3 - продвинутое логирование

### API & Streaming
- **sse-starlette**: 2.2.1 - Server-Sent Events для стриминга
- **python-multipart**: 0.0.20 - загрузка файлов

### Frontend
- **Vanilla JavaScript** - без фреймворков
- **EventSource API** - для SSE стриминга
- **Fetch API** - для HTTP запросов
- **HTML5 + CSS3** - современный UI

---

## Текущее Состояние

**Что уже есть:**
- ✅ Структура проекта и директории
- ✅ [requirements.txt](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/requirements.txt) с необходимыми зависимостями
- ✅ [.env.example](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/.env.example) с шаблоном конфигурации
- ✅ [database/init_db.sql](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/database/init_db.sql) - SQL схема для БД
- ✅ [README.md](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/README.md) с описанием архитектуры
- ✅ [backend/config/settings.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/config/settings.py) - конфигурация
- ✅ [backend/config/prompts.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/config/prompts.py) - промпты

**Что нужно реализовать:**
- ❌ Остальной backend код
- ❌ Frontend для веб-чата

## Архитектура Системы

### LangGraph Граф (Агентская Маршрутизация)

```mermaid
graph TD
    A[Входящее сообщение] --> B[Router Node]
    B -->|RAG нужен| C[RAG Node]
    B -->|Творческая задача| D[Generator Node]
    B -->|Простой ответ| D
    C --> E[Retrieval из Supabase]
    E --> D
    D --> F[Финальный ответ]
    
    G[PostgreSQL Memory] -.->|История чата| B
    G -.->|Сохранение| F
```

**Ключевые узлы графа:**
1. **Router Node** - Анализирует запрос и решает, нужен ли RAG
2. **RAG Node** - Выполняет векторный поиск в Supabase
3. **Generator Node** - Генерирует финальный ответ с учетом контекста

## Предлагаемые Изменения

### Backend Components

#### [NEW] [settings.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/config/settings.py)
Конфигурация приложения с использованием Pydantic Settings для валидации переменных окружения.

#### [NEW] [prompts.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/config/prompts.py)
Системные промпты для:
- Маршрутизатора (определение намерения пользователя)
- Генератора ответов (финальный ответ с учетом контекста)

---

#### [NEW] [connection.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/database/connection.py)
Подключение к PostgreSQL и Supabase, инициализация клиентов.

#### [NEW] [models.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/database/models.py)
SQLAlchemy модели для таблиц `users`, `user_chats`, `knowledge_base`.

#### [NEW] [repositories.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/database/repositories.py)
Репозитории для работы с БД:
- `UserRepository` - управление пользователями
- `ChatRepository` - работа с историей чатов
- `KnowledgeRepository` - управление документами

---

#### [NEW] [state.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/graph/state.py)
Определение `GraphState` - состояние LangGraph графа с сообщениями и метаданными.

#### [NEW] [nodes.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/graph/nodes.py)
Узлы графа:
- `router_node` - маршрутизация запросов
- `rag_node` - поиск в векторной БД
- `generator_node` - генерация финального ответа

#### [NEW] [graph.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/graph/graph.py)
Сборка LangGraph графа с узлами и условными переходами.

---

#### [NEW] [rag_retriever.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/tools/rag_retriever.py)
Инструмент для векторного поиска в Supabase с использованием pgvector.

#### [NEW] [intent_classifier.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/tools/intent_classifier.py)
Классификатор намерений для маршрутизатора (определяет: RAG / Creative / Direct).

---

#### [NEW] [chunking.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/utils/chunking.py)
Утилиты для разбивки документов на чанки с использованием `RecursiveCharacterTextSplitter`.

#### [NEW] [document_loader.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/utils/document_loader.py)
Загрузка и обработка документов (PDF, TXT, DOCX).

#### [NEW] [logger.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/utils/logger.py)
Настройка логирования с использованием `loguru`.

---

#### [NEW] [main.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/api/main.py)
FastAPI приложение с endpoints:
- `POST /api/auth/login` - авторизация
- `POST /api/chat/stream` - стриминг ответов (SSE)
- `POST /api/knowledge/upload` - загрузка документов
- `GET /api/chat/history` - история чата

#### [NEW] [schemas.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/api/schemas.py)
Pydantic схемы для валидации запросов и ответов.

#### [NEW] [dependencies.py](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/backend/api/dependencies.py)
FastAPI зависимости для аутентификации и получения текущего пользователя.

---

### Frontend

#### [NEW] [index.html](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/frontend/index.html)
Веб-интерфейс чата с поддержкой SSE для стриминга ответов.

#### [NEW] [style.css](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/frontend/style.css)
Стили для чата (современный дизайн с темной темой).

#### [NEW] [script.js](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/frontend/script.js)
JavaScript логика:
- Отправка сообщений
- Обработка SSE стрима
- Управление историей чата

---

### Конфигурация

#### [NEW] [.env](file:///C:/Users/10/Desktop/RAG%20LANGCHAIN/.env)
Реальный файл с переменными окружения (создается из `.env.example`).

## План Реализации

### Фаза 1: Backend Core (Приоритет 1)
1. **Config** - `settings.py`, `prompts.py`
2. **Database** - `connection.py`, `models.py`, `repositories.py`
3. **Utils** - `logger.py`, `chunking.py`, `document_loader.py`

### Фаза 2: LangGraph Integration (Приоритет 1)
4. **Tools** - `rag_retriever.py`, `intent_classifier.py`
5. **Graph** - `state.py`, `nodes.py`, `graph.py`

### Фаза 3: API Layer (Приоритет 1)
6. **API** - `schemas.py`, `dependencies.py`, `main.py`

### Фаза 4: Frontend (Приоритет 2)
7. **Frontend** - `index.html`, `style.css`, `script.js`

### Фаза 5: Testing & Optimization (Приоритет 3)
8. Тестирование всех компонентов
9. Оптимизация промптов и параметров

## Ключевые Технические Решения

### 1. Маршрутизация (Router Node)
**Промпт маршрутизатора** будет анализировать:
- Тип вопроса (фактический / творческий / общение)
- Контекст из истории чата
- Необходимость обращения к базе знаний

**Возможные решения:**
- `knowledge_base_search` - вопросы по документам
- `creative_writing` - творческие задачи
- `direct_response` - простое общение

### 2. Векторный Поиск (RAG Node)
- Использование Supabase pgvector с индексом `ivfflat`
- Поиск top-k релевантных чанков (k=3-5)
- Cosine similarity для ранжирования

### 3. Память (PostgreSQL)
- История чатов хранится в `user_chats`
- Каждый пользователь имеет свой `thread_id`
- Загрузка последних N сообщений для контекста

### 4. Streaming (SSE)
- FastAPI SSE для постепенной отдачи ответа
- Улучшенный UX - пользователь видит ответ по мере генерации

## Verification Plan

### Automated Tests

#### 1. Unit Tests
```bash
# Создать файл backend/tests/test_tools.py
pytest backend/tests/test_tools.py -v
```
Тесты для:
- `rag_retriever.py` - проверка векторного поиска
- `intent_classifier.py` - проверка классификации намерений
- `chunking.py` - проверка разбивки текста

#### 2. Integration Tests
```bash
# Создать файл backend/tests/test_graph.py
pytest backend/tests/test_graph.py -v
```
Тесты для:
- Полного прохода через LangGraph граф
- Различных сценариев маршрутизации

### Manual Verification

#### 1. Запуск сервера
```bash
cd "C:\Users\10\Desktop\RAG LANGCHAIN\backend"
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

#### 2. Проверка веб-интерфейса
- Открыть `http://localhost:8000` в браузере
- Проверить авторизацию
- Отправить тестовые сообщения разных типов:
  - **RAG вопрос**: "О чем говорится в главе 5?"
  - **Творческий запрос**: "Перепиши эту главу проще"
  - **Простое общение**: "Привет, как дела?"

#### 3. Проверка стриминга
- Убедиться, что ответы появляются постепенно (SSE работает)

#### 4. Проверка базы данных
```bash
# Подключиться к Supabase SQL Editor
# Проверить наличие записей в таблицах:
SELECT * FROM users LIMIT 5;
SELECT * FROM user_chats ORDER BY created_at DESC LIMIT 10;
SELECT * FROM knowledge_base LIMIT 5;
```

#### 5. Загрузка документов
- Загрузить тестовый PDF через `/api/knowledge/upload`
- Проверить, что документ разбился на чанки
- Задать вопрос по содержимому документа
- Убедиться, что система находит релевантную информацию

### Performance Tests

#### 1. Latency
- Измерить время ответа для разных типов запросов
- Цель: < 2 секунды для RAG запросов

#### 2. Concurrent Users
- Протестировать с несколькими пользователями одновременно
- Убедиться, что истории чатов не смешиваются

## Риски и Ограничения

> [!WARNING]
> **Зависимость от внешних сервисов**
> 
> Система критически зависит от:
> - OpenAI API (для LLM и embeddings)
> - Supabase (для векторной БД)
> 
> Необходимо предусмотреть обработку ошибок и retry логику.

> [!IMPORTANT]
> **Стоимость API вызовов**
> 
> При активном использовании стоимость OpenAI API может быть значительной. Рекомендуется:
> - Использовать `gpt-4o-mini` вместо `gpt-4o` для снижения затрат
> - Кэшировать частые запросы
> - Ограничить размер контекста

## Следующие Шаги

После утверждения плана:
1. Создать `.env` файл с реальными ключами
2. Реализовать Фазу 1 (Backend Core)
3. Реализовать Фазу 2 (LangGraph Integration)
4. Реализовать Фазу 3 (API Layer)
5. Реализовать Фазу 4 (Frontend)
6. Провести тестирование
