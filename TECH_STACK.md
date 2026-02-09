# 📋 Детальный Технический План - RAG LANGCHAIN

## 🔧 Полный Технологический Стек

### 1. Backend Framework
```
FastAPI 0.115.6
├── Async/await нативная поддержка
├── Автоматическая валидация через Pydantic
├── Встроенная документация (Swagger/OpenAPI)
├── Высокая производительность (на уровне NodeJS/Go)
└── SSE (Server-Sent Events) для стриминга
```

**Почему FastAPI?**
- Async поддержка из коробки (критично для LLM стриминга)
- Pydantic валидация (безопасность + типизация)
- Автодокументация API
- Лучшая производительность среди Python фреймворков

### 2. LangChain & LangGraph
```
LangGraph 0.2.59 (главный компонент)
├── Граф с узлами (Router → RAG → Generator)
├── Условные переходы (conditional edges)
├── Управление состоянием (State)
└── Память и чекпоинты

LangChain 0.3.13
├── langchain-core 0.3.28 - базовые абстракции
├── langchain-openai 0.2.14 - OpenAI интеграция
└── langchain-community 0.3.13 - Supabase, PostgreSQL
```

**Архитектура LangGraph:**
```python
# Граф будет выглядеть так:
StateGraph
├── router_node (определяет намерение)
├── rag_node (векторный поиск)
├── generator_node (финальный ответ)
└── conditional_edges (маршрутизация)
```

### 3. LLM & Embeddings (OpenAI)
```
OpenAI API (openai 1.59.5)
├── LLM: gpt-4o-mini
│   ├── Стоимость: $0.150/1M input, $0.600/1M output
│   ├── Контекст: 128K токенов
│   ├── Скорость: ~100 tokens/sec
│   └── Качество: отличное для RAG
│
└── Embeddings: text-embedding-3-small
    ├── Размерность: 1536
    ├── Стоимость: $0.020/1M токенов
    └── Качество: топ для русского языка
```

**Почему gpt-4o-mini?**
- В 10 раз дешевле gpt-4o
- Достаточно умная для RAG задач
- Быстрая генерация (важно для UX)

**Альтернативы (если захотите поменять):**
- DeepSeek V3 (дешевле, но нужен свой хостинг)
- Claude 3.5 Sonnet (дороже, но умнее)
- Llama 3.3 70B (бесплатно, но нужен GPU)

### 4. База Данных

#### PostgreSQL (через Supabase)
```
Supabase PostgreSQL 15+
├── pgvector 0.3.6 (векторное расширение)
├── Таблицы:
│   ├── users (пользователи)
│   ├── user_chats (история диалогов)
│   └── knowledge_base (векторная БД)
│
└── Индексы:
    ├── ivfflat для векторного поиска
    └── B-tree для обычных запросов
```

**Схема таблиц:**
```sql
-- 1. Векторная БД для документов
knowledge_base:
  - id: UUID
  - content: TEXT (чанк текста)
  - embedding: VECTOR(1536) (вектор от OpenAI)
  - metadata: JSONB (source, page, chunk_index)
  - created_at: TIMESTAMP

-- 2. История чатов
user_chats:
  - id: UUID
  - user_id: VARCHAR(255)
  - thread_id: VARCHAR(255) (session для LangGraph)
  - role: VARCHAR(50) ('user' или 'assistant')
  - content: TEXT
  - metadata: JSONB
  - created_at: TIMESTAMP

-- 3. Пользователи
users:
  - id: UUID
  - username: VARCHAR(255)
  - session_token: VARCHAR(255)
  - created_at: TIMESTAMP
  - last_active: TIMESTAMP
```

**Почему Supabase?**
- Managed PostgreSQL (не нужно настраивать)
- pgvector из коробки
- Бесплатный tier (500MB БД, 2GB transfer)
- REST API + Python SDK

