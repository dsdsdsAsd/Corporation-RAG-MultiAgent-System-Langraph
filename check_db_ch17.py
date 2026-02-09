
import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.database.connection import get_db

def check_chapters():
    db = next(get_db())
    # Ищем чанки для глав 17 и 20
    query = text("""
        SELECT content, id 
        FROM knowledge_base 
        WHERE content ILIKE '%Глава 20%' 
           OR content ILIKE '%ГЛАВА 20%'
           OR content ILIKE '%Глава 17%'
           OR content ILIKE '%ГЛАВА 17%'
    """)
    results = db.execute(query).fetchall()
    
    print(f"Found {len(results)} chunks mentioning targeted chapters")
    for content, id in results:
        print(f"--- Chunk {id} ---")
        print(content[:300] + "...")

if __name__ == "__main__":
    check_chapters()
