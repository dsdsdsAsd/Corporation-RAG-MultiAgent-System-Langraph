
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

# Force use of port 5432
db_url = "postgresql://postgres.xzgpcjexjapbydblzhbk:Azirot79!Azirot79@aws-1-eu-west-1.pooler.supabase.com:5432/postgres"

print(f"Connecting to DB on port 5432...")

try:
    engine = create_engine(db_url)
    with engine.connect() as conn:
        print("Connected!")
        
        # Test Vector Search
        print("\n--- Testing Raw SQL Vector Search on Port 5432 ---")
        dummy_vector = [0.0] * 1536
        dummy_vector[0] = 1.0
        vector_str = str(dummy_vector)
        
        sql_query = text(f"""
            SELECT id, content, 1 - (embedding <=> '{vector_str}') as similarity
            FROM knowledge_base
            ORDER BY embedding <=> '{vector_str}'
            LIMIT 3;
        """)
        
        result = conn.execute(sql_query)
        rows = result.fetchall()
        print(f"SQL Search found {len(rows)} rows.")
        for row in rows:
            print(f" - ID: {row[0]}, Similarity: {row[2]}, Content: {row[1][:50]}...")

except Exception as e:
    print(f"❌ Connection failed: {e}")
