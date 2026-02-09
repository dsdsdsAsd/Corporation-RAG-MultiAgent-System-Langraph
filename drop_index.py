
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()
db_url = os.getenv("POSTGRES_DB_URL") 
# Use default or from env
if not db_url:
    db_url = "postgresql://postgres.xzgpcjexjapbydblzhbk:Azirot79!Azirot79@aws-1-eu-west-1.pooler.supabase.com:6543/postgres"

print("Connecting to drop index...")
engine = create_engine(db_url)

with engine.connect() as conn:
    # Find index name
    res = conn.execute(text("SELECT indexname FROM pg_indexes WHERE tablename = 'knowledge_base' AND indexdef LIKE '%ivfflat%'"))
    indexes = res.fetchall()
    
    for idx in indexes:
        idx_name = idx[0]
        print(f"Dropping index: {idx_name}")
        conn.execute(text(f"DROP INDEX {idx_name}"))
        print("✅ Index dropped.")
    
    if not indexes:
        print("No IVFFlat index found.")
        
    conn.commit()
