"""
Комплексный тест всех типов вопросов для RAG системы.
Проверяет: главы, глобальные вопросы, детали, имена персонажей.
"""

import os
import sys
from dotenv import load_dotenv

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
load_dotenv()

from backend.tools.rag_retriever import get_rag_retriever
from backend.database.connection import get_db
from sqlalchemy import text

def check_database():
    """Проверка состояния БД"""
    print("\n" + "="*60)
    print("📊 ПРОВЕРКА БАЗЫ ДАННЫХ")
    print("="*60)
    
    db = next(get_db())
    
    # Общее количество записей
    total = db.execute(text("SELECT COUNT(*) FROM knowledge_base")).fetchone()[0]
    print(f"✅ Всего записей в БД: {total}")
    
    # Проверка паспорта
    passport = db.execute(text(
        "SELECT content FROM knowledge_base WHERE metadata->>'type' = 'passport' LIMIT 1"
    )).fetchone()
    
    if passport:
        print(f"✅ Паспорт книги найден:")
        print(f"   {passport[0][:200]}...")
    else:
        print("⚠️ Паспорт книги НЕ найден (это нормально, если использовали старый скрипт)")
    
    # Проверка глав
    chapters = db.execute(text(
        "SELECT DISTINCT metadata->>'chapter' as chapter FROM knowledge_base WHERE metadata->>'chapter' IS NOT NULL ORDER BY chapter"
    )).fetchall()
    
    if chapters:
        chapter_list = [c[0] for c in chapters if c[0]]
        print(f"✅ Найдены главы: {', '.join(chapter_list[:10])}{'...' if len(chapter_list) > 10 else ''}")
        print(f"   Всего глав: {len(chapter_list)}")
    else:
        print("❌ Главы НЕ найдены в метаданных!")
    
    return total > 0

def test_question(retriever, question, expected_behavior):
    """Тестирование одного вопроса"""
    print(f"\n{'─'*60}")
    print(f"❓ Вопрос: {question}")
    print(f"📋 Ожидаемое поведение: {expected_behavior}")
    print(f"{'─'*60}")
    
    try:
        context, sources = retriever.retrieve_and_format(question, top_k=15)
        
        print(f"\n📚 Найдено источников: {len(sources)}")
        
        if sources:
            # Показываем первые 3 источника
            for i, src in enumerate(sources[:3], 1):
                chapter = src.get('chapter', 'не указана')
                score = src.get('similarity_score', 0)
                print(f"   {i}. Глава: {chapter}, Релевантность: {score:.3f}")
            
            # Проверяем фильтрацию по главам
            chapters_in_results = set(str(s.get('chapter')) for s in sources if s.get('chapter'))
            if chapters_in_results:
                print(f"\n🎯 Главы в результатах: {', '.join(sorted(chapters_in_results))}")
        
        # Показываем начало контекста
        if context:
            print(f"\n📄 Контекст (первые 300 символов):")
            print(f"   {context[:300]}...")
        else:
            print("\n⚠️ Контекст пустой!")
        
        return True
        
    except Exception as e:
        print(f"\n❌ ОШИБКА: {e}")
        return False

def main():
    print("\n" + "="*60)
    print("KOMPLEKSNOE TESTIROVANIE RAG SISTEMY")
    print("="*60)
    
    # 1. Proverka BD
    if not check_database():
        print("\n[!] Baza dannyh pusta! Snachala zapustite indeksaciju.")
        return
    
    # 2. Inicializacija retriever
    print("\n[ ] Inicializacija RAG Retriever...")
    retriever = get_rag_retriever()
    print("[+] Retriever gotov k rabote")
    
    # 3. Testovye voprosy
    test_cases = [
        {
            "question": "Rasskazhi pro glavu 17",
            "expected": "Dolzhna srabotat' avto-fil'tracija, vse rezul'taty iz glavy 17"
        },
        {
            "question": "Chto proishodit v glave 20?",
            "expected": "Avto-fil'tracija po glave 20"
        },
        {
            "question": "O chem glava 1?",
            "expected": "Avto-fil'tracija po glave 1"
        },
        {
            "question": "Skol'ko vsego glav v knige?",
            "expected": "Dolzhen najti pasport knigi ili poschitat' po metadannym"
        },
        {
            "question": "Perechisli vse glavy",
            "expected": "Spisok glav iz pasporta ili metadannyh"
        },
        {
            "question": "Kto glavnyj geroj knigi?",
            "expected": "Poisk po vsej knige, imena personazhej"
        },
        {
            "question": "Kakie personazhi upominajutsja v pervoj glave?",
            "expected": "Fil'tracija po glave 1 + poisk imen"
        },
        {
            "question": "O chem jeta kniga v celom?",
            "expected": "Global'nyj vopros, dolzhen ispol'zovat' pasport ili pervye glavy"
        },
        {
            "question": "Chto sluchilos' s Arseniem?",
            "expected": "Poisk po imeni personazha po vsej knige"
        },
        {
            "question": "Gde proishodit dejstvie v glave 5?",
            "expected": "Fil'tracija po glave 5 + poisk lokacij"
        }
    ]
    
    print("\n" + "="*60)
    print("ZAPUSK TESTOV")
    print("="*60)
    
    results = []
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n\n{'#'*60}")
        print(f"TEST {i}/{len(test_cases)}")
        print(f"{'#'*60}")
        
        success = test_question(
            retriever,
            test_case["question"],
            test_case["expected"]
        )
        results.append(success)
        
        # input("\n⏸️  Нажмите Enter для следующего теста...")
    
    # 4. Itogi
    print("\n\n" + "="*60)
    print("ITOGOVYE REZUL'TATY")
    print("="*60)
    
    passed = sum(results)
    total = len(results)
    
    print(f"\n[+] Uspeshno: {passed}/{total}")
    print(f"[-] Oshibok: {total - passed}/{total}")
    
    if passed == total:
        print("\n[*] VSE TESTY PROJDENY!")
    else:
        print("\n[!] Nekotorye testy zavershilis' s oshibkami")
    
    print("\n" + "="*60)

if __name__ == "__main__":
    main()
