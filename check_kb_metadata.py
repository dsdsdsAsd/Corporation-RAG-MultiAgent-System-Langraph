import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.database.connection import get_db
from backend.database.models import KnowledgeBase

def check_kb_metadata():
    print("Проверка метаданных базы знаний...")
    db = next(get_db())
    
    try:
        # Проверяем общее количество записей
        total_count = db.query(KnowledgeBase).count()
        print(f"Всего записей в knowledge_base: {total_count}")

        if total_count == 0:
            print("База знаний пуста. Индексация не проводилась или прошла с ошибками.")
            return

        # Получаем список уникальных источников через репозиторий
        from backend.database.repositories import KnowledgeRepository
        repo = KnowledgeRepository(db)
        sources_list = repo.get_sources_list()
        print(f"Список уникальных источников (через репозиторий): {sources_list}")
        
        if not sources_list:
            print("В репозитории не найдены источники. Возможна проблема с запросом или форматом метаданных.")

        # Получаем несколько записей и выводим их метаданные
        print("\nМетаданные первых 5 записей:")
        sample_entries = db.query(KnowledgeBase).limit(5).all()
        for i, entry in enumerate(sample_entries):
            print(f"  Запись {i+1} (ID: {entry.id}):")
            print(f"    Content (начало): {entry.content[:50]}...")
            print(f"    Metadata: {entry.extra_metadata}")
            print(f"    Source (из metadata): {entry.extra_metadata.get('source')}")

        # Проверяем паспорт
        print("\nПроверка записи 'passport':")
        passport_entry = db.query(KnowledgeBase).filter(KnowledgeBase.extra_metadata["type"].astext == "passport").first()
        if passport_entry:
            print(f"  Паспорт найден. ID: {passport_entry.id}")
            print(f"  Content (начало): {passport_entry.content[:50]}...")
            print(f"  Metadata: {passport_entry.extra_metadata}")
            print(f"  Source (из metadata): {passport_entry.extra_metadata.get('source')}")
        else:
            print("  Паспорт книги не найден.")

    except Exception as e:
        print(f"Произошла ошибка при проверке: {e}")

if __name__ == "__main__":
    check_kb_metadata()
