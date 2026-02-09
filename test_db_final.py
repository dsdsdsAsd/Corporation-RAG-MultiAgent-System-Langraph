
import os
from sqlalchemy import create_engine, text

# ЭТАЛОННАЯ СТРОКА ОТ ПОЛЬЗОВАТЕЛЯ
url = "postgresql://postgres.xzgpcjexjapbydblzhbk:Azirot79!Azirot79@aws-1-eu-west-1.pooler.supabase.com:6543/postgres"

print(f"Testing the user provided URL: {url.replace('Azirot79!Azirot79', '***')}")

try:
    engine = create_engine(url)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT 1"))
        print(f"✅ SUCCESS! Connection established.")
except Exception as e:
    print(f"❌ FAILED: {e}")
