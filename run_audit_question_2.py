
import json
import os
import sys
from dotenv import load_dotenv
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_openai import ChatOpenAI

# Setup path
sys.path.append(os.getcwd())
load_dotenv()

# Import backend components
from backend.database.connection import get_vector_store
from backend.config.prompts import GENERATOR_SYSTEM_PROMPT, METADATA_EXTRACTOR_PROMPT

def run_audit_q2():
    query = "В главе 11 Арсений рассуждает о своих деньгах. Найди этот фрагмент и процитируй дословно финальное предложение этого рассуждения."
    print(f"🚀 PROCESSING QUERY: {query}")
    
    audit_data = {
        "1_user_query": query,
        "2_logic_trace": {},
        "3_retrieved_chunks": [],
        "4_final_llm_packet": {},
        "5_ai_response": ""
    }

    # --- STEP 1: Metadata Extraction (NLP) ---
    print("Step 1: Extracting Metadata (Chapter Filter)...")
    extractor_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    extraction_resp = extractor_llm.invoke(METADATA_EXTRACTOR_PROMPT.format(query=query))
    extracted_chapter = extraction_resp.content.strip()
    
    audit_data["2_logic_trace"] = {
        "metadata_extractor_prompt": METADATA_EXTRACTOR_PROMPT.format(query=query),
        "llm_output": extracted_chapter,
        "action": f"Applying Hard Filter: {{'chapter': '{extracted_chapter}'}}"
    }

    # --- STEP 2: Filtered RAG Search ---
    print(f"Step 2: Performing RAG Search (Chapter {extracted_chapter})...")
    
    # Generate Embedding manually
    from backend.database.connection import get_embeddings, get_supabase_client
    
    embeddings = get_embeddings()
    query_vector = embeddings.embed_query(query)
    
    client = get_supabase_client()
    
    # Call RPC manually to avoid library version issues
    params = {
        "query_embedding": query_vector,
        "match_threshold": 0.3, # Lower threshold to ensure we get hits
        "match_count": 15,
        "filter": {"chapter": extracted_chapter}
    }
    
    rpc_response = client.rpc("match_documents", params).execute()
    results = rpc_response.data

    # Serialize raw chunks
    full_rag_context = ""
    audit_data["3_retrieved_chunks"] = []
    
    for i, item in enumerate(results):
        chunk_text = item.get("content", "")
        metadata = item.get("metadata", {})
        
        full_rag_context += f"[Источник {i+1} (Глава {extracted_chapter})]: {chunk_text}\n\n"
        
        audit_data["3_retrieved_chunks"].append({
            "chunk_id": i,
            "metadata": metadata,
            "content_length": len(chunk_text),
            "FULL_CONTENT": chunk_text
        })

    # --- STEP 3: Prompt Assembly ---
    print("Step 3: Assembling LLM Input...")
    
    system_msg_content = GENERATOR_SYSTEM_PROMPT 
    
    # We append the chunks to the system message or context message as per RAG logic
    rag_context_message = f"Контекст из базы знаний:\n\n{full_rag_context}"
    
    messages_payload = [
        {"role": "system", "content": system_msg_content},
        {"role": "system", "content": rag_context_message},
        {"role": "user", "content": query}
    ]

    audit_data["4_final_llm_packet"] = {
        "note": "Complete prompt sent to LLM",
        "messages": messages_payload
    }

    # --- STEP 4: Generation ---
    print("Step 4: Generating Response...")
    generator_llm = ChatOpenAI(model="gpt-4o-mini", temperature=0.7)
    
    final_lc_messages = [
        SystemMessage(content=system_msg_content),
        SystemMessage(content=rag_context_message),
        HumanMessage(content=query)
    ]
    
    response = generator_llm.invoke(final_lc_messages)
    audit_data["5_ai_response"] = response.content

    # --- SAVE ---
    filename = "REALTIME_AUDIT_Q2.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(audit_data, f, ensure_ascii=False, indent=2)
    
    print(f"✅ Audit Complete. Saved to {filename}")

if __name__ == "__main__":
    run_audit_q2()
