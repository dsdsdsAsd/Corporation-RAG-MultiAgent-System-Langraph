"""
FastAPI приложение для Agentic RAG системы.
Endpoints: auth, chat (SSE streaming), knowledge base upload, history.
"""

from fastapi import FastAPI, Depends, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from langchain_core.messages import HumanMessage
from pathlib import Path
import uuid
import json
from typing import AsyncGenerator

from backend.config.settings import settings
from backend.database.connection import get_db, get_vector_store
from backend.database.repositories import UserRepository, ChatRepository, KnowledgeRepository
from backend.database.models import User
from backend.api.schemas import (
    LoginRequest, LoginResponse, ChatRequest, ChatHistoryResponse,
    UploadResponse, KnowledgeBaseStats, ErrorResponse, ChatMessage
)
from backend.api.dependencies import get_current_user, get_compiled_graph
from backend.graph.state import create_initial_state
from backend.utils.logger import logger
from backend.utils.document_loader import load_document, is_supported_format
from backend.utils.chunking import chunk_document

# Создаем FastAPI приложение
app = FastAPI(
    title="Agentic RAG System",
    description="Многопользовательская система для общения с документами",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Монтируем статические файлы (frontend)
frontend_path = Path(__file__).parent.parent.parent / "frontend"
if frontend_path.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_path)), name="static")
    logger.info(f"Mounted frontend at /static from {frontend_path}")


# === Root Endpoint ===

@app.get("/")
async def root():
    """Главная страница - редирект на frontend"""
    from fastapi.responses import FileResponse
    
    index_path = frontend_path / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    else:
        return {"message": "Agentic RAG API", "docs": "/docs"}


# === Auth Endpoints ===

@app.post("/api/auth/login", response_model=LoginResponse)
async def login(
    request: LoginRequest,
    db: Session = Depends(get_db)
):
    """
    Авторизация пользователя (простая session-based).
    Если пользователь существует, возвращает существующий токен.
    Если нет, создает нового пользователя.
    """
    logger.info(f"Login attempt: {request.username}")
    
    user_repo = UserRepository(db)
    
    # Проверяем, существует ли пользователь
    user = user_repo.get_by_username(request.username)
    
    if user:
        logger.info(f"Existing user: {user.username}")
    else:
        # Создаем нового пользователя
        user = user_repo.create(request.username)
        logger.info(f"Created new user: {user.username}")
    
    return LoginResponse(
        user_id=str(user.id),
        username=user.username,
        session_token=user.session_token
    )


# === Chat Endpoints ===

