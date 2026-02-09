
import os
import json
from sqlalchemy import text
from dotenv import load_dotenv
import sys

# Добавляем корневую папку в путь
sys.path.append(os.getcwd())

from backend.database.connection import get_db

def extract():
    load_dotenv()
    db = next(get_db())
    audit = {}
    
    print("Extracting Chapter 27 chunks...")
    stmt_27 = text("SELECT id, content, metadata->>'chunk_index' as idx FROM knowledge_base WHERE metadata->>'chapter' = '27' ORDER BY (metadata->>'chunk_index')::int")
    results = db.execute(stmt_27).fetchall()
    audit['chapter_27_raw_chunks'] = [{'id': str(r.id), 'index': r.idx, 'content': r.content} for r in results]
    
    print(f"Total chunks found for Ch 27: {len(results)}")
    
    with open('RAG_RAW_CONTEXT_AUDIT.json', 'w', encoding='utf-8') as f:
        json.dump(audit, f, ensure_ascii=False, indent=2)
    print("DONE: Saved to RAG_RAW_CONTEXT_AUDIT.json")

if __name__ == "__main__":
    extract()
