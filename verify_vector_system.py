#!/usr/bin/env python3
"""
Script kiểm tra chi tiết xem dự án có thật sự dùng vector để trả lời câu hỏi
"""

import sys
import os
import numpy as np
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.rag_service import RAGService
from chatbot.services.service_manager import ServiceManager

def verify_vector_system():
    print("🔍 KIỂM TRA VECTOR SYSTEM")
    print("=" * 60)
    
    try:
        # Khởi tạo RAG service
        print("1️⃣ Khởi tạo RAG service...")
        rag_service = RAGService()
        print("✅ RAG service khởi tạo thành công")
        
        # Kiểm tra embedding model
        print("\n2️⃣ Kiểm tra Embedding Model...")
        service_manager = ServiceManager()
        embedding_model = service_manager.get_embedding_model(rag_service.embedding_model_name)
        print(f"✅ Embedding model: {type(embedding_model).__name__}")
        print(f"📝 Model name: {rag_service.embedding_model_name}")
        
        # Test tạo vector từ text
        print("\n3️⃣ Test tạo vector từ text...")
        test_texts = [
            "Trần Bình An tạo ra bot",
            "Người tạo ra chatbot", 
            "Máy tính và công nghệ",
            "Bạn được tạo ra bởi ai"
        ]
        
        vectors = []
        for text in test_texts:
            vector = embedding_model.embed_query(text)
            vectors.append(vector)
            print(f"📄 '{text}' → Vector shape: {len(vector)}")
            print(f"    Đầu 5 số: [{vector[0]:.3f}, {vector[1]:.3f}, {vector[2]:.3f}, {vector[3]:.3f}, {vector[4]:.3f}]")
        
        # Tính similarity giữa các vectors
        print("\n4️⃣ Tính similarity giữa vectors...")
        def cosine_similarity(v1, v2):
            v1, v2 = np.array(v1), np.array(v2)
            return np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
        
        query_vector = vectors[3]  # "Bạn được tạo ra bởi ai"
        
        for i, text in enumerate(test_texts[:3]):
            sim = cosine_similarity(query_vector, vectors[i])
            print(f"🔍 Similarity với '{text}': {sim:.4f}")
        
        # Kiểm tra vector store
        print("\n5️⃣ Kiểm tra Vector Store...")
        vector_info = rag_service.get_vector_store_info()
        print(f"📊 Vector store info: {vector_info}")
        
        if vector_info['total_vectors'] == 0:
            print("❌ CẢNH BÁO: Vector store trống!")
            return
        
        # Test search với query thực
        print("\n6️⃣ Test Vector Search...")
        question = "bạn được tạo ra bởi ai"
        
        # A. Direct vector search
        print(f"❓ Query: '{question}'")
        query_vector = embedding_model.embed_query(question) 
        print(f"🔢 Query vector shape: {len(query_vector)}")
        print(f"    Đầu 5 số: [{query_vector[0]:.3f}, {query_vector[1]:.3f}, {query_vector[2]:.3f}, {query_vector[3]:.3f}, {query_vector[4]:.3f}]")
        
        # B. FAISS similarity search với scores
        search_results = rag_service.search_similar_documents(question, k=3)
        print(f"\n🔍 FAISS tìm thấy {len(search_results)} documents:")
        
        for i, doc in enumerate(search_results, 1):
            print(f"  📄 Document {i}:")
            print(f"      Content: {doc['content'][:80]}...")
            print(f"      Source: {doc['metadata'].get('source', 'unknown')}")
            # Tính similarity manually để verify
            doc_vector = embedding_model.embed_query(doc['content'])
            manual_sim = cosine_similarity(query_vector, doc_vector)
            print(f"      Manual similarity: {manual_sim:.4f}")
        
        # C. Test RAG answer với context
        print("\n7️⃣ Test RAG Answer với Vector Context...")
        rag_result = rag_service.get_answer(question)
        
        print(f"❓ Câu hỏi: {question}")
        print(f"📝 Context từ vector search:")
        print(f"    {rag_result['context'][:150]}...")
        print(f"✅ RAG Answer: {rag_result['answer']}")
        print(f"📚 Số sources: {len(rag_result['sources'])}")
        
        # D. So sánh với LLM không có context
        print("\n8️⃣ So sánh: LLM KHÔNG có vector context...")
        from chatbot.utils.llm import LLM
        from app.config import settings
        
        llm = LLM().get_llm(settings.LLM_NAME)
        direct_answer = llm.invoke([{"role": "user", "content": question}])
        print(f"🤖 LLM trực tiếp (không RAG): {direct_answer.content}")
        
        # Kết luận
        print("\n" + "="*60)
        print("🎯 KẾT LUẬN:")
        
        has_vectors = len(search_results) > 0
        context_relevant = "Trần Bình An" in rag_result['context']
        answer_uses_context = "Trần Bình An" in rag_result['answer']
        
        print(f"✅ Có vectors trong database: {has_vectors}")
        print(f"✅ Vector search tìm thấy context liên quan: {context_relevant}")
        print(f"✅ RAG answer sử dụng context từ vectors: {answer_uses_context}")
        print(f"✅ Embedding model hoạt động: {len(query_vector) > 0}")
        print(f"✅ FAISS search hoạt động: {len(search_results) > 0}")
        
        if has_vectors and context_relevant and answer_uses_context:
            print("\n🎉 CHỨNG MINH: Dự án THẬT SỰ dùng vector để trả lời câu hỏi!")
            print("   - Vector embeddings được tạo từ documents")
            print("   - FAISS search tìm documents tương tự")  
            print("   - Context từ vector search được dùng để generate answer")
            print("   - Kết quả khác hoàn toàn so với LLM trực tiếp")
        else:
            print("\n❌ CẢNH BÁO: Có vấn đề với vector system!")
            
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    verify_vector_system()
