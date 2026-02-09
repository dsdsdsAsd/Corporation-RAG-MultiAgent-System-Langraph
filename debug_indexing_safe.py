
import os
import sys
import time
import json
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
CACHE_FILE = "vectors_cache.json"

def main():
    try:
        print(f"\n{'='*50}")
        print(f"🛡️ SAFE-INDEXING (БЕЗОПАСНАЯ И БЫСТРАЯ ЗАГРУЗКА)")
        print(f"{'='*50}\n")

        # 1. Load Document
        if not os.path.exists(FILE_PATH):
            print(f"❌ Файл не найден: {FILE_PATH}")
            return

        print(f"📂 Загрузка файла: {os.path.basename(FILE_PATH)}")
        text_content, _ = load_document(FILE_PATH)
        print(f"✅ Загружено {len(text_content)} символов.")

        # 2. Chunking
        print("🔪 Разрезание на чанки...")
        chunks = chunk_document(text_content, os.path.basename(FILE_PATH))
        print(f"✅ Создано {len(chunks)} чанков.")

        texts = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        # 3. Check Cache
        cached_data = {}
        if os.path.exists(CACHE_FILE):
             try:
                 with open(CACHE_FILE, 'r', encoding='utf-8') as f:
                     cached_data = json.load(f)
                 print(f"📦 Найдено {len(cached_data)} сохраненных векторов в кэше.")
             except:
                 print("⚠️ Ошибка чтения кэша, начнем заново.")

        # 4. Generate Embeddings (with cache check)
        print(f"🧠 Генерация эмбеддингов (OpenAI)...")
        embeddings_model = get_embeddings()
        all_embeddings = []
        
        # Determine needed embeddings
        missing_indices = []
        for i, text_chunk in enumerate(texts):
            # Simple hash or just use index as key strictly for this file run
            key = f"{i}_{len(text_chunk)}" 
            if key in cached_data:
                all_embeddings.append(cached_data[key])
            else:
                all_embeddings.append(None)
                missing_indices.append(i)
        
        if missing_indices:
            print(f"⚡ Нужно сгенерировать {len(missing_indices)} векторов.")
            
            BATCH_SIZE = 50 # Safe batch for OpenAI
            for i in range(0, len(missing_indices), BATCH_SIZE):
                batch_idxs = missing_indices[i:i+BATCH_SIZE]
                batch_texts = [texts[idx] for idx in batch_idxs]
                
                print(f"   🧠 Генерация {i+1}-{min(i+BATCH_SIZE, len(missing_indices))} из {len(missing_indices)}...", end="", flush=True)
                
                try:
                    embeddings = embeddings_model.embed_documents(batch_texts)
                    
                    # Update cache immediately
                    for j, idx in enumerate(batch_idxs):
                        key = f"{idx}_{len(texts[idx])}"
                        cached_data[key] = embeddings[j]
                        all_embeddings[idx] = embeddings[j]
                    
                    # Save details to disk
                    with open(CACHE_FILE, 'w', encoding='utf-8') as f:
                        json.dump(cached_data, f)
                    
                    print(" ✅ Сохранено.")
                except Exception as e:
                    print(f" ❌ Ошибка: {e}")
                    print("🛑 Останавливаемся. Запустите скрипт снова, он продолжит с этого места.")
                    return
        else:
            print("✅ Все векторы уже есть в кэше!")

        # 5. Prepare Passport
        print("📑 Подготовка паспорта книги...")
        chapters = list(set([m.get("chapter") for m in metadatas if m.get("chapter")]))
        chapters.sort(key=lambda x: int(x) if x.isdigit() else 0)
        
        passport_content = f"ПАСПОРТ КНИГИ: {os.path.basename(FILE_PATH)}\n"
        passport_content += f"Всего чанков: {len(chunks)}\n"
        passport_content += f"Главы: {', '.join(chapters) if chapters else 'не определены'}\n"
        passport_content += f"Первые 500 символов: {text_content[:500]}...\n"
        
        passport_embedding = embeddings_model.embed_query(passport_content)

        # 6. Clear DB
        print("🧹 Очистка базы данных...")
        db = next(get_db())
        db.execute(text("TRUNCATE TABLE knowledge_base"))
        db.commit()

        # 7. Mass Insert
        print("📝 Подготовка данных для массовой вставки...")
        insert_data = []
        
        # Passport
        insert_data.append({
            "content": passport_content,
            "metadata": {"type": "passport", "source": os.path.basename(FILE_PATH)},
            "embedding": passport_embedding
        })
        
        # Chunks
        for i in range(len(texts)):
            insert_data.append({
                "content": texts[i],
                "metadata": metadatas[i],
                "embedding": all_embeddings[i]
            })

        print(f"⚡ Массовая вставка {len(insert_data)} строк в Supabase...")
        start_time = time.time()
        supabase = get_supabase_client()
        
        # Batch insert
        DB_BATCH_SIZE = 100
        for i in range(0, len(insert_data), DB_BATCH_SIZE):
            batch = insert_data[i:i + DB_BATCH_SIZE]
            print(f"   📤 Вставка пакета {i // DB_BATCH_SIZE + 1}...")
            try:
                supabase.table("knowledge_base").insert(batch).execute()
            except Exception as e:
                print(f"   ⚠️ Ошибка вставки пакета: {e}")
                print("   Попробуем еще раз через 5 сек...")
                time.sleep(5)
                supabase.table("knowledge_base").insert(batch).execute()
        
        print(f"✅ Вставка завершена за {time.time() - start_time:.2f} сек.")
        print(f"\n✨ УСПЕХ! Книга проиндексирована.")
        print(f"{'='*50}")

    except Exception:
        traceback.print_exc()

if __name__ == "__main__":
    main()
