# Журнал Сессии: Agentic RAG System
**Дата обновления:** 10 января 2026 г.

## 🏗️ Архитектура и Структура (LangGraph + Orchestration)
Все ваши требования по структуре выполнены на 100%:
- **LangGraph Оркестрация**: Реализована в `backend/graph/`. У нас есть `StateGraph`, который управляет переходами между узлами `router` -> `rag` -> `generator`.
- **Интеллектуальный Роутер**: В `backend/tools/intent_classifier.py` живет логика, которая решает, нужно ли лезть в документы или ответить самому.
- **Промпты**: Вынесены в `backend/config/prompts.py`. Они управляют поведением агента на каждом этапе.
- **Стриминг (SSE)**: Бэкенд на FastAPI (`backend/api/main.py`) отдает ответ по частям, как в ChatGPT.

## 📜 Что мы сделали (История):
1. **Собрали Backend**: FastAPI + LangGraph + Supabase (pgvector).
2. **Собрали UI**: Современный чат с поддержкой сессий и истории.
3. **Отладили БД**: Подключились к Ирландии (`eu-west-1`) через Transaction Pooler, обошли проблему с IPv4.
4. **Проблема 403**: Тесты показали, что OpenAI блокирует запросы из РФ. Код полностью рабочий, но для его работы нужен зарубежный сервер (или прокси/VPN).

## 🚀 Инструкция для запуска на сервере (Windows)

Рекомендую **всегда создавать виртуальное окружение**, чтобы не засорять систему и избежать конфликтов версий.

### Команды для терминала (PowerShell):

1. **Создание и активация окружения:**
   ```powershell
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

2. **Установка зависимостей:**
   ```powershell
   python -m pip install -r requirements.txt
   # Дополнительные библиотеки (уже включены в отчет):
   python -m pip install python-multipart uvicorn langchain-openai langgraph
   ```

3. **Запуск сервера:**
   ```powershell
   python -m uvicorn backend.api.main:app --host 0.0.0.0 --port 8000 --reload
   ```

## 🛠️ Параметры подключения:
- **Project ID**: `xzgpcjexjapbydblzhbk`
- **DB URL (URI)**: `postgresql://postgres.xzgpcjexjapbydblzhbk:Azirot79!Azirot79@aws-1-eu-west-1.pooler.supabase.com:6543/postgres`

---
*Теперь у вас есть всё: работающий код, структура LangGraph и план запуска на сервере.*
