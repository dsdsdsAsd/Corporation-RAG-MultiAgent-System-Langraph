# 🚀 Пошаговая Инструкция по Запуску

## Шаг 1: Создание Виртуального Окружения

Откройте PowerShell в папке проекта:

```powershell
cd "C:\Users\10\Desktop\RAG LANGCHAIN"

# Создаем виртуальное окружение
python -m venv venv

# Активируем его
venv\Scripts\activate

# Должно появиться (venv) в начале строки
```

## Шаг 2: Установка Зависимостей

```powershell
# Обновляем pip
python -m pip install --upgrade pip

# Устанавливаем все зависимости из requirements.txt
pip install -r requirements.txt

# Это займет 2-3 минуты
```

**Что установится:**
- FastAPI, Uvicorn (веб-сервер)
- LangChain, LangGraph (AI фреймворк)
- OpenAI SDK (для GPT и embeddings)
- Supabase (для БД)
- И еще ~30 библиотек

---

## Шаг 3: Получение OpenAI API Ключа

### 3.1. Регистрация/Вход

1. Откройте: https://platform.openai.com/
2. Войдите или зарегистрируйтесь
3. Пополните баланс (минимум $5)

### 3.2. Создание API Ключа

1. Перейдите: https://platform.openai.com/api-keys
2. Нажмите **"Create new secret key"**
3. Название: `RAG System`
4. Скопируйте ключ (начинается с `sk-proj-...`)
5. **ВАЖНО**: Сохраните ключ, он больше не покажется!

---

## Шаг 4: Настройка Supabase

### 4.1. Создание Проекта

1. Откройте: https://supabase.com/
2. Войдите через GitHub
3. Нажмите **"New Project"**
4. Заполните:
   - **Name**: `rag-system`
   - **Database Password**: придумайте пароль (сохраните!)
   - **Region**: `Central EU (Frankfurt)` (ближайший к вам)
5. Нажмите **"Create new project"**
6. Ждите 2-3 минуты (проект создается)

### 4.2. Получение Ключей

После создания проекта:

1. Перейдите в **Settings** (шестеренка слева внизу)
2. Откройте **API**
3. Скопируйте:
   - **Project URL** (например: `https://abcdefgh.supabase.co`)
   - **anon public** ключ (длинный JWT токен)

### 4.3. Получение Database URL

1. В **Settings** → **Database**
2. Найдите **Connection string** → **URI**
3. Скопируйте строку (замените `[YOUR-PASSWORD]` на ваш пароль из шага 4.1)

Пример:
```
postgresql://postgres.abcdefgh:ВАШ_ПАРОЛЬ@aws-0-eu-central-1.pooler.supabase.com:6543/postgres
```

---

## Шаг 5: Создание Таблиц в БД

### 5.1. Открыть SQL Editor

1. В Supabase перейдите в **SQL Editor** (слева в меню)
2. Нажмите **"New query"**

### 5.2. Выполнить SQL Скрипт

1. Откройте файл `database/init_db.sql` в VS Code
2. Скопируйте **ВСЁ** содержимое
3. Вставьте в SQL Editor в Supabase
4. Нажмите **"Run"** (или Ctrl+Enter)

**Должно создаться:**
- ✅ Расширение `pgvector`
- ✅ Таблица `knowledge_base` (векторная БД)
- ✅ Таблица `user_chats` (история)
- ✅ Таблица `users` (пользователи)
- ✅ Индексы для быстрого поиска

### 5.3. Проверка

Выполните в SQL Editor:
```sql
SELECT tablename FROM pg_tables WHERE schemaname = 'public';
```

Должны увидеть: `knowledge_base`, `user_chats`, `users`

---

## Шаг 6: Создание .env Файла

### 6.1. Создать Файл

В корне проекта создайте файл `.env`:

```powershell
# В PowerShell
copy .env.example .env
```

Или создайте вручную в VS Code: `C:\Users\10\Desktop\RAG LANGCHAIN\.env`

### 6.2. Заполнить Ключи

Откройте `.env` и замените значения:

```env
# OpenAI API (из шага 3)
OPENAI_API_KEY=sk-proj-ваш-ключ-здесь

# Supabase (из шага 4.2)
SUPABASE_URL=https://abcdefgh.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...

# PostgreSQL (из шага 4.3)
POSTGRES_DB_URL=postgresql://postgres.abcdefgh:ВАШ_ПАРОЛЬ@aws-0-eu-central-1.pooler.supabase.com:6543/postgres

# Остальное можно оставить как есть
ENVIRONMENT=development
LOG_LEVEL=INFO
LLM_MODEL=gpt-4o-mini
EMBEDDING_MODEL=text-embedding-3-small
TEMPERATURE=0.7
MAX_TOKENS=2000
CHUNK_SIZE=1000
CHUNK_OVERLAP=200
TOP_K_RESULTS=3
SIMILARITY_THRESHOLD=0.7
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=["*"]
```

**ВАЖНО**: Замените только первые 4 строки (OPENAI_API_KEY, SUPABASE_URL, SUPABASE_KEY, POSTGRES_DB_URL)!

---

## Шаг 7: Запуск Сервера

### 7.1. Проверка Окружения

Убедитесь, что виртуальное окружение активно:

```powershell
# Должно быть (venv) в начале строки
# Если нет, активируйте:
venv\Scripts\activate
```

### 7.2. Запуск

```powershell
cd backend
python -m uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

Или проще:

```powershell
python backend/api/main.py
```

### 7.3. Проверка Запуска

Вы должны увидеть:

```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

---

## Шаг 8: Открытие Веб-Интерфейса

1. Откройте браузер
2. Перейдите: **http://localhost:8000**
3. Должна открыться страница входа

---

## 🎯 Первое Использование

### 1. Вход

- Введите любое имя (например, "Иван")
- Нажмите "Войти"

### 2. Загрузка Документа

- Нажмите "📁 Загрузить документ"
- Выберите любой PDF, DOCX или TXT файл
- Нажмите "Загрузить"
- Подождите (обработка займет 10-30 секунд)

### 3. Задайте Вопрос

Примеры:
- "О чем этот документ?"
- "Расскажи подробнее про главу 5"
- "Перепиши это проще"

---

## 🐛 Возможные Проблемы

### Ошибка: "ModuleNotFoundError"

**Решение:**
```powershell
# Убедитесь, что venv активен
venv\Scripts\activate

# Переустановите зависимости
pip install -r requirements.txt
```

### Ошибка: "Invalid API key"

**Решение:**
- Проверьте `.env` файл
- Убедитесь, что `OPENAI_API_KEY` начинается с `sk-`
- Проверьте баланс на https://platform.openai.com/usage

### Ошибка: "Connection to database failed"

**Решение:**
- Проверьте `POSTGRES_DB_URL` в `.env`
- Убедитесь, что заменили `[YOUR-PASSWORD]` на реальный пароль
- Проверьте, что проект Supabase запущен

### Ошибка: "Table does not exist"

**Решение:**
- Выполните `database/init_db.sql` в Supabase SQL Editor
- Проверьте, что таблицы создались (см. Шаг 5.3)

---

## ✅ Готово!

Если все шаги выполнены, система должна работать:
- ✅ Сервер запущен на http://localhost:8000
- ✅ Веб-интерфейс открывается
- ✅ Можно загружать документы
- ✅ Можно задавать вопросы

**Приятного использования!** 🚀
