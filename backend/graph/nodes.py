"""
Узлы LangGraph графа.
Каждый узел выполняет определенную функцию в агентской RAG системе.
"""

from langchain_core.messages import HumanMessage, AIMessage
from langchain_openai import ChatOpenAI

from backend.graph.state import GraphState
from backend.tools.intent_classifier import get_intent_classifier
from backend.tools.rag_retriever import get_rag_retriever
from backend.config.settings import settings
from backend.config.prompts import GENERATOR_SYSTEM_PROMPT
from backend.utils.logger import logger


def router_node(state: GraphState) -> GraphState:
    """
    Узел маршрутизации: определяет намерение пользователя.
    
    Args:
        state: Текущее состояние графа
        
    Returns:
        GraphState: Обновленное состояние с intent
    """
    logger.info("=== Router Node ===")
    
    # Получаем последнее сообщение пользователя
    messages = state["messages"]
    if not messages:
        logger.warning("No messages in state")
        state["intent"] = "direct_response"
        return state
    
    last_message = messages[-1]
    user_message = last_message.content if hasattr(last_message, 'content') else str(last_message)
    
    # Формируем историю для контекста (последние 5 сообщений)
    chat_history = []
    for msg in messages[-5:]:
        if isinstance(msg, HumanMessage):
            chat_history.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            chat_history.append({"role": "assistant", "content": msg.content})
    
    # Классифицируем намерение
    classifier = get_intent_classifier()
    intent = classifier.classify(user_message, chat_history)
    
    logger.info(f"Intent classified: {intent}")
    
    # Обновляем состояние
    state["intent"] = intent
    
    return state


    return state


def summary_node(state: GraphState) -> GraphState:
    """
    Узел Summary: подгружает "паспорт книги" (глобальный контекст).
    Это позволяет ИИ знать общее содержание книги, список глав и т.д.
    """
    logger.info("=== Summary Node ===")
    
    # Пытаемся получить паспорт книги из метаданных или специального поиска
    # Для начала просто создаем заглушку-запрос к БД для поиска метаданных
    try:
        from backend.database.connection import get_supabase_client
        client = get_supabase_client()
        
        # Ищем чанк с типом 'summary' или 'passport'
        response = client.table("knowledge_base").select("content").filter("metadata->>type", "eq", "passport").execute()
        
        if response.data and len(response.data) > 0:
            state["summary"] = response.data[0]["content"]
            logger.info("Book passport found and loaded into state")
        else:
            # Если паспорта нет, можно попробовать вывести список источников для контекста
            logger.info("No passport found in DB")
            state["summary"] = "Глобальный паспорт книги не найден. Ассистент будет использовать только найденные фрагменты."
            
    except Exception as e:
        logger.error(f"Error in summary_node: {e}")
        state["summary"] = None
        
    return state


def rag_node(state: GraphState) -> GraphState:
    """
    Узел RAG: выполняет векторный поиск в базе знаний.
    
    Args:
        state: Текущее состояние графа
        
    Returns:
        GraphState: Обновленное состояние с context и sources
    """
    logger.info("=== RAG Node ===")
    
    # Получаем последнее сообщение пользователя
    messages = state["messages"]
    last_message = messages[-1]
    query = last_message.content if hasattr(last_message, 'content') else str(last_message)
    
    # Выполняем поиск
    retriever = get_rag_retriever()
    context, sources = retriever.retrieve_and_format(query)
    
    logger.info(f"RAG retrieved {len(sources)} sources")
    if sources:
        logger.info(f"Retrieved sources: {[s.get('chapter') for s in sources]}")
    
    # Если ничего не найдено, добавляем информационное сообщение
    if not context:
        logger.warning("RAG node found no context.")
        context = "Система не нашла релевантной информации в базе знаний по данному запросу."
        sources = []

    # Обновляем состояние
    state["context"] = context
    state["sources"] = sources
    
    return state


def generator_node(state: GraphState) -> GraphState:
    """
    Узел генерации: создает финальный ответ пользователю.
    
    Args:
        state: Текущее состояние графа
        
    Returns:
        GraphState: Обновленное состояние с ответом assistant
    """
    logger.info("=== Generator Node ===")
    
    # --- DEBUG LOGGING ---
    context = state.get("context") or ""
    summary = state.get("summary") or ""
    logger.info(f"Context length: {len(context)} chars")
    logger.info(f"Summary length: {len(summary)} chars")
    if context:
        logger.info(f"Context (first 500 chars): {context[:500]}")
    # --- END DEBUG LOGGING ---

    # Инициализируем LLM
    llm = ChatOpenAI(
        model=settings.llm_model,
        temperature=settings.temperature,
        max_tokens=settings.max_tokens,
        openai_api_key=settings.openai_api_key,
    )
    
    # Формируем промпт
    messages = [{"role": "system", "content": GENERATOR_SYSTEM_PROMPT}]
    
    # Добавляем контекст из RAG (если есть)
    if context:
        context_message = {
            "role": "system",
            "content": f"Контекст из базы знаний:\n\n{context}"
        }
        messages.append(context_message)
    
    # Добавляем "паспорт" книги (глобальный контекст)
    if summary:
        summary_message = {
            "role": "system",
            "content": f"Глобальный контекст книги (паспорт):\n\n{summary}"
        }
        messages.append(summary_message)
    
    # Добавляем историю чата (последние 10 сообщений)
    for msg in state["messages"][-10:]:
        if isinstance(msg, HumanMessage):
            messages.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            messages.append({"role": "assistant", "content": msg.content})
    
    logger.info(f"Final prompt message count: {len(messages)}")
    # Log the system role messages to see context presence
    for m in messages:
        if m["role"] == "system":
            logger.info(f"System message ({len(m['content'])} chars): {m['content'][:200]}...")
    
    # Генерируем ответ (без streaming для простоты, streaming будет в API)
    try:
        logger.info("Invoking LLM...")
        response = llm.invoke(messages)
        answer = response.content
        
        logger.info(f"LLM call successful. Generated answer: {len(answer)} chars")
        
        # Добавляем ответ в messages
        state["messages"].append(AIMessage(content=answer))
        
        if "metadata" not in state:
            state["metadata"] = {}
            
        # Добавляем метаданные
        state["metadata"]["sources"] = state.get("sources", [])
        state["metadata"]["intent"] = state.get("intent")
        
    except Exception as e:
        logger.error(f"Generation error: {e}")
        # Fallback ответ
        error_message = "Извините, произошла ошибка при генерации ответа."
        state["messages"].append(AIMessage(content=error_message))
    
    return state


# Функция для определения следующего узла (conditional edge)
def route_question(state: GraphState) -> str:
    """
    Определить следующий узел на основе intent.
    
    Args:
        state: Текущее состояние графа
        
    Returns:
        str: Название следующего узла
    """
    intent = state.get("intent")
    
    logger.info(f"Routing based on intent: {intent}")
    
    if intent in ["knowledge_base_search", "creative_writing"]:
        # Для поиска по базе И для творческих задач по книге идем в RAG
        return "rag"
    else:
        # Для простых ответов идем сразу к генератору
        return "generator"
