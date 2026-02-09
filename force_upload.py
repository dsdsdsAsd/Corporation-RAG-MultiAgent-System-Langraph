
import os
import requests
from backend.config.settings import settings

# Тестовая загрузка файла
file_path = r"C:\Users\10\Desktop\RAG LANGCHAIN\backend\книга\Утро ч.1 в.1.docx"
url = f"http://localhost:8000/api/knowledge/upload"

# Получаем токен из .env (имитируем авторизацию)
# На самом деле нам нужен токен существующего пользователя.
# Но так как мы в скрипте, можем дернуть напрямую или создать временного.

def test_upload():
    if not os.path.exists(file_path):
        print(f"❌ File not found: {file_path}")
        return

    # Нам нужно имя пользователя для логина
    username = "Tester"
    login_url = "http://localhost:8000/api/auth/login"
    
    try:
        print(f"--- Logging in as {username} ---")
        login_res = requests.post(login_url, json={"username": username})
        token = login_res.json()["session_token"]
        print(f"✅ Logged in. Token: {token[:10]}...")

        print(f"--- Uploading {file_path} ---")
        with open(file_path, "rb") as f:
            files = {"file": (os.path.basename(file_path), f, "application/vnd.openxmlformats-officedocument.wordprocessingml.document")}
            headers = {"Authorization": f"Bearer {token}"}
            response = requests.post(url, files=files, headers=headers)
            
        if response.status_code == 200:
            print(f"✅ SUCCESS: {response.json()}")
        else:
            print(f"❌ FAILED: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    test_upload()
