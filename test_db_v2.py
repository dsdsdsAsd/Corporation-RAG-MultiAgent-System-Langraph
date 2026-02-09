
import os
from sqlalchemy import create_engine, text

password = "Azirot79!Azirot79"
project_id = "xzgpcjexjapbydblzhbk"

hosts = [
    f"aws-0-eu-west-1.pooler.supabase.com",
    f"aws-0-eu-central-1.pooler.supabase.com",
    f"db.{project_id}.supabase.co"
]

usernames = [
    f"postgres.{project_id}",
    "postgres"
]

ports = [6543, 5432]

for host in hosts:
    for user in usernames:
        for port in ports:
            url = f"postgresql://{user}:{password}@{host}:{port}/postgres"
            print(f"Testing: {url.replace(password, '***')}")
            try:
                engine = create_engine(url, connect_args={'connect_timeout': 5})
                with engine.connect() as conn:
                    result = conn.execute(text("SELECT 1"))
                    print(f"✅ SUCCESS!")
                    exit(0)
            except Exception as e:
                print(f"❌ Failed: {str(e)[:100]}")
