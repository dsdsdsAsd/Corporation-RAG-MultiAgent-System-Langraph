import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.database.connection import get_db

def print_chapter_11():
    db = next(get_db())
    try:
        stmt = text("SELECT content FROM knowledge_base WHERE metadata->>'chapter' = '11' ORDER BY (metadata->>'chunk_index')::int LIMIT 2")
        results = db.execute(stmt).fetchall()
        for i, row in enumerate(results):
            print(f"--- Chunk {i} ---")
            print(row[0])
            print("-" * 20)
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    print_chapter_11()