@app.post("/api/chat/stream")
async def chat_stream(
    request: ChatRequest,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Отправить сообщение и получить ответ через SSE streaming.
    """
    logger.info(f"Chat request from {user.username}: {request.message[:50]}...")
    
    # Генерируем thread_id если не указан
    thread_id = request.thread_id or str(uuid.uuid4())
    
    # Сохраняем сообщение пользователя
    chat_repo = ChatRepository(db)
    chat_repo.add_message(
        user_id=str(user.id),
        thread_id=thread_id,
        role="user",
        content=request.message
    )
    
    # Создаем генератор для SSE
    async def generate() -> AsyncGenerator[str, None]:
        try:
            # Получаем граф
            graph = get_compiled_graph()
            
            # Загружаем историю чата
            history = chat_repo.get_history(str(user.id), thread_id, limit=10)
            messages = []
            for msg in history:
                if msg.role == "user":
                    messages.append(HumanMessage(content=msg.content))
                # AIMessage добавим позже
            
            # Добавляем текущее сообщение
            messages.append(HumanMessage(content=request.message))
            
            # Создаем начальное состояние
            initial_state = create_initial_state(
                user_id=str(user.id),
                thread_id=thread_id,
                messages=messages
            )
            
            # Конфигурация для checkpointer
            config = {
                "configurable": {
                    "thread_id": thread_id
                }
            }
            
            # Запускаем граф
            logger.info("Invoking graph...")
            final_state = graph.invoke(initial_state, config)
            
            # Получаем ответ
            answer_messages = final_state.get("messages", [])
            if answer_messages:
                last_message = answer_messages[-1]
                answer = last_message.content if hasattr(last_message, 'content') else str(last_message)
            else:
                answer = "Извините, не удалось сгенерировать ответ."
            
            # Отправляем источники (если есть)
            sources = final_state.get("sources", [])
            if sources:
                sources_data = json.dumps({
                    "type": "sources",
                    "sources": sources
                })
                yield f"data: {sources_data}\n\n"
            
            # Отправляем ответ по токенам (имитация streaming)
            # В реальности здесь нужно использовать streaming LLM
            words = answer.split()
            for i, word in enumerate(words):
                token_data = json.dumps({
                    "type": "token",
                    "content": word + " "
                })
                yield f"data: {token_data}\n\n"
            
            # Отправляем сигнал завершения
            done_data = json.dumps({
                "type": "done",
                "metadata": {
                    "intent": final_state.get("intent"),
                    "sources_count": len(sources)
                }
            })
            yield f"data: {done_data}\n\n"
            
            # Сохраняем ответ в БД
            chat_repo.add_message(
                user_id=str(user.id),
                thread_id=thread_id,
                role="assistant",
                content=answer,
                metadata={
                    "intent": final_state.get("intent"),
                    "sources": sources
                }
            )
            
            logger.info("Chat response completed")
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            error_data = json.dumps({
                "type": "error",
                "content": str(e)
            })
            yield f"data: {error_data}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
        }
    )


@app.get("/api/chat/threads")
async def get_user_threads(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Получить все треды пользователя, отсортированные по дате"""
    chat_repo = ChatRepository(db)
    threads = chat_repo.get_all_threads(str(user.id))
    return {"threads": threads}


@app.get("/api/chat/history", response_model=ChatHistoryResponse)
async def get_chat_history(
    thread_id: str,
    limit: int = 50,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Получить историю чата"""
    logger.info(f"Get history: user={user.username}, thread={thread_id}")
    
    chat_repo = ChatRepository(db)
    history = chat_repo.get_history(str(user.id), thread_id, limit)
    
    messages = [
        ChatMessage(
            role=msg.role,
            content=msg.content,
            created_at=msg.created_at,
            metadata=msg.extra_metadata
        )
        for msg in history
    ]
    
    return ChatHistoryResponse(
        messages=messages,
        total=len(messages),
        thread_id=thread_id
    )


# === Knowledge Base Endpoints ===

@app.post("/api/knowledge/upload", response_model=UploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Загрузить документ в базу знаний"""
    logger.info(f"Upload document: {file.filename} by {user.username}")
    
    # Проверка формата
    if not is_supported_format(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file format. Supported: PDF, DOCX, TXT"
        )
    
    # Сохраняем файл
    upload_dir = Path("data/documents")
    upload_dir.mkdir(parents=True, exist_ok=True)
    
    file_path = upload_dir / file.filename
    
    with open(file_path, "wb") as f:
        content = await file.read()
        f.write(content)
    
    logger.info(f"File saved: {file_path}")
    
    try:
        # Загружаем и парсим документ
        text, file_type = load_document(file_path)
        
        # Разбиваем на чанки
        chunks = chunk_document(text, file.filename)
        
        # Сохраняем в векторную БД (параллельными батчами для скорости)
        import asyncio
        from functools import partial
        
        vector_store = get_vector_store()
        
        batch_size = 50
        texts = [chunk["content"] for chunk in chunks]
        metadatas = [chunk["metadata"] for chunk in chunks]
        
        tasks = []
        loop = asyncio.get_event_loop()
        
        for i in range(0, len(texts), batch_size):
            batch_texts = texts[i:i + batch_size]
            batch_metadatas = metadatas[i:i + batch_size]
            # Используем to_thread (Python 3.9+) или run_in_executor для параллельности
            tasks.append(asyncio.to_thread(vector_store.add_texts, batch_texts, batch_metadatas))
            logger.info(f"Scheduled batch {i//batch_size + 1}/{(len(texts)-1)//batch_size + 1}")
        
        # Выполняем все батчи параллельно
        await asyncio.gather(*tasks)
        
        logger.info(f"Successfully added {len(chunks)} chunks to vector store total (via parallel processing)")
        
        return UploadResponse(
            filename=file.filename,
            chunks_count=len(chunks),
            message=f"Document uploaded successfully: {len(chunks)} chunks created and indexed"
        )
        
    except Exception as e:
        logger.error(f"Upload error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/knowledge/stats", response_model=KnowledgeBaseStats)
async def get_knowledge_stats(
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Получить статистику базы знаний"""
    knowledge_repo = KnowledgeRepository(db)
    
    total_chunks = knowledge_repo.count_chunks()
    sources = knowledge_repo.get_sources_list()
    
    documents = []
    for source in sources:
        chunks = knowledge_repo.get_by_source(source)
        documents.append({
            "source": source,
            "chunks_count": len(chunks),
            "created_at": chunks[0].created_at if chunks else None
        })
    
    return KnowledgeBaseStats(
        total_chunks=total_chunks,
        total_documents=len(documents),
        documents=documents
    )


# === Health Check ===

@app.get("/health")
async def health_check():
    """Проверка здоровья приложения"""
    return {
        "status": "healthy",
        "environment": settings.environment,
        "llm_model": settings.llm_model
    }


# Запуск приложения
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "backend.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.environment == "development"
    )
