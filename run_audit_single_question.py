
import json
import os
import sys
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI

# Setup path
sys.path.append(os.getcwd())
load_dotenv()

# Import backend components
from backend.database.connection import get_supabase_client
from backend.config.prompts import GENERATOR_SYSTEM_PROMPT, INTENT_CLASSIFIER_PROMPT

def run_audit():
    query = "Дай перечень всех глав книги и их краткое содержание (одним предложением на главу)"
    print(f"🚀 PROCESSING QUERY: {query}")
    
    audit_data = {
        "1_user_query": query,
        "2_intent_classification": {},
        "3_data_retrieval": {},
        "4_final_llm_packet": {},
        "5_ai_response": ""
    }

    # --- STEP 1: INTENT ---
    print("Step 1: Classifying Intent...")
    # Simulation of Intent Classifier logic
    classifier_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    intent_resp = classifier_llm.invoke(INTENT_CLASSIFIER_PROMPT.format(message=query))
    intent = intent_resp.content.strip()
    
    audit_data["2_intent_classification"] = {
        "input_to_classifier": INTENT_CLASSIFIER_PROMPT.format(message=query),
        "detected_intent": intent,
        "logic": "If intent is 'rag_question' and query is about chapters/structure -> Use Book Passport."
    }

    # --- STEP 2: RETRIEVAL (PASSPORT) ---
    print("Step 2: Retrieving Data (Book Passport)...")
    client = get_supabase_client()
    response = client.table("knowledge_base").select("content").filter("metadata->>type", "eq", "passport").execute()
    
    passport_content = ""
    if response.data:
        passport_content = response.data[0]["content"]
    else:
        passport_content = "[ERROR: Passport not found in DB]"

    audit_data["3_data_retrieval"] = {
        "source": "Supabase (knowledge_base table)",
        "filter": "metadata->>type = 'passport'",
        "status": "Found",
        "full_content_length": len(passport_content),
        "FULL_CONTENT_PREVIEW": passport_content  # <--- FULL CONTENT HERE
    }

    # --- STEP 3: PROMPT ASSEMBLY ---
    print("Step 3: Assembling LLM Packet...")
    
    # Construct the messages exactly as the Generator Node does
    messages = [
        {"role": "system", "content": GENERATOR_SYSTEM_PROMPT},
        {"role": "system", "content": f"Глобальный контекст книги (паспорт):\n\n{passport_content}"},
        {"role": "user", "content": query}
    ]

    audit_data["4_final_llm_packet"] = {
        "description": "This is the EXACT payload sent to GPT-4o-mini.",
        "payload": messages
    }

    # --- STEP 4: GENERATION ---
    print("Step 4: Generating Response...")
    generator_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    
    # Convert to LangChain format provided to invoke
    lc_messages = [
        {"role": m["role"], "content": m["content"]} for m in messages
    ]
    
    # Simple invoke (mimicking the node)
    # Note: we need to pass the concatenated string or list of messages depending on library version. 
    # ChatOpenAI accepts list of (role, content) tuples or BaseMessages.
    from langchain_core.messages import SystemMessage, HumanMessage
    final_messages = [
        SystemMessage(content=GENERATOR_SYSTEM_PROMPT),
        SystemMessage(content=f"Глобальный контекст книги (паспорт):\n\n{passport_content}"),
        HumanMessage(content=query)
    ]
    
    response = generator_llm.invoke(final_messages)
    audit_data["5_ai_response"] = response.content

    # --- SAVE ---
    filename = "REALTIME_AUDIT_Q1.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(audit_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Audit Complete. Saved to {filename}")

if __name__ == "__main__":
    run_audit()
