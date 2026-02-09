
import requests
import os
from dotenv import load_dotenv

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

print(f"Checking project at: {url}")

try:
    # Пробуем сделать запрос к API, чтобы увидеть заголовки или ошибки
    response = requests.get(f"{url}/rest/v1/", headers={"apikey": key})
    print(f"Status Code: {response.status_code}")
    print("Headers:")
    for k, v in response.headers.items():
        print(f"  {k}: {v}")
    
    if response.status_code == 200:
        print("✅ Project API is reachable!")
    else:
        print(f"❌ Project API returned {response.status_code}")
        print(f"Response: {response.text}")
except Exception as e:
    print(f"❌ Error connecting to API: {e}")
