
import os
import sys
from sqlalchemy import text
from tqdm import tqdm
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.database.connection import get_db, get_embeddings
from langchain_openai import ChatOpenAI

def generate_deep_passport():
    print("🚀 Генерируем ГЛУБОКИЙ Паспорт книги (Deep Passport)...")
    print("ℹ️  Используем модель GPT-4o и полный контекст глав.")
    
    db = next(get_db())
    # Используем мощную модель для качественного анализа
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    
    try:
        # 1. Получаем список глав
        stmt_chapters = text("SELECT DISTINCT metadata->>'chapter' FROM knowledge_base WHERE metadata->>'chapter' IS NOT NULL")
        chapters = [r[0] for r in db.execute(stmt_chapters).fetchall()]
        
        # Сортировка глав (учитываем цифры)
        chapters.sort(key=lambda x: int(x) if x.isdigit() else 0)
        
        print(f"Найдено глав: {len(chapters)}")
        
        chapter_summaries = []
        
        for ch in tqdm(chapters, desc="Глубокий анализ глав"):
            # Берем ВСЕ чанки каждой главы без лимитов
            stmt_content = text("SELECT content FROM knowledge_base WHERE metadata->>'chapter' = :ch ORDER BY (metadata->>'chunk_index')::int")
            chunks = [r[0] for r in db.execute(stmt_content, {"ch": ch}).fetchall()]
            content = "\n".join(chunks)
            
            if content:
                # Продвинутый промпт для глубокого саммари
                prompt = (
                    "Проанализируй полный текст этой главы книги.\n"
                    "Напиши ПОДРОБНЫЙ синопсис (3-5 предложений).\n"
                    "Обязательно включи:\n"
                    "- Основные события и повороты сюжета\n"
                    "- Развитие ключевых персонажей\n"
                    "- Важные детали лора/мира\n\n"
                    f"ТЕКСТ ГЛАВЫ:\n{content}\n\n" # <-- Полный текст, без срезов [:3000]
                    "РЕЗУЛЬТАТ (на русском):"
                )
                
                summary = llm.invoke(prompt).content.strip()
                chapter_summaries.append(f"### Глава {ch}\n{summary}\n")
            else:
                chapter_summaries.append(f"### Глава {ch}\n(Текст не найден)\n")

        # 2. Формируем финальный паспорт (Markdown формат)
        full_passport = "# ПАСПОРТ КНИГИ: Утро (Deep Edition)\n\n## Подробное содержание по главам:\n\n"
        full_passport += "\n".join(chapter_summaries)
        
        # 3. Обновляем в базе
        print("💾 Сохранение Deep-паспорта в базу знаний...")
        
        # Удаляем старый паспорт любой версии
        db.execute(text("DELETE FROM knowledge_base WHERE metadata->>'type' = 'passport'"))
        
        # Генерируем эмбеддинг для паспорта (хотя искать по нему целиком редко нужно, но для порядка)
        embeddings_model = get_embeddings()
        # Для эмбеддинга лучше взять краткую выжимку, но здесь возьмем начало, так как вектор паспорта редко используется для similarity search
        passport_embedding = embeddings_model.embed_query(full_passport[:8000]) 
        
        import uuid
        stmt_insert = text("""
            INSERT INTO knowledge_base (id, content, metadata, embedding) 
            VALUES (:id, :content, :metadata, :embedding)
        """)
        
        db.execute(stmt_insert, {
            "id": str(uuid.uuid4()),
            "content": full_passport,
            "metadata": '{"type": "passport", "source": "deep_analysis_gpt4o"}',
            "embedding": passport_embedding
        })
        db.commit()
        
        print("✅ Глубокий Паспорт успешно создан и сохранен!")
        print("Теперь RAG будет знать мельчайшие детали сюжета при маршрутизации.")

    except Exception as e:
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    generate_deep_passport()
