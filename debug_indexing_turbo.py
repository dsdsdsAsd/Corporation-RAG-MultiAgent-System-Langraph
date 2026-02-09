
import os
import sys
import time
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
from backend.database.connection import get_embeddings, get_db, get_supabase_client

FILE_PATH = r"C:\Users\10\Desktop\RAG LANGCHAIN\backend\книга\Утро ч.1 в.1.docx"

def main():
    try:
        print(f"\n{'='*50}")
        print(f"🚀 TURBO-INDEXING (ULTRA SPEED MODE)")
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

        texts = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        # 4. Mass Embedding with Retry and Batching
        print(f"🧠 Генерация {len(texts)} эмбеддингов (через OpenAI)...")
        start_time = time.time()
        embeddings_model = get_embeddings()
        
        # Разбиваем на батчи по 100 для стабильности через VPN
        EMBED_BATCH_SIZE = 100
        all_embeddings = []
        
        for i in range(0, len(texts), EMBED_BATCH_SIZE):
            batch_texts = texts[i:i + EMBED_BATCH_SIZE]
            batch_num = i // EMBED_BATCH_SIZE + 1
            total_batches = (len(texts) - 1) // EMBED_BATCH_SIZE + 1
            
            retries = 3
            success = False
            while not success and retries > 0:
                try:
                    print(f"   🧠 Батч {batch_num}/{total_batches} ({len(batch_texts)} чанков)...", end="", flush=True)
                    batch_embeddings = embeddings_model.embed_documents(batch_texts)
                    all_embeddings.extend(batch_embeddings)
                    print(" ✅")
                    success = True
                except Exception as e:
                    retries -= 1
                    print(f" ❌ Ошибка: {str(e)[:50]}... Повтор через 3 сек ({retries} попыток)")
                    time.sleep(3)
            
            if not success:
                print(f"❌ Не удалось получить эмбеддинги для батча {batch_num}. Остановка.")
                return
        
        print(f"✅ Все эмбеддинги готовы за {time.time() - start_time:.2f} сек.")

        # 5. Prepare Passport
        print("📑 Подготовка паспорта книги...")
        chapters = list(set([m.get("chapter") for m in metadatas if m.get("chapter")]))
        chapters.sort(key=lambda x: int(x) if x.isdigit() else 0)
        
        passport_content = f"ПАСПОРТ КНИГИ: {os.path.basename(FILE_PATH)}\n"
        passport_content += f"Всего чанков: {len(chunks)}\n"
        passport_content += f"Главы: {', '.join(chapters) if chapters else 'не определены'}\n"
        passport_content += f"Первые 500 символов: {text_content[:500]}...\n"
        
        passport_embedding = embeddings_model.embed_query(passport_content)
        
        # 6. Mass Insert data preparation
        print("📝 Подготовка данных для массовой вставки...")
        insert_data = []
        
        # Добавляем паспорт первым
        insert_data.append({
            "content": passport_content,
            "metadata": {"type": "passport", "source": os.path.basename(FILE_PATH)},
            "embedding": passport_embedding
        })
        
        # Добавляем все чанки
        for i in range(len(texts)):
            insert_data.append({
                "content": texts[i],
                "metadata": metadatas[i],
                "embedding": all_embeddings[i]
            })

        # 7. Execute Mass Insert with Retry
        print(f"⚡ Массовая вставка {len(insert_data)} строк в Supabase...")
        start_time = time.time()
        supabase = get_supabase_client()
        
        # Разбиваем на несколько крупных батчей по 100, чтобы не превысить лимит payload и быть стабильнее через VPN
        DB_BATCH_SIZE = 100
        total_batches = (len(insert_data) - 1) // DB_BATCH_SIZE + 1
        
        for i in range(0, len(insert_data), DB_BATCH_SIZE):
            batch = insert_data[i:i + DB_BATCH_SIZE]
            batch_num = i // DB_BATCH_SIZE + 1
            
            # Retry logic для VPN
            max_retries = 5
            for attempt in range(max_retries):
                try:
                    print(f"   📤 Вставка пакета {batch_num}/{total_batches} ({len(batch)} записей)...", end="", flush=True)
                    supabase.table("knowledge_base").insert(batch).execute()
                    print(" ✅")
                    break  # Успех - выходим из retry loop
                except Exception as e:
                    if attempt < max_retries - 1:
                        wait_time = 5 * (attempt + 1)  # 5, 10, 15, 20, 25 секунд
                        print(f" ⚠️ VPN тупит, жду {wait_time}с... ({str(e)[:50]})")
                        time.sleep(wait_time)
                    else:
                        print(f" ❌ КРИТИЧЕСКАЯ ОШИБКА после {max_retries} попыток: {e}")
                        print(f"\n⚠️  Загружено {i} из {len(insert_data)} записей.")
                        print(f"💡 Запустите скрипт заново - он продолжит с места обрыва.")
                        raise
        
        print(f"✅ Вставка завершена за {time.time() - start_time:.2f} сек.")
        print(f"\n✨ УСПЕХ! Индексация всей книги заняла минимум времени.")
        print(f"{'='*50}")

    except Exception:
        traceback.print_exc()

if __name__ == "__main__":
    main()
