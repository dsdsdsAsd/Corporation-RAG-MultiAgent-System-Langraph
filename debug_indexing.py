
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
from backend.database.connection import get_vector_store, get_db

file_path = r"C:\Users\10\Desktop\RAG LANGCHAIN\backend\книга\Утро ч.1 в.1.docx"

def debug_indexing():
    try:
        print(f"\n{'='*50}")
        print(f"🚀 СКОРОСТНАЯ ИНДЕКСАЦИИ (ADAPTIVE MODE)")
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

        # 2. Load
        if not os.path.exists(file_path):
            print(f"❌ Файл не найден: {file_path}")
            return

        text_content, file_type = load_document(file_path)
        print(f"📂 Файл загружен. Символов: {len(text_content)}")

        # 3. Chunk
        chunks = chunk_document(text_content, os.path.basename(file_path))
        print(f"🔪 Создано {len(chunks)} чанков.")

        # 4. Index with Adaptive Batching
        print(f"\n💾 Сохранение в Supabase (Умный режим)...")
        vector_store = get_vector_store()
        
        texts = [chunk["content"] for chunk in chunks]
        metadatas = [chunk["metadata"] for chunk in chunks]
        
        current_idx = 0
        batch_size = 100  # Start aggressive
        total_docs = len(texts)
        
        while current_idx < total_docs:
            end_idx = min(current_idx + batch_size, total_docs)
            batch_texts = texts[current_idx:end_idx]
            batch_metadatas = metadatas[current_idx:end_idx]
            
            print(f"   📤 Загрузка {current_idx}-{end_idx} (попытка {batch_size} шт)...", end="", flush=True)
            
            try:
                vector_store.add_texts(batch_texts, batch_metadatas)
                print(f" ✅ OK")
                current_idx += batch_size
                
                # If success and batch was small, try to increase slightly to speed up
                if batch_size < 100:
                    batch_size = min(100, batch_size * 2)
                    
            except Exception as e:
                print(f"\n   ⚠️ Ошибка: {str(e)[:100]}...")
                if batch_size <= 10:
                    print("   ❌ Не удается загрузить даже по 10 штук. Остановка.")
                    raise e
                
                # Adapt: Reduce batch size and retry same index
                batch_size = max(10, batch_size // 2)
                print(f"   ⬇️ Снижаем размер пакета до {batch_size} и пробуем снова...")
                time.sleep(1) # Small cooldown
            
        print(f"\n✅ УСПЕХ: Все {len(chunks)} чанков загружены!")
        print(f"{'='*50}")

    except Exception as e:
        print(f"\n❌ ФАТАЛЬНАЯ ОШИБКА:")
        traceback.print_exc()

if __name__ == "__main__":
    debug_indexing()
