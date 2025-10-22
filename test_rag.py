#!/usr/bin/env python3
"""
Test RAG system với câu hỏi "bạn được tạo ra bởi ai"
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.rag_service import RAGService

def test_rag():
    print("🧪 TESTING RAG SYSTEM:")
    print("=" * 50)
    
    try:
        # Khởi tạo RAG service
        print("1️⃣ Khởi tạo RAG service...")
        rag_service = RAGService()
        print("✅ RAG service khởi tạo thành công")
        
        # Kiểm tra vector store
        print("\n2️⃣ Kiểm tra vector store...")
        vector_info = rag_service.get_vector_store_info()
        print(f"📊 Vector store info: {vector_info}")
        
        # Test search
        print("\n3️⃣ Test search documents...")
        search_results = rag_service.search_similar_documents("tạo ra bởi ai", k=3)
        print(f"🔍 Found {len(search_results)} documents:")
        for i, doc in enumerate(search_results, 1):
            print(f"  {i}. Content: {doc['content'][:100]}...")
            print(f"     Source: {doc['metadata'].get('source', 'unknown')}")
            print(f"     Keys: {list(doc.keys())}")  # Debug: xem có keys gì
        
        # Test RAG answer
        print("\n4️⃣ Test RAG answer...")
        question = "bạn được tạo ra bởi ai"
        result = rag_service.get_answer(question)
        
        print(f"❓ Câu hỏi: {question}")
        print(f"✅ Câu trả lời: {result['answer']}")
        print(f"📝 Context: {result['context'][:200]}..." if result['context'] else "❌ No context")
        print(f"📚 Sources: {len(result['sources'])} documents")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_rag()
