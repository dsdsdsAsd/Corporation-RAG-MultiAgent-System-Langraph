
from backend.database.connection import get_db, get_supabase_client
from sqlalchemy import text

def debug_db_metadata():
    db = next(get_db())
    # Берем один чанк, где точно должна быть глава (например, в начале)
    query = text("SELECT metadata, content FROM knowledge_base LIMIT 5")
    results = db.execute(query).fetchall()
    
    print("--- Database Metadata Debug ---")
    for metadata, content in results:
        print(f"Content start: {content[:50]}...")
        print(f"Metadata type: {type(metadata)}")
        print(f"Metadata keys: {metadata.keys() if hasattr(metadata, 'keys') else 'No keys'}")
        print(f"Metadata content: {metadata}")
        print("-" * 20)

if __name__ == "__main__":
    debug_db_metadata()
