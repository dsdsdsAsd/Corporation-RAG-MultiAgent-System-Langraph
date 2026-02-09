
import os
import sys
import re
import time
from sqlalchemy import text
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.database.connection import get_db
from langchain_openai import ChatOpenAI

def repair_passport():
    print("🛠️ Запуск восстановления битых глав в Паспорте...")
    db = next(get_db())
    llm = ChatOpenAI(model="gpt-4o", temperature=0)

    # 1. Fetch current passport
    stmt = text("SELECT content FROM knowledge_base WHERE metadata->>'type' = 'passport'")
    current_passport = db.execute(stmt).scalar()
    
    if not current_passport:
        print("❌ Паспорт не найден!")
        return

    # 2. Split into chapters
    # We use regex to find "### Глава X" blocks
    # Logic: Split by "### Глава "
    parts = re.split(r'(### Глава \d+)', current_passport)
    
    # parts[0] is header
    # parts[1] is "### Глава 1", parts[2] is content of ch1, parts[3] is "### Глава 2"...
    
    new_parts = [parts[0]]
    repaired_count = 0
    
    for i in range(1, len(parts), 2):
        header = parts[i] # e.g. "### Глава 3"
        content = parts[i+1] # Text body
        
        chapter_num = header.replace("### Глава ", "").strip()
        
        if "Ошибка генерации" in content or "Rate limit" in content or "QueuePool" in content:
            print(f"🔧 Исправляем главу {chapter_num}...")
            
            try:
                # Fetch original text
                stmt_content = text("SELECT content FROM knowledge_base WHERE metadata->>'chapter' = :ch ORDER BY (metadata->>'chunk_index')::int")
                chunks = [r[0] for r in db.execute(stmt_content, {"ch": chapter_num}).fetchall()]
                full_text = "\n".join(chunks)
                
                if full_text:
                    prompt = (
                        f"Проанализируй полный текст главы {chapter_num}.\n"
                        "Напиши ПОДРОБНЫЙ синопсис (3-5 предложений).\n"
                        "Обязательно включи:\n"
                        "- Основные события\n"
                        "- Развитие персонажей\n"
                        "- Важные детали\n\n"
                        f"ТЕКСТ ГЛАВЫ:\n{full_text}\n\n"
                        "РЕЗУЛЬТАТ (на русском):"
                    )
                    summary = llm.invoke(prompt).content.strip()
                    new_content = f"\n{summary}\n\n"
                    print(f"✅ Глава {chapter_num} восстановлена!")
                    repaired_count += 1
                else:
                     new_content = "\n(Текст главы отсутствует в базе)\n\n"
            except Exception as e:
                print(f"❌ Не удалось исправить главу {chapter_num}: {e}")
                new_content = content # Keep error if failed again
                
            # Sleep to strictly avoid Rate Limit (Single thread, polite mode)
            time.sleep(1.0) 
        else:
            new_content = content
            
        new_parts.append(header)
        new_parts.append(new_content)
        
    # 3. Reassemble
    full_repaired_passport = "".join(new_parts)
    
    if repaired_count > 0:
        print(f"💾 Сохраняем исправленный паспорт ({repaired_count} глав восстановлено)...")
        # Update DB
        stmt_update = text("UPDATE knowledge_base SET content = :c WHERE metadata->>'type' = 'passport'")
        db.execute(stmt_update, {"c": full_repaired_passport})
        db.commit()
        print("🎉 Паспорт полностью восстановлен!")
    else:
        print("👌 Ошибок в паспорте не найдено.")

if __name__ == "__main__":
    repair_passport()
