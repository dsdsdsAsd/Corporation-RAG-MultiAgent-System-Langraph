
import os
import sys
import re
from docx import Document

def audit_book(file_path):
    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return

    print(f"Auditing file: {file_path}")
    doc = Document(file_path)
    full_text = "\n".join([p.text for p in doc.paragraphs])
    
    print(f"Total length: {len(full_text)} characters")
    
    # Регулярки для поиска глав
    patterns = [
        r"Глава\s+\d+",
        r"Часть\s+\d+",
        r"CHAPTER\s+\d+",
        r"PART\s+\d+"
    ]
    
    all_markers = []
    for pattern in patterns:
        matches = re.finditer(pattern, full_text, re.IGNORECASE)
        for m in matches:
            all_markers.append((m.start(), m.group()))
            
    all_markers.sort()
    
    print(f"Found {len(all_markers)} chapter markers:")
    for pos, text in all_markers:
        # Показать 100 символов после маркера для контекста
        snippet = full_text[pos:pos+150].replace('\n', ' ')
        print(f"[{pos}] {snippet}...")

    # Специальная проверка Главы 17
    ch17 = re.search(r"Глава\s+17", full_text, re.IGNORECASE)
    if ch17:
        print(f"\n--- Глава 17 найдена на позиции {ch17.start()} ---")
        print(full_text[ch17.start():ch17.start()+500])
    else:
        print("\n--- Глава 17 НЕ НАЙДЕНА ---")

if __name__ == "__main__":
    path = r"c:\Users\10\Desktop\RAG LANGCHAIN\backend\книга\Утро ч.1 в.1.docx"
    audit_book(path)
