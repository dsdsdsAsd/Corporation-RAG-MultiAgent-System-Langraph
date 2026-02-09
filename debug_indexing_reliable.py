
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

FILE_PATH = r"C:\Users\10\Desktop\RAG LANGCHAIN\backend\книга\Утро ч.1 в.1.docx"
BATCH_SIZE = 50 

def main():
    try:
        print(f"\n{'='*50}")
        print(f"🚀 RELIABLE INDEXING (SEQUENTIAL MODE)")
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
        
        vector_store = get_vector_store()

        # 4. Create Book Passport
        print("📑 Создание паспорта книги...")
        chapters = list(set([c["metadata"].get("chapter") for c in chunks if c["metadata"].get("chapter")]))
        chapters.sort(key=lambda x: int(x) if x.isdigit() else 0)
        
        passport_content = f"ПАСПОРТ КНИГИ: {os.path.basename(FILE_PATH)}\n"
        passport_content += f"Всего чанков: {len(chunks)}\n"
        passport_content += f"Главы: {', '.join(chapters) if chapters else 'не определены'}\n"
        passport_content += f"Первые 500 символов: {text_content[:500]}...\n"
        
        vector_store.add_texts([passport_content], [{"type": "passport", "source": os.path.basename(FILE_PATH)}])
        print("✅ Паспорт создан.")

        # 5. Sequential Upload with Retry
        print(f"\n💾 Последовательная загрузка (батчи по {BATCH_SIZE})...")
        
        total_batches = (len(texts) - 1) // BATCH_SIZE + 1
        
        for i in range(0, len(texts), BATCH_SIZE):
            batch_texts = texts[i:i + BATCH_SIZE]
            batch_metadatas = metadatas[i:i + BATCH_SIZE]
            batch_num = i // BATCH_SIZE + 1
            
            success = False
            retries = 3
            while not success and retries > 0:
                try:
                    print(f"   📤 Пакет {batch_num}/{total_batches}...", end="", flush=True)
                    vector_store.add_texts(batch_texts, batch_metadatas)
                    print(" ✅")
                    success = True
                except Exception as e:
                    retries -= 1
                    print(f" ❌ Ошибка: {str(e)[:50]}... Резюме через 2 сек ({retries} попыток осталось)")
                    time.sleep(2)
            
            if not success:
                print(f"❌ Не удалось загрузить пакет {batch_num}. Остановка.")
                break

        print(f"\n✅ УСПЕХ: Индексация завершена!")
        print(f"{'='*50}")

    except Exception:
        traceback.print_exc()

if __name__ == "__main__":
    main()
