"""
Pydantic схемы для валидации запросов и ответов API.
"""

from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
from datetime import datetime


# === Auth Schemas ===

class LoginRequest(BaseModel):
    """Запрос на авторизацию"""
    username: str = Field(..., min_length=3, max_length=50, description="Имя пользователя")


class LoginResponse(BaseModel):
    """Ответ на авторизацию"""
    user_id: str
    username: str
    session_token: str
    message: str = "Login successful"


# === Chat Schemas ===

class ChatRequest(BaseModel):
    """Запрос на отправку сообщения"""
    message: str = Field(..., min_length=1, description="Сообщение пользователя")
    thread_id: Optional[str] = Field(None, description="ID треда (если не указан, создается новый)")


class ChatMessage(BaseModel):
    """Сообщение в чате"""
    role: str = Field(..., description="Роль: user или assistant")
    content: str = Field(..., description="Содержимое сообщения")
    created_at: datetime
    metadata: Optional[Dict[str, Any]] = None


class ChatHistoryResponse(BaseModel):
    """Ответ с историей чата"""
    messages: List[ChatMessage]
    total: int
    thread_id: str


# === Knowledge Base Schemas ===

class UploadResponse(BaseModel):
    """Ответ на загрузку документа"""
    status: str = "success"
    filename: str
    chunks_count: int
    message: str


class DocumentInfo(BaseModel):
    """Информация о документе"""
    source: str
    chunks_count: int
    created_at: Optional[datetime] = None


class KnowledgeBaseStats(BaseModel):
    """Статистика базы знаний"""
    total_chunks: int
    total_documents: int
    documents: List[DocumentInfo]


# === Error Schemas ===

class ErrorResponse(BaseModel):
    """Ответ с ошибкой"""
    error: str
    detail: Optional[str] = None
    status_code: int


# === SSE Schemas ===

class StreamChunk(BaseModel):
    """Чанк для SSE стриминга"""
    type: str = Field(..., description="Тип: token, sources, done, error")
    content: Optional[str] = None
    sources: Optional[List[Dict[str, Any]]] = None
    metadata: Optional[Dict[str, Any]] = None
