
import os
import sys
import asyncio
import traceback
from sqlalchemy import text
from dotenv import load_dotenv
from typing import List, Dict, Any

if sys.stdout:
    sys.stdout.reconfigure(encoding='utf-8')

# Add project root to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.utils.document_loader import load_document
from backend.utils.chunking import chunk_document
from backend.database.connection import get_vector_store, get_db

FILE_PATH = r"C:\Users\10\Desktop\RAG LANGCHAIN\backend\книга\Утро ч.1 в.1.docx"
BATCH_SIZE = 40  # Оптимальный размер для параллельной загрузки
CONCURRENCY_LIMIT = 15  # Количество одновременных запросов к Supabase/OpenAI

async def upload_batch(vector_store, texts, metadatas, batch_num, total_batches):
    """Вспомогательная функция для загрузки одного батча"""
    try:
        print(f"   [Пакет {batch_num}/{total_batches}] Отправка...")
        await asyncio.to_thread(vector_store.add_texts, texts, metadatas)
        print(f"   [Пакет {batch_num}/{total_batches}] ✅ Готово")
    except Exception as e:
        print(f"   [Пакет {batch_num}/{total_batches}] ❌ Ошибка: {e}")
        raise e

async def main():
    try:
        print(f"\n{'='*50}")
        print(f"🚀 ULTRA-SPEED INDEXING")
        print(f"{'='*50}\n")

        # 1. Clear DB
        print("🧹 Очистка базы данных...")
        db = next(get_db())
        try:
            db.execute(text("TRUNCATE TABLE knowledge_base"))
            db.commit()
            print("✅ База данных очищена.")
        except Exception as e:
            print(f"⚠️ Ошибка при очистке: {e}")

        # 2. Load Document
        if not os.path.exists(FILE_PATH):
            print(f"❌ Файл не найден: {FILE_PATH}")
            return

        print(f"📂 Загрузка файла: {os.path.basename(FILE_PATH)}")
        text_content, _ = load_document(FILE_PATH)
        print(f"✅ Загружено {len(text_content)} символов.")

        # 3. Chunking
        print("🔪 Разрезание на чанки...")
        chunks = chunk_document(text_content, os.path.basename(FILE_PATH))
        print(f"✅ Создано {len(chunks)} чанков.")

        # 4. Preparing data
        texts = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]
        
        # 5. Parallel Upload with Semaphore
        print(f"\n💾 Параллельная загрузка в {CONCURRENCY_LIMIT} потоков...")
        vector_store = get_vector_store()
        
        # 5a. Create Book Passport (Summary Node)
        print("📑 Создание паспорта книги...")
        # Упрощенная генерация паспорта
        chapters = list(set([c["metadata"].get("chapter") for c in chunks if c["metadata"].get("chapter")]))
        chapters.sort(key=lambda x: int(x) if x.isdigit() else 0)
        
        passport_content = f"ПАСПОРТ КНИГИ: {os.path.basename(FILE_PATH)}\n"
        passport_content += f"Всего чанков: {len(chunks)}\n"
        passport_content += f"Главы: {', '.join(chapters) if chapters else 'не определены'}\n"
        passport_content += f"Первые 500 символов: {text_content[:500]}...\n"
        
        # Сохраняем паспорт как специальный чанк (без эмбеддинга или с нулевым, 
        # но SupabaseVectorStore требует эмбеддинг, поэтому просто добавим как текст)
        # Мы используем metadata->type = 'passport' для summary_node
        await asyncio.to_thread(
            vector_store.add_texts, 
            [passport_content], 
            [{"type": "passport", "source": os.path.basename(FILE_PATH)}]
        )
        print("✅ Паспорт создан.")

        semaphore = asyncio.Semaphore(CONCURRENCY_LIMIT)
        
        async def sem_upload(t, m, i, total):
            async with semaphore:
                await upload_batch(vector_store, t, m, i, total)

        batches = []
        for i in range(0, len(texts), BATCH_SIZE):
            batch_texts = texts[i:i + BATCH_SIZE]
            batch_metadatas = metadatas[i:i + BATCH_SIZE]
            batch_num = i // BATCH_SIZE + 1
            total_batches = (len(texts) - 1) // BATCH_SIZE + 1
            batches.append(sem_upload(batch_texts, batch_metadatas, batch_num, total_batches))

        start_time = asyncio.get_event_loop().time()
        await asyncio.gather(*batches)
        end_time = asyncio.get_event_loop().time()

        print(f"\n✅ УСПЕХ: Все чанки загружены!")
        print(f"⏱️ Время выполнения: {end_time - start_time:.2f} сек.")
        print(f"{'='*50}")

    except Exception:
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
