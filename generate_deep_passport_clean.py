
import os
import sys
import time
from sqlalchemy import text
from tqdm import tqdm
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.database.connection import get_db, get_embeddings
from langchain_openai import ChatOpenAI

def generate_deep_passport_clean():
    print("🧹 ЗАПУСК: Чистая генерация Deep Passport (Sequential Mode)...")
    db = next(get_db())
    llm = ChatOpenAI(model="gpt-4o", temperature=0)
    
    # 1. Get Chapters
    stmt_chapters = text("SELECT DISTINCT metadata->>'chapter' FROM knowledge_base WHERE metadata->>'chapter' IS NOT NULL")
    chapters = [r[0] for r in db.execute(stmt_chapters).fetchall()]
    # Sort nicely
    chapters.sort(key=lambda x: int(x) if x.isdigit() else 999)
    # Remove empty
    chapters = [c for c in chapters if c]
    
    print(f"📖 Главы для обработки: {len(chapters)}")
    
    chapter_summaries = []
    
    for ch in tqdm(chapters, desc="Последовательная генерация"):
        try:
            # Fetch content
            stmt_content = text("SELECT content FROM knowledge_base WHERE metadata->>'chapter' = :ch ORDER BY (metadata->>'chunk_index')::int")
            chunks = [r[0] for r in db.execute(stmt_content, {"ch": ch}).fetchall()]
            content = "\n".join(chunks)
            
            if content:
                prompt = (
                    f"Проанализируй текст главы {ch}.\n"
                    "Напиши ПОДРОБНЫЙ синопсис (3-5 предложений).\n"
                    "Включи: события, персонажей, детали.\n\n"
                    f"ТЕКСТ:\n{content}\n\n"
                    "РЕЗУЛЬТАТ (русский):"
                )
                summary = llm.invoke(prompt).content.strip()
                chapter_summaries.append(f"### Глава {ch}\n{summary}\n")
            else:
                chapter_summaries.append(f"### Глава {ch}\n(Нет текста)\n")
                
            # Polite delay to allow API buffer to clear (avoid 429 even in sequential if chapters are tiny)
            time.sleep(0.5)
            
        except Exception as e:
            print(f"⚠️ Ошибка на главе {ch}: {e}")
            chapter_summaries.append(f"### Глава {ch}\n[Ошибка: {e}]\n")

    # 2. Assemble
    full_passport = "# ПАСПОРТ КНИГИ: Утро (Clean Deep Edition)\n\n## Подробное содержание по главам:\n\n"
    full_passport += "\n".join(chapter_summaries)
    
    # 3. Save
    print("💾 Сохранение в базу (перезапись)...")
    db.execute(text("DELETE FROM knowledge_base WHERE metadata->>'type' = 'passport'"))
    
    import uuid
    embeddings_model = get_embeddings()
    passport_embedding = embeddings_model.embed_query(full_passport[:8000])
    
    stmt_insert = text("""
        INSERT INTO knowledge_base (id, content, metadata, embedding) 
        VALUES (:id, :content, :metadata, :embedding)
    """)
    
    db.execute(stmt_insert, {
        "id": str(uuid.uuid4()),
        "content": full_passport,
        "metadata": '{"type": "passport", "source": "deep_clean_sequential"}',
        "embedding": passport_embedding
    })
    db.commit()
    print("✅ УСПЕХ: Паспорт пересоздан начисто!")

if __name__ == "__main__":
    generate_deep_passport_clean()
