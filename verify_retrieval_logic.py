
import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.tools.rag_retriever import get_rag_retriever

def verify_chapter_logic():
    retriever = get_rag_retriever()
    query = "что в главе 20?"
    print(f"Testing query: {query}")
    
    # This should trigger auto-filtering in retrieve_and_format
    context, sources = retriever.retrieve_and_format(query, top_k=5)
    
    print("\n--- Sources Found ---")
    for s in sources:
        print(f"Source: {s.get('source')}, Chapter: {s.get('chapter')}, Score: {s.get('similarity_score')}")
    
    print("\n--- Context Snippet ---")
    print(context[:500] + "...")

if __name__ == "__main__":
    verify_chapter_logic()
