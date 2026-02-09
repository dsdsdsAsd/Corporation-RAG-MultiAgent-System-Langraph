import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.database.connection import get_db

def audit_chapters():
    print("Аудит распределения глав в базе знаний...")
    db = next(get_db())
    
    try:
        # Считаем количество чанков для каждой главы
        stmt = text("""
            SELECT 
                metadata->>'chapter' as chapter_num, 
                count(*) as chunk_count
            FROM knowledge_base 
            WHERE metadata->>'chapter' IS NOT NULL
            GROUP BY metadata->>'chapter'
            ORDER BY 
                CASE 
                    WHEN (metadata->>'chapter') ~ '^[0-9]+$' THEN (metadata->>'chapter')::integer 
                    ELSE 999 
                END
        """)
        results = db.execute(stmt).fetchall()
        
        print(f"{'Глава':<10} | {'Кол-во чанков':<15}")
        print("-" * 30)
        for chapter, count in results:
            print(f"{str(chapter):<10} | {count:<15}")

        # Проверим, есть ли чанки БЕЗ главы
        stmt_none = text("SELECT count(*) FROM knowledge_base WHERE metadata->>'chapter' IS NULL AND metadata->>'type' != 'passport'")
        none_count = db.execute(stmt_none).scalar()
        print(f"\nЧанков без указания главы: {none_count}")

    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    audit_chapters()
