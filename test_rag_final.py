
import os
import sys
import asyncio
from dotenv import load_dotenv

# Настройка путей
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.graph.graph import get_graph

async def test_rag_cycle():
    print(f"\n{'='*50}")
    print(f"🤖 ФИНАЛЬНЫЙ ТЕСТ RAG-ОТВЕТА")
    print(f"{'='*50}\n")
    
    graph = get_graph()
    
    query = "Назови главных героев книги и кратко опиши их роль в сюжете."
    print(f"❓ Вопрос: {query}\n")
    
    from langchain_core.messages import HumanMessage
    
    # Имитируем состояние графа
    initial_state = {
        "messages": [HumanMessage(content=query)],
        "user_id": "test_user_001",
        "thread_id": "test_thread_001",
        "intent": None,
        "context": None,
        "sources": [],
        "metadata": {}
    }
    
    print("⏳ ИИ думает...")
    
    # Конфигурация для чекпоинтера
    config = {"configurable": {"thread_id": "test_thread_001"}}
    
    # Запускаем граф
    async for event in graph.astream(initial_state, config=config):
        for node_name, output in event.items():
            if "messages" in output and node_name == "generator":
                last_msg = output["messages"][-1]
                print(f"\n✅ ОТВЕТ ИИ:\n{last_msg.content}")
            elif "intent" in output:
                print(f"🎯 Намерение: {output['intent']}")
            elif "context" in output and output["context"]:
                print(f"📚 Найдено чанков: {len(output['context'])}")

    print(f"\n{'='*50}")

if __name__ == "__main__":
    asyncio.run(test_rag_cycle())