### 5. Document Processing
```
Обработка документов:
├── pypdf 5.1.0 (PDF файлы)
├── python-docx 1.1.2 (Word документы)
├── unstructured 0.16.14 (универсальный парсер)
└── tiktoken 0.8.0 (подсчет токенов)

Chunking стратегия:
├── RecursiveCharacterTextSplitter
├── chunk_size: 1000 токенов
├── chunk_overlap: 200 токенов
└── separators: ["\n\n", "\n", ". ", " "]
```

### 6. API & Streaming
```
FastAPI Endpoints:
├── POST /api/auth/login
│   └── Простая авторизация (username → session_token)
│
├── POST /api/chat/stream (SSE)
│   ├── Принимает: {message, user_id, thread_id}
│   ├── Возвращает: SSE stream с токенами
│   └── Content-Type: text/event-stream
│
├── POST /api/knowledge/upload
│   ├── Принимает: multipart/form-data (файл)
│   ├── Обрабатывает: chunking + embeddings
│   └── Сохраняет: в knowledge_base
│
└── GET /api/chat/history
    └── Возвращает: последние N сообщений
```

**SSE Streaming:**
```javascript
// Frontend будет использовать EventSource
const eventSource = new EventSource('/api/chat/stream');
eventSource.onmessage = (event) => {
  // Получаем токены по мере генерации
  appendToken(event.data);
};
```

### 7. Frontend (Vanilla JS)
```
Технологии:
├── HTML5 (семантическая разметка)
├── CSS3 (flexbox, grid, animations)
├── Vanilla JavaScript (без фреймворков)
├── EventSource API (SSE)
└── Fetch API (HTTP запросы)

Фичи:
├── Markdown рендеринг (marked.js)
├── Syntax highlighting (highlight.js)
├── Автоскролл при новых сообщениях
├── Индикатор печатания
└── Темная тема
```

---

## 🏗️ Архитектура LangGraph Графа

### Детальная Схема Узлов

```mermaid
graph TB
    Start([Входящее сообщение]) --> LoadHistory[Загрузка истории из PostgreSQL]
    LoadHistory --> Router[Router Node<br/>Классификация намерения]
    
    Router -->|knowledge_base_search| RAG[RAG Node]
    Router -->|creative_writing| Generator[Generator Node]
    Router -->|direct_response| Generator
    
    RAG --> VectorSearch[Supabase Vector Search<br/>top_k=3, similarity>0.7]
    VectorSearch --> AddContext[Добавление контекста в State]
    AddContext --> Generator
    
    Generator --> Stream[Streaming ответа через SSE]
    Stream --> SaveHistory[Сохранение в PostgreSQL]
    SaveHistory --> End([Ответ пользователю])
    
    style Router fill:#ff9800
    style RAG fill:#2196f3
    style Generator fill:#4caf50
    style VectorSearch fill:#9c27b0
```

### Детали Каждого Узла

#### 1. Router Node (Маршрутизатор)
```python
Вход:
  - messages: List[BaseMessage] (история чата)
  - user_id: str
  - thread_id: str

Логика:
  1. Берет последнее сообщение пользователя
  2. Берет последние 5 сообщений для контекста
  3. Вызывает LLM с ROUTER_SYSTEM_PROMPT
  4. Получает решение: "knowledge_base_search" | "creative_writing" | "direct_response"

Выход:
  - next_node: str (куда идти дальше)
  - reasoning: str (опционально, для дебага)
```

**Промпт маршрутизатора:**
- Анализирует тип вопроса
- Определяет, нужен ли RAG
- Возвращает одно из трех значений

#### 2. RAG Node (Векторный Поиск)
```python
Вход:
  - messages: List[BaseMessage]
  - user_id: str

Логика:
  1. Берет последний вопрос пользователя
  2. Создает embedding через OpenAI
  3. Ищет в Supabase (cosine similarity)
  4. Фильтрует по threshold (>0.7)
  5. Берет top_k=3 результата
  6. Форматирует контекст

Выход:
  - context: str (найденные чанки)
  - sources: List[dict] (метаданные источников)
```

