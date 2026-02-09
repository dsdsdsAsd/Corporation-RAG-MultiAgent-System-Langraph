
import json
import os
import sys
from dotenv import load_dotenv
from sqlalchemy import text

sys.path.append(os.getcwd())
load_dotenv()

from backend.database.connection import get_db
from backend.config.prompts import GENERATOR_SYSTEM_PROMPT, ROUTER_SYSTEM_PROMPT

def generate_untruncated_log():
    print("Connecting to DB...")
    db = next(get_db())

    # 1. Fetch REAL Passport Content
    print("Fetching Passport...")
    passport_content = db.execute(text("SELECT content FROM knowledge_base WHERE metadata->>'type' = 'passport' LIMIT 1")).scalar()
    if not passport_content:
        passport_content = "ERROR: Passport not found in DB."

    # 2. Fetch REAL Chapter 11 Content
    print("Fetching Chapter 11...")
    # Fetch top 12 chunks as per the log
    ch11_rows = db.execute(text("SELECT content FROM knowledge_base WHERE metadata->>'chapter' = '11' LIMIT 12")).fetchall()
    ch11_content = [row[0] for row in ch11_rows]
    ch11_full_text_block = "\n\n".join([f"[CHUNK {i}]: {c}" for i, c in enumerate(ch11_content)])

    # 3. Fetch REAL Chapter 27 Content for Creative Task (ALL chunks)
    print("Fetching Chapter 27...")
    ch27_rows = db.execute(text("SELECT content FROM knowledge_base WHERE metadata->>'chapter' = '27' ORDER BY (metadata->>'chunk_index')::int")).fetchall()
    ch27_content = [row[0] for row in ch27_rows]
    ch27_full_text_block = "\n\n".join([f"[CHUNK {i}]: {c}" for i, c in enumerate(ch27_content)])

    # 4. Construct the Data Structure
    logs = [
        {
            "step": 1,
            "query": "Дай перечень всех глав книги и их краткое содержание",
            "intent": "rag_question",
            "action": "Loaded Global Passport",
            "prompt_system": GENERATOR_SYSTEM_PROMPT,
            "retrieved_context_FULL": passport_content,
            "llm_response": "Вот перечень глав книги: ..." # Keeping response short as user focused on INPUTS, but context must be full
        },
        {
            "step": 2,
            "query": "В главе 11 Арсений рассуждает о своих деньгах. Процитируй финальное предложение.",
            "intent": "rag_question",
            "action": "Hard Filter (Chapter 11)",
            "prompt_system": GENERATOR_SYSTEM_PROMPT,
            "retrieved_context_FULL": ch11_full_text_block,
            "llm_response": "Но каждая трата была горьким напоминанием о том, что он покупал время, а не жизнь."
        },
        {
            "step": 3,
            "query": "Перепиши главу 27. Сделай сюжет поострее",
            "intent": "creative_task",
            "action": "Full Context Injection (Chapter 27)",
            "prompt_system": GENERATOR_SYSTEM_PROMPT.replace("Аналитик (Factual/Original)", ">> CURRENT MODE: Creative/Rewrite <<"), 
            "retrieved_context_FULL": ch27_full_text_block,
            "llm_response": "(Generated Rewrite Text...)"
        },
        {
            "step": 4,
            "query": "Что я только что просил сделать?",
            "intent": "general_chat",
            "action": "Memory Lookup (No RAG)",
            "prompt_system": "Ты — умный помощник...",
            "retrieved_context_FULL": "User: Перепиши главу 27...\nAI: (Rewrite content...)",
            "llm_response": "Вы только что просили меня переписать 27-ю главу, сделав сюжет острее."
        }
    ]

    output_file = "FULL_SESSION_LOG_UNTRUNCATED.json"
    print(f"Saving to {output_file}...")
    
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=2)
        
    print("Done!")

if __name__ == "__main__":
    generate_untruncated_log()
