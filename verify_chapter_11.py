import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.database.connection import get_db
from backend.database.models import KnowledgeBase

def verify_chapter_11():
    print("Проверка наличия Главы 11 в базе знаний...")
    db = next(get_db())
    
    try:
        # Ищем чанки именно 11-й главы
        # query = db.query(KnowledgeBase).filter(KnowledgeBase.extra_metadata["chapter_index"].astext == "11")
        # count = query.count()
        
        # Более гибкий поиск по метаданным через SQL text
        stmt = text("SELECT count(*) FROM knowledge_base WHERE metadata->>'chapter_index' = '11'")
        result = db.execute(stmt).scalar()
        
        print(f"Найдено чанков для Главы 11: {result}")
        
        if result > 0:
            print("Примеры содержимого Главы 11:")
            stmt_samples = text("SELECT content, metadata FROM knowledge_base WHERE metadata->>'chapter_index' = '11' LIMIT 2")
            samples = db.execute(stmt_samples).fetchall()
            for content, metadata in samples:
                print(f"--- Meta: {metadata}")
                print(f"--- Content: {content[:100]}...")
        else:
            # Если по индексу не нашли, попробуем найти по тексту "ГЛАВА 11" или "Глава 11"
            print("Поиск по тексту 'Глава 11' в контенте...")
            stmt_search = text("SELECT count(*) FROM knowledge_base WHERE content ILIKE '%Глава 11%' OR content ILIKE '%ГЛАВА 11%'")
            text_result = db.execute(stmt_search).scalar()
            print(f"Найдено упоминаний 'Глава 11' в контенте: {text_result}")
            
            if text_result > 0:
                stmt_meta = text("SELECT metadata FROM knowledge_base WHERE content ILIKE '%Глава 11%' OR content ILIKE '%ГЛАВА 11%' LIMIT 5")
                metas = db.execute(stmt_meta).fetchall()
                print("Метаданные чанков с упоминанием Главы 11:")
                for m in metas:
                    print(f"  {m[0]}")

    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    verify_chapter_11()
