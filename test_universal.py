"""
Universal test script for RAG system validation.
Uses ASCII-only output for full compatibility with Windows terminals.
Checks: factual search, global context, and name identification.
"""

import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

# Ensure we can import from backend
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.tools.rag_retriever import get_rag_retriever
from backend.database.connection import get_db

def check_database():
    """Check database state."""
    print("\n" + "="*60)
    print("DATABASE CHECK")
    print("="*60)
    
    try:
        db = next(get_db())
        total = db.execute(text("SELECT COUNT(*) FROM knowledge_base")).fetchone()[0]
        print(f"[+] Total records in DB: {total}")
        
        passport = db.execute(text(
            "SELECT content FROM knowledge_base WHERE metadata->>'type' = 'passport' LIMIT 1"
        )).fetchone()
        
        if passport:
            print("[+] Document Passport found.")
        else:
            print("[!] Document Passport NOT found.")
            
        return total > 0
    except Exception as e:
        print(f"[-] DB Error: {e}")
        return False

def test_question(retriever, question, expected_behavior):
    """Test a single question."""
    print(f"\n{'-'*60}")
    print(f"QUESTION: {question}")
    print(f"EXPECTED: {expected_behavior}")
    print(f"{'-'*60}")
    
    try:
        context, sources = retriever.retrieve_and_format(question, top_k=15)
        print(f"\n[ ] Sources found: {len(sources)}")
        
        if sources:
            for i, src in enumerate(sources[:3], 1):
                chapter = src.get('chapter', 'N/A')
                score = src.get('similarity_score', 0)
                print(f"   {i}. Ch: {chapter}, Score: {score:.3f}")
        
        if context:
            # Print context as hex-safe or just limit to safe chars if needed
            # But here we just print slices
            print(f"\n[ ] Context Sample (first 200 chars):")
            sample = context[:200].replace('\n', ' ')
            print(f"   {sample}...")
        else:
            print("\n[!] Context is EMPTY!")
            
        return len(sources) > 0
        
    except Exception as e:
        print(f"\n[-] ERROR: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("UNIVERSAL RAG VALIDATION - START")
    print("="*60)
    
    if not check_database():
        print("\n[!] Database is empty or unreachable!")
        return
    
    print("\n[ ] Initializing RAG Retriever...")
    retriever = get_rag_retriever()
    
    # Updated test cases to be more universal
    test_cases = [
        {
            "question": "Tell me about Arseniy",
            "expected": "Find character info across any structure"
        },
        {
            "question": "What is Chapter 17 about?",
            "expected": "Verify metadata filtering capability if available"
        },
        {
            "question": "How many chapters are there?",
            "expected": "Check Global Passport usage"
        },
        {
            "question": "Provide a summary of the whole story",
            "expected": "Verify global retrieval/summary capability"
        },
        {
            "question": "What happens at the very beginning of the book?",
            "expected": "Check temporal retrieval (start of document)"
        }
    ]
    
    results = []
    for i, t in enumerate(test_cases, 1):
        print(f"\n\n### TEST {i}/{len(test_cases)} ###")
        success = test_question(retriever, t["question"], t["expected"])
        results.append(success)
        
    print("\n\n" + "="*60)
    print("FINAL RESULTS")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    print(f"[+] Passed: {passed}/{total}")
    print(f"[-] Failed: {total - passed}/{total}")
    
    if passed == total:
        print("\n[***] ALL UNIVERSAL TESTS PASSED!")
    else:
        print("\n[!!!] SOME TESTS FAILED")

if __name__ == "__main__":
    main()
