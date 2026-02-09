
import os
from sqlalchemy import create_engine, text
from dotenv import load_dotenv

load_dotenv()

# Get DB URL
db_url = os.getenv("POSTGRES_DB_URL")
if not db_url:
    # Fallback
    db_url = "postgresql://postgres.xzgpcjexjapbydblzhbk:Azirot79!Azirot79@aws-1-eu-west-1.pooler.supabase.com:6543/postgres"

print(f"Connecting to DB to create 'match_documents' function...")

sql_function = """
CREATE OR REPLACE FUNCTION match_documents (
  query_embedding vector(1536),
  match_threshold float,
  match_count int,
  filter jsonb DEFAULT '{}'
) returns table (
  id uuid,
  content text,
  metadata jsonb,
  embedding vector(1536),
  similarity float
)
language plpgsql
as $$
begin
  return query
  select
    knowledge_base.id,
    knowledge_base.content,
    knowledge_base.metadata,
    knowledge_base.embedding,
    1 - (knowledge_base.embedding <=> query_embedding) as similarity
  from knowledge_base
  where 1 - (knowledge_base.embedding <=> query_embedding) > match_threshold
    AND (filter = '{}'::jsonb OR knowledge_base.metadata @> filter)
  order by knowledge_base.embedding <=> query_embedding
  limit match_count;
end;
$$;
"""

try:
    engine = create_engine(db_url)
    with engine.connect() as conn:
        conn.execute(text(sql_function))
        conn.commit()
        print("✅ Function 'match_documents' created successfully!")
except Exception as e:
    print(f"❌ Error creating function: {e}")