**Формат контекста:**
```
Найденная информация из документов:

[Источник 1: book.pdf, стр. 42]
<текст чанка 1>

[Источник 2: book.pdf, стр. 43]
<текст чанка 2>
```

#### 3. Generator Node (Генератор Ответа)
```python
Вход:
  - messages: List[BaseMessage]
  - context: str (если был RAG)
  - user_id: str

Логика:
  1. Формирует финальный промпт:
     - GENERATOR_SYSTEM_PROMPT
     - История чата
     - Контекст (если есть)
     - Последний вопрос
  2. Вызывает LLM в streaming режиме
  3. Отдает токены через SSE

Выход:
  - response: str (финальный ответ)
  - tokens_used: int
```

---

## 📁 Структура Файлов (Что Будем Создавать)

```
backend/
├── config/
│   ├── __init__.py
│   ├── settings.py ✅ (СОЗДАН)
│   │   └── Pydantic Settings с валидацией .env
│   └── prompts.py ✅ (СОЗДАН)
│       └── Все системные промпты
│
├── database/
│   ├── __init__.py
│   ├── connection.py
│   │   ├── get_supabase_client()
│   │   ├── get_postgres_engine()
│   │   └── get_vector_store()
│   ├── models.py
│   │   ├── User (SQLAlchemy)
│   │   ├── UserChat (SQLAlchemy)
│   │   └── KnowledgeBase (SQLAlchemy)
│   └── repositories.py
│       ├── UserRepository
│       ├── ChatRepository
│       └── KnowledgeRepository
│
├── graph/
│   ├── __init__.py
│   ├── state.py
│   │   └── GraphState (TypedDict)
│   ├── nodes.py
│   │   ├── router_node()
│   │   ├── rag_node()
│   │   └── generator_node()
│   └── graph.py
│       └── create_graph() → CompiledGraph
│
├── tools/
│   ├── __init__.py
│   ├── rag_retriever.py
│   │   └── RAGRetriever (векторный поиск)
│   └── intent_classifier.py
│       └── IntentClassifier (классификация)
│
├── utils/
│   ├── __init__.py
│   ├── logger.py
│   │   └── setup_logger()
│   ├── chunking.py
│   │   └── chunk_document()
│   └── document_loader.py
│       ├── load_pdf()
│       ├── load_docx()
│       └── load_txt()
│
└── api/
    ├── __init__.py
    ├── main.py
    │   └── FastAPI app + routes
    ├── schemas.py
    │   ├── LoginRequest
    │   ├── ChatRequest
    │   ├── UploadResponse
    │   └── ChatHistoryResponse
    └── dependencies.py
        ├── get_current_user()
        └── get_graph()

frontend/
├── index.html
│   └── Главная страница с чатом
├── style.css
│   └── Стили (темная тема, анимации)
└── script.js
    ├── sendMessage()
    ├── handleSSE()
    └── renderMessage()
```

---

## 🔄 Flow Диаграмма Работы Системы

### Сценарий 1: RAG Вопрос
```
Пользователь: "О чем говорится в главе 5?"
    ↓
1. POST /api/chat/stream
    ↓
2. Загрузка истории из PostgreSQL (последние 10 сообщений)
    ↓
3. Router Node → "knowledge_base_search"
    ↓
4. RAG Node:
   - Создание embedding для вопроса
   - Поиск в Supabase (cosine similarity)
   - Находит 3 релевантных чанка
    ↓
5. Generator Node:
   - Промпт: GENERATOR_SYSTEM_PROMPT + контекст + вопрос
   - LLM генерирует ответ (streaming)
    ↓
6. SSE Stream → Frontend (токены появляются постепенно)
    ↓
7. Сохранение в PostgreSQL (user_chats)
```

### Сценарий 2: Творческая Задача
```
Пользователь: "Перепиши эту главу проще"
    ↓
1. POST /api/chat/stream
    ↓
2. Загрузка истории
    ↓
3. Router Node → "creative_writing"
    ↓
4. Generator Node (без RAG):
   - Промпт: GENERATOR_SYSTEM_PROMPT + история + запрос
   - LLM генерирует ответ
    ↓
5. SSE Stream → Frontend
    ↓
6. Сохранение в PostgreSQL
```

