
import os
import sys
import asyncio
import concurrent.futures
import traceback
from sqlalchemy import text
from dotenv import load_dotenv

if sys.stdout:
    sys.stdout.reconfigure(encoding='utf-8')

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.utils.document_loader import load_document
from backend.utils.chunking import chunk_document
from backend.database.connection import get_vector_store, get_db

file_path = r"C:\Users\10\Desktop\RAG LANGCHAIN\backend\книга\Утро ч.1 в.1.docx"

async def upload_batch(vector_store, texts, metadatas, batch_id, total):
    loop = asyncio.get_event_loop()
    # Use thread pool since add_texts is synchronous
    with concurrent.futures.ThreadPoolExecutor() as pool:
        try:
            await loop.run_in_executor(pool, vector_store.add_texts, texts, metadatas)
            print(f"   ✅ Пакет {batch_id}/{total} загружен.")
        except Exception as e:
            print(f"   ⚠️ Ошибка в пакете {batch_id}: {str(e)[:100]}...")
            # Simple retry
            await asyncio.sleep(2)
            await loop.run_in_executor(pool, vector_store.add_texts, texts, metadatas)
            print(f"   ✅ Пакет {batch_id}/{total} загружен (со второй попытки).")

async def main_async():
    try:
        print(f"\n{'='*50}")
        print(f"🚀 СКОРОСТНАЯ АСИНХРОННАЯ ИНДЕКСАЦИЯ")
        print(f"{'='*50}\n")

        # 1. Clear DB
        print("🧹 Очистка базы данных...")
        db = next(get_db())
        db.execute(text("TRUNCATE TABLE knowledge_base"))
        db.commit()
        print("✅ База данных очищена.")

        # 2. Load
        text_content, file_type = load_document(file_path)
        print(f"📂 Файл загружен ({len(text_content)} симв).")

        # 3. Chunk
        chunks = chunk_document(text_content, os.path.basename(file_path))
        print(f"🔪 Создано {len(chunks)} чанков.")

        # 4. Async Index
        print(f"\n💾 Параллельная загрузка в Supabase...")
        vector_store = get_vector_store()
        
        texts = [chunk["content"] for chunk in chunks]
        metadatas = [chunk["metadata"] for chunk in chunks]
        
        batch_size = 25
        total_batches = (len(texts) - 1) // batch_size + 1
        
        tasks = []
        for i in range(0, len(texts), batch_size):
            batch_id = (i // batch_size) + 1
            coro = upload_batch(vector_store, texts[i:i+batch_size], metadatas[i:i+batch_size], batch_id, total_batches)
            tasks.append(coro)
        
        # Parallel execution with concurrency control
        concurrency_limit = 2 # Slightly lower to be safer with 429/timeouts
        print(f"   (Лимит параллельности: {concurrency_limit})")
        
        for i in range(0, len(tasks), concurrency_limit):
            batch_tasks = tasks[i:i+concurrency_limit]
            await asyncio.gather(*batch_tasks)
            
        print(f"\n✅ УСПЕХ: Все {len(chunks)} чанков загружены!")

        print(f"{'='*50}")

    except Exception as e:
        print(f"\n❌ ОШИБКА:")
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main_async())
