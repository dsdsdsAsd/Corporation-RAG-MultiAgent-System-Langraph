
import os
import sys
from dotenv import load_dotenv

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

load_dotenv()

from backend.tools.rag_retriever import get_rag_retriever
from backend.tools.intent_classifier import get_intent_classifier

def debug_rag_query(query):
    print(f"\n{'='*50}")
    print(f"🔎 DEBUGGING QUERY: '{query}'")
    print(f"{'='*50}")

    # 1. Check Intent
    print(f"\n1️⃣  INTENT CLASSIFICATION")
    classifier = get_intent_classifier()
    intent = classifier.classify(query)
    print(f"   👉 Intent: {intent}")
    
    if intent != "knowledge_base_search":
        print(f"   ⚠️  WARNING: Intent is NOT 'knowledge_base_search'. The system will NOT look in the database!")

    # 2. Check Retrieval
    print(f"\n2️⃣  RETRIEVAL (Search)")
    retriever = get_rag_retriever()
    
    # Force search even if intent was wrong, just to see if we find anything
    results = retriever.search_with_scores(query)
    
    print(f"   👉 Found {len(results)} documents (above threshold {retriever.similarity_threshold}):")
    
    if not results:
        # Try without threshold to see raw scores
        print(f"   ⚠️  No results above threshold. Checking raw top-3...")
        # raw_results = retriever.vector_store.similarity_search_with_relevance_scores(query, k=3)
        # for doc, score in raw_results:
        #     print(f"      - Score: {score:.4f} | Source: {doc.metadata.get('source')} | Content: {doc.page_content[:50]}...")
        #     if score < retriever.similarity_threshold:
        #         print(f"        (BELOW THRESHOLD {retriever.similarity_threshold})")
    
    for doc, score in results:
        print(f"      ✅ Score: {score:.4f} | Source: {doc.metadata.get('source')} | Content: {doc.page_content[:100]}...")

    # 3. Conclusion
    print(f"\n3️⃣  CONCLUSION")
    if intent == "knowledge_base_search" and results:
        print("   ✅ System SHOULD work. Context will be passed to LLM.")
    else:
        print("   ❌ System will FAIL.")
        if intent != "knowledge_base_search":
            print("      Reason: Wrong intent.")
        elif not results:
            print("      Reason: No documents found (low similarity score).")

if __name__ == "__main__":
    test_queries = [
        "Кто такие главные герои этой книги? Назови их имена.",
        "О чем рассказывается в самом начале книги (первая глава)?",
        "Какие основные события происходят в тексте?",
        "Где происходит действие книги?"
    ]
    
    for q in test_queries:
        debug_rag_query(q)