### Сценарий 3: Загрузка Документа
```
Пользователь: Загружает book.pdf
    ↓
1. POST /api/knowledge/upload (multipart/form-data)
    ↓
2. Сохранение файла в data/documents/
    ↓
3. Парсинг PDF (pypdf)
    ↓
4. Chunking (RecursiveCharacterTextSplitter):
   - chunk_size=1000
   - chunk_overlap=200
   - Получаем ~50 чанков
    ↓
5. Создание embeddings (OpenAI):
   - Batch запросы (до 100 чанков за раз)
    ↓
6. Сохранение в Supabase:
   - INSERT INTO knowledge_base (content, embedding, metadata)
    ↓
7. Ответ: {status: "success", chunks_count: 50}
```

---

## ⚙️ Конфигурация (.env)

```bash
# OpenAI
OPENAI_API_KEY=sk-...

# Supabase
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJ...

# PostgreSQL (тот же Supabase)
POSTGRES_DB_URL=postgresql://postgres:password@db.xxx.supabase.co:5432/postgres

# Настройки приложения
ENVIRONMENT=development
LOG_LEVEL=INFO

# Модели
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
TEMPERATURE=0.7
MAX_TOKENS=2000

# Chunking
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# RAG
TOP_K_RESULTS=3
SIMILARITY_THRESHOLD=0.7
```

---

## 🎯 Ключевые Решения

### 1. Почему LangGraph, а не обычный LangChain?
- **Гибкость**: можем менять логику маршрутизации
- **Прозрачность**: видим, какой узел сработал
- **Масштабируемость**: легко добавить новые узлы (например, web search)
- **Память**: встроенная поддержка чекпоинтов

### 2. Почему Supabase, а не чистый PostgreSQL?
- **Managed**: не нужно настраивать сервер
- **pgvector**: из коробки
- **Бесплатный tier**: для разработки
- **REST API**: можно использовать напрямую из JS

### 3. Почему SSE, а не WebSockets?
- **Проще**: однонаправленный поток (сервер → клиент)
- **HTTP**: работает через любые прокси
- **Автореконнект**: браузер сам переподключается
- **Достаточно**: для стриминга LLM ответов

### 4. Почему Vanilla JS, а не React?
- **Простота**: нет сборки, бандлинга
- **Скорость**: мгновенная загрузка
- **Обучение**: легче понять логику
- **Достаточно**: для простого чата

---

## 📊 Ожидаемая Производительность

### Latency (время ответа)
- **Direct response**: ~1-2 сек
- **RAG query**: ~2-4 сек
  - Embedding: ~200ms
  - Vector search: ~100ms
  - LLM generation: ~1-3 сек (зависит от длины)
- **Creative task**: ~2-5 сек

### Throughput
- **Concurrent users**: 10-50 (на бесплатном Supabase)
- **Requests/sec**: ~5-10 (ограничено OpenAI rate limits)

### Costs (при активном использовании)
- **OpenAI**: ~$5-20/месяц (1000 запросов)
- **Supabase**: $0 (free tier) или $25/месяц (pro)

---

## ✅ Что Проверить Перед Началом

1. **OpenAI API ключ** - есть ли баланс?
2. **Supabase проект** - создан ли?
3. **PostgreSQL доступ** - работает ли connection string?
4. **Python 3.10+** - установлен ли?
5. **requirements.txt** - все ли библиотеки актуальны?

---

## 🚀 Следующие Шаги

После утверждения этого плана:
1. ✅ Создать `.env` файл
2. ✅ Установить зависимости: `pip install -r requirements.txt`
3. ✅ Выполнить `database/init_db.sql` в Supabase
4. 🔄 Реализовать backend (по фазам)
5. 🔄 Создать frontend
6. 🔄 Протестировать
