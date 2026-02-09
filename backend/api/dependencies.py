"""
FastAPI dependencies для аутентификации и получения ресурсов.
"""

from fastapi import Header, HTTPException, Depends
from sqlalchemy.orm import Session

from backend.database.connection import get_db
from backend.database.repositories import UserRepository
from backend.database.models import User
from backend.graph.graph import get_graph
from backend.utils.logger import logger


async def get_current_user(
    authorization: str = Header(..., description="Session token"),
    db: Session = Depends(get_db)
) -> User:
    """
    Получить текущего пользователя по session token.
    
    Args:
        authorization: Session token из заголовка Authorization
        db: Сессия БД
        
    Returns:
        User: Текущий пользователь
        
    Raises:
        HTTPException: Если токен невалиден
    """
    # Извлекаем токен (формат: "Bearer <token>")
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Invalid authorization header format. Use: Bearer <token>"
        )
    
    session_token = authorization.replace("Bearer ", "")
    
    # Ищем пользователя
    user_repo = UserRepository(db)
    user = user_repo.get_by_session_token(session_token)
    
    if not user:
        logger.warning(f"Invalid session token: {session_token[:10]}...")
        raise HTTPException(
            status_code=401,
            detail="Invalid session token"
        )
    
    logger.info(f"Authenticated user: {user.username}")
    
    return user


def get_compiled_graph():
    """
    Получить скомпилированный LangGraph граф.
    
    Returns:
        CompiledGraph: Граф
    """
    return get_graph()
