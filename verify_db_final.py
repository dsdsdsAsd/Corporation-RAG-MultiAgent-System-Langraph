
import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.database.connection import get_db

def check_count():
    db = next(get_db())
    result = db.execute(text("SELECT count(*) FROM knowledge_base"))
    count = result.scalar()
    print(f"\n📊 Итого в базе: {count} чанков.")
    
    # Посмотрим пример метаданных первого чанка
    result = db.execute(text("SELECT metadata FROM knowledge_base LIMIT 1"))
    meta = result.scalar()
    print(f"📄 Пример метаданных: {meta}")

if __name__ == "__main__":
    check_count()
