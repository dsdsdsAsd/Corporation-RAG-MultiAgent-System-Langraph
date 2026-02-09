
import os
import sys
import concurrent.futures
from sqlalchemy import text
from tqdm import tqdm
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.database.connection import get_db, get_embeddings
from langchain_openai import ChatOpenAI

# Setup shared resources
db_session_factory = get_db
# Note: We need separate DB sessions for threads usually, but for read-only distinct selects it might be okay, 
# best practice is new session per thread.

def process_chapter(chapter_id):
    """
    Function to process a single chapter in a separate thread.
    """
    try:
        # Create new DB session for this thread to avoid contention
        gen = get_db()
        db = next(gen)
        
        # Instantiate LLM per thread (thread-safe usually, but safer here)
        llm = ChatOpenAI(model="gpt-4o", temperature=0)
        
        stmt_content = text("SELECT content FROM knowledge_base WHERE metadata->>'chapter' = :ch ORDER BY (metadata->>'chunk_index')::int")
        chunks = [r[0] for r in db.execute(stmt_content, {"ch": chapter_id}).fetchall()]
        content = "\n".join(chunks)
        
        result_text = ""
        if content:
            prompt = (
                f"Проанализируй полный текст главы {chapter_id}.\n"
                "Напиши ПОДРОБНЫЙ синопсис (3-5 предложений).\n"
                "Обязательно включи:\n"
                "- Основные события\n"
                "- Развитие персонажей\n"
                "- Важные детали\n\n"
                f"ТЕКСТ ГЛАВЫ:\n{content}\n\n"
                "РЕЗУЛЬТАТ (на русском):"
            )
            summary = llm.invoke(prompt).content.strip()
            result_text = f"### Глава {chapter_id}\n{summary}\n"
        else:
            result_text = f"### Глава {chapter_id}\n(Текст не найден)\n"
            
        return (int(chapter_id) if chapter_id.isdigit() else 999, result_text)
        
    except Exception as e:
        return (int(chapter_id) if chapter_id.isdigit() else 999, f"### Глава {chapter_id}\n[Ошибка генерации: {e}]\n")

def generate_deep_passport_fast():
    print("🚀 Генерируем ГЛУБОКИЙ Паспорт (High-Speed Parallel Mode)...")
    
    # 1. Get List of Chapters
    db = next(get_db())
    stmt_chapters = text("SELECT DISTINCT metadata->>'chapter' FROM knowledge_base WHERE metadata->>'chapter' IS NOT NULL")
    chapters = [r[0] for r in db.execute(stmt_chapters).fetchall()]
    
    # Filter out None/Empty
    chapters = [c for c in chapters if c]
    print(f"Найдено глав: {len(chapters)}. Запускаем параллельную обработку...")
    
    results = []
    
    # Parallel Execution (20 workers)
    with concurrent.futures.ThreadPoolExecutor(max_workers=20) as executor:
        futures = {executor.submit(process_chapter, ch): ch for ch in chapters}
        
        for future in tqdm(concurrent.futures.as_completed(futures), total=len(chapters), desc="Параллельная генерация"):
            res = future.result()
            results.append(res)
            
    # Sort results by chapter index
    results.sort(key=lambda x: x[0])
    
    # Assemble Passport
    full_passport = "# ПАСПОРТ КНИГИ: Утро (Deep Edition / Fast Gen)\n\n## Подробное содержание по главам:\n\n"
    full_passport += "\n".join([r[1] for r in results])
    
    # Save to DB
    print("💾 Сохранение в базу данных...")
    db.execute(text("DELETE FROM knowledge_base WHERE metadata->>'type' = 'passport'"))
    
    from backend.database.connection import get_embeddings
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
        "metadata": '{"type": "passport", "source": "deep_analysis_fast"}',
        "embedding": passport_embedding
    })
    db.commit()
    
    print("✅ ГОТОВО! Паспорт обновлен за секунды.")

if __name__ == "__main__":
    generate_deep_passport_fast()
