import os
import sys
from sqlalchemy import text
from tqdm import tqdm
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.database.connection import get_db, get_embeddings
from langchain_openai import ChatOpenAI

def generate_turbo_passport():
    print("🚀 Генерируем реальный Паспорт книги (с саммари всех глав)...")
    db = next(get_db())
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    
    try:
        # 1. Получаем список глав
        stmt_chapters = text("SELECT DISTINCT metadata->>'chapter' FROM knowledge_base WHERE metadata->>'chapter' IS NOT NULL")
        chapters = [r[0] for r in db.execute(stmt_chapters).fetchall()]
        chapters.sort(key=lambda x: int(x) if x.isdigit() else 0)
        
        print(f"Найдено глав: {len(chapters)}")
        
        chapter_summaries = []
        
        for ch in tqdm(chapters, desc="Саммаризация глав"):
            # Берем ВСЕ чанки каждой главы для полноценного саммари
            stmt_content = text("SELECT content FROM knowledge_base WHERE metadata->>'chapter' = :ch ORDER BY (metadata->>'chunk_index')::int")
            chunks = [r[0] for r in db.execute(stmt_content, {"ch": ch}).fetchall()]
            content = "\n".join(chunks)
            
            if content:
                prompt = f"Напиши ОДНО короткое предложение, описывающее суть этой главы книги:\n\n{content[:3000]}\n\nРезультат (на русском):"
                summary = llm.invoke(prompt).content.strip()
                chapter_summaries.append(f"{ch}. {summary}")
            else:
                chapter_summaries.append(f"{ch}. (Текст не найден)")

        # 2. Формируем финальный паспорт
        full_passport = "ПАСПОРТ КНИГИ: Утро\n\nКраткое содержание глав:\n"
        full_passport += "\n".join(chapter_summaries)
        
        # 3. Обновляем в базе
        print("💾 Сохранение паспорта в базу знаний...")
        # Удаляем старый паспорт
        db.execute(text("DELETE FROM knowledge_base WHERE metadata->>'type' = 'passport'"))
        
        # Вставляем новый
        from backend.database.models import KnowledgeBase
        import uuid
        
        embeddings_model = get_embeddings()
        passport_embedding = embeddings_model.embed_query(full_passport)
        
        new_passport = KnowledgeBase(
            id=uuid.uuid4(),
            content=full_passport,
            extra_metadata={"type": "passport", "source": "generated_passport"},
            # embedding = passport_embedding ( SQLAlchemy модель KnowledgeBase не имеет поля embedding для прямого доступа)
        )
        # Мы используем Supabase RPC или прямой SQL для вставки с эмбеддингом
        stmt_insert = text("""
            INSERT INTO knowledge_base (id, content, metadata, embedding) 
            VALUES (:id, :content, :metadata, :embedding)
        """)
        db.execute(stmt_insert, {
            "id": str(uuid.uuid4()),
            "content": full_passport,
            "metadata": '{"type": "passport", "source": "generated_passport"}',
            "embedding": passport_embedding
        })
        db.commit()
        
        print("✅ Паспорт успешно обновлен! Теперь ИИ знает реальное содержание каждой главы.")

    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    generate_turbo_passport()
