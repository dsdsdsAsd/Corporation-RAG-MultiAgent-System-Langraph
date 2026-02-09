"""
Скрипт для докачки оставшихся чанков после обрыва.
Проверяет, сколько уже загружено, и добавляет только недостающие.
"""

import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.utils.document_loader import load_document
from backend.utils.chunking import chunk_document
from backend.database.connection import get_embeddings, get_db, get_supabase_client

FILE_PATH = r"C:\Users\10\Desktop\RAG LANGCHAIN\backend\книга\Утро ч.1 в.1.docx"

def main():
    print("\n🔄 ДОКАЧКА ОСТАВШИХСЯ ЧАНКОВ")
    print("="*50)
    
    # Проверяем текущее состояние БД
    db = next(get_db())
    current_count = db.execute(text("SELECT COUNT(*) FROM knowledge_base")).fetchone()[0]
    print(f"📊 Текущее количество в БД: {current_count}")
    
    # Загружаем и чанкуем документ
    print(f"\n📂 Загрузка документа...")
    text_content, _ = load_document(FILE_PATH)
    chunks = chunk_document(text_content, os.path.basename(FILE_PATH))
    
    total_needed = len(chunks) + 1  # +1 для паспорта
    print(f"📋 Всего должно быть: {total_needed} (871 чанков + 1 паспорт)")
    
    if current_count >= total_needed:
        print(f"\n✅ Всё уже загружено! Ничего делать не нужно.")
        return
    
    missing = total_needed - current_count
    print(f"\n⚠️  Не хватает: {missing} записей")
    print(f"🔄 Начинаем докачку...")
    
    # Определяем, с какого чанка начинать
    start_idx = current_count - 1 if current_count > 0 else 0
    
    texts = [c["content"] for c in chunks[start_idx:]]
    metadatas = [c["metadata"] for c in chunks[start_idx:]]
    
    print(f"\n🧠 Генерация эмбеддингов для {len(texts)} чанков...")
    embeddings_model = get_embeddings()
    
    # Генерируем эмбеддинги небольшими батчами
    EMBED_BATCH = 50
    all_embeddings = []
    
    for i in range(0, len(texts), EMBED_BATCH):
        batch = texts[i:i+EMBED_BATCH]
        print(f"   Батч {i//EMBED_BATCH + 1}/{(len(texts)-1)//EMBED_BATCH + 1}...", end="", flush=True)
        try:
            emb = embeddings_model.embed_documents(batch)
            all_embeddings.extend(emb)
            print(" ✅")
        except Exception as e:
            print(f" ❌ {e}")
            return
    
    # Вставляем в БД маленькими порциями
    print(f"\n💾 Вставка в БД...")
    supabase = get_supabase_client()
    
    INSERT_BATCH = 50
    for i in range(0, len(texts), INSERT_BATCH):
        batch_data = []
        for j in range(i, min(i+INSERT_BATCH, len(texts))):
            batch_data.append({
                "content": texts[j],
                "metadata": metadatas[j],
                "embedding": all_embeddings[j]
            })
        
        print(f"   Пакет {i//INSERT_BATCH + 1}...", end="", flush=True)
        try:
            supabase.table("knowledge_base").insert(batch_data).execute()
            print(" ✅")
        except Exception as e:
            print(f" ❌ {e}")
            print(f"   Попытка повтора через 3 сек...")
            import time
            time.sleep(3)
            try:
                supabase.table("knowledge_base").insert(batch_data).execute()
                print("   ✅ Успешно со второй попытки")
            except:
                print("   ❌ Не удалось. Остановка.")
                return
    
    # Финальная проверка
    final_count = db.execute(text("SELECT COUNT(*) FROM knowledge_base")).fetchone()[0]
    print(f"\n✅ ГОТОВО! Итого в БД: {final_count}/{total_needed}")

if __name__ == "__main__":
    main()
