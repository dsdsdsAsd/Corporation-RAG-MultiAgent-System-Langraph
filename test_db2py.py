
import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

# Пробуем вариант для Ирландии (eu-west-1)
variations = [
    # 1. Транзакционный пулер через Ирландию
    "postgresql://postgres.xzgpcjexjapbydblzhbk:Azirot79!Azirot79@aws-0-eu-west-1.pooler.supabase.com:6543/postgres",
    # 2. Прямое подключение
    "postgresql://postgres:Azirot79!Azirot79@db.xzgpcjexjapbydblzhbk.supabase.co:5432/postgres"
]

for i, url in enumerate(variations):
    print(f"\n--- Testing variation {i+1} ---")
    print(f"URL: {url}")
    try:
        engine = create_engine(url)
        with engine.connect() as conn:
            result = conn.execute(text("SELECT 1"))
            print(f"✅ Success! Result: {result.fetchone()}")
            break
    except Exception as e:
        print(f"❌ Error: {e}")
