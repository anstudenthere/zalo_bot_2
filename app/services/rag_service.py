import os
import shutil
from typing import List, Dict, Optional
from pathlib import Path
import logging

from langchain_community.vectorstores import FAISS
from langchain_community.document_loaders import TextLoader, PyPDFLoader, Docx2txtLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.schema import Document

from chatbot.services.files_chat_agent import FilesChatAgent
from chatbot.services.service_manager import ServiceManager
from app.config import settings

# Thiết lập logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class RAGService:
    """
    Service quản lý RAG system: tạo vector store, upload file, truy xuất thông tin
    """
    
    def __init__(self):
        """
        Khởi tạo RAG Service
        
        📝 NOTE: TẤT CẢ CẤU HÌNH ĐƯỢC LOAD TỪ FILE .ENV
        """
        # 📝 Vector store path từ .env (mặc định: vector_storage)
        self.vector_store_path = settings.VECTOR_STORE_PATH
        
        # 📝 Embedding model name từ .env (mặc định: sentence-transformers)
        self.embedding_model_name = settings.EMBEDDING_MODEL_NAME
        
        # Khởi tạo service manager và embedding model
        self.service_manager = ServiceManager()
        self.embedding_model = self.service_manager.get_embedding_model(self.embedding_model_name)
        
        # 📝 Text splitter configuration từ .env
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,      # 📝 LOAD TỪ .ENV (mặc định: 1000)
            chunk_overlap=settings.CHUNK_OVERLAP, # 📝 LOAD TỪ .ENV (mặc định: 200)
            length_function=len,
        )
        
        # 📝 Số documents trả về từ .env
        self.num_doc = settings.NUM_DOC
        
        # Khởi tạo vector store nếu chưa có
        self._initialize_vector_store()
        
        # Khởi tạo chat agent
        self.chat_agent = None
        self._initialize_chat_agent()
    
    def _initialize_vector_store(self):
        """Khởi tạo vector store nếu chưa tồn tại"""
        try:
            # Kiểm tra xem vector store có file index.faiss không
            index_file = os.path.join(self.vector_store_path, "index.faiss")
            
            if os.path.exists(index_file):
                # Load existing vector store
                self.vector_store = FAISS.load_local(
                    self.vector_store_path, 
                    self.embedding_model,
                    allow_dangerous_deserialization=True
                )
                logger.info(f"✅ Loaded existing vector store from {self.vector_store_path}")
            else:
                # Tạo thư mục nếu chưa có
                os.makedirs(self.vector_store_path, exist_ok=True)
                
                # Tạo vector store mới với document dummy
                dummy_docs = [
                    Document(
                        page_content="Đây là document khởi tạo cho RAG system. Bạn có thể upload thêm file để cải thiện chất lượng trả lời.", 
                        metadata={"source": "system_init", "type": "dummy"}
                    )
                ]
                self.vector_store = FAISS.from_documents(dummy_docs, self.embedding_model)
                
                # Lưu vector store
                self.vector_store.save_local(self.vector_store_path)
                logger.info(f"✅ Created new vector store at {self.vector_store_path}")
                logger.info("📝 Upload documents via /api/v1/zalo-bot/upload-document to improve RAG quality")
                
        except Exception as e:
            logger.error(f"❌ Error initializing vector store: {e}")
            try:
                # Thử tạo vector store mới nếu có lỗi
                os.makedirs(self.vector_store_path, exist_ok=True)
                dummy_docs = [
                    Document(
                        page_content="RAG system emergency fallback document.", 
                        metadata={"source": "emergency_init"}
                    )
                ]
                self.vector_store = FAISS.from_documents(dummy_docs, self.embedding_model)
                self.vector_store.save_local(self.vector_store_path)
                logger.info(f"✅ Created emergency vector store at {self.vector_store_path}")
            except Exception as fatal_error:
                logger.error(f"💥 FATAL: Cannot create vector store: {fatal_error}")
                raise fatal_error
    
    def _initialize_chat_agent(self):
        """Khởi tạo chat agent"""
        try:
            self.chat_agent = FilesChatAgent(self.vector_store_path)
            logger.info("Chat agent initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing chat agent: {e}")
    
    def load_document(self, file_path: str) -> List[Document]:
        """
        Load document từ file
        
        Args:
            file_path (str): Đường dẫn đến file
            
        Returns:
            List[Document]: Danh sách documents
        """
        file_extension = Path(file_path).suffix.lower()
        
        try:
            if file_extension == '.txt':
                loader = TextLoader(file_path, encoding='utf-8')
            elif file_extension == '.pdf':
                loader = PyPDFLoader(file_path)
            elif file_extension in ['.docx', '.doc']:
                loader = Docx2txtLoader(file_path)
            else:
                # Thử load như text file
                loader = TextLoader(file_path, encoding='utf-8')
            
            documents = loader.load()
            logger.info(f"Loaded {len(documents)} documents from {file_path}")
            return documents
            
        except Exception as e:
            logger.error(f"Error loading document {file_path}: {e}")
            return []
    
    def split_documents(self, documents: List[Document]) -> List[Document]:
        """
        Chia nhỏ documents thành chunks
        
        Args:
            documents (List[Document]): Danh sách documents
            
        Returns:
            List[Document]: Danh sách chunks
        """
        try:
            chunks = self.text_splitter.split_documents(documents)
            logger.info(f"Split {len(documents)} documents into {len(chunks)} chunks")
            return chunks
        except Exception as e:
            logger.error(f"Error splitting documents: {e}")
            return documents
    
    def add_documents_to_vector_store(self, documents: List[Document]) -> bool:
        """
        Thêm documents vào vector store
        
        Args:
            documents (List[Document]): Danh sách documents
            
        Returns:
            bool: True nếu thành công
        """
        try:
            if not documents:
                logger.warning("No documents to add")
                return False
            
            # Chia nhỏ documents
            chunks = self.split_documents(documents)
            
            if not chunks:
                logger.warning("No chunks created")
                return False
            
            # Thêm vào vector store
            self.vector_store.add_documents(chunks)
            
            # Lưu vector store
            self.vector_store.save_local(self.vector_store_path)
            
            logger.info(f"Added {len(chunks)} chunks to vector store")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {e}")
            return False
    
    def upload_file(self, file_path: str) -> Dict:
        """
        Upload và xử lý file để thêm vào RAG
        
        Args:
            file_path (str): Đường dẫn đến file
            
        Returns:
            Dict: Kết quả xử lý
        """
        try:
            # Kiểm tra file tồn tại
            if not os.path.exists(file_path):
                return {"error": "File not found", "success": False}
            
            # Load document
            documents = self.load_document(file_path)
            if not documents:
                return {"error": "Failed to load document", "success": False}
            
            # Thêm vào vector store
            success = self.add_documents_to_vector_store(documents)
            
            if success:
                # Reinitialize chat agent với vector store mới
                self._initialize_chat_agent()
                
                return {
                    "success": True,
                    "message": f"File {os.path.basename(file_path)} uploaded and processed successfully",
                    "documents_count": len(documents)
                }
            else:
                return {"error": "Failed to add documents to vector store", "success": False}
                
        except Exception as e:
            logger.error(f"Error uploading file {file_path}: {e}")
            return {"error": str(e), "success": False}
    
    def reset_vector_store(self) -> Dict:
        """
        Reset vector store (xóa tất cả dữ liệu)
        
        Returns:
            Dict: Kết quả reset
        """
        try:
            # Xóa thư mục vector store
            if os.path.exists(self.vector_store_path):
                shutil.rmtree(self.vector_store_path)
                logger.info(f"Removed vector store directory: {self.vector_store_path}")
            
            # Tạo lại vector store
            self._initialize_vector_store()
            
            # Reinitialize chat agent
            self._initialize_chat_agent()
            
            return {
                "success": True,
                "message": "Vector store reset successfully"
            }
            
        except Exception as e:
            logger.error(f"Error resetting vector store: {e}")
            return {"error": str(e), "success": False}
    
    def get_vector_store_info(self) -> Dict:
        """
        Lấy thông tin về vector store
        
        Returns:
            Dict: Thông tin vector store
        """
        try:
            if hasattr(self.vector_store, 'index') and self.vector_store.index:
                total_vectors = self.vector_store.index.ntotal
            else:
                total_vectors = 0
            
            return {
                "total_vectors": total_vectors,
                "vector_store_path": self.vector_store_path,
                "exists": os.path.exists(self.vector_store_path)
            }
            
        except Exception as e:
            logger.error(f"Error getting vector store info: {e}")
            return {"error": str(e)}
    
    def search_similar_documents(self, query: str, k: int = 5) -> List[Dict]:
        """
        Tìm kiếm documents tương tự
        
        Args:
            query (str): Câu hỏi
            k (int): Số lượng documents trả về
            
        Returns:
            List[Dict]: Danh sách documents
        """
        try:
            docs = self.vector_store.similarity_search(query, k=k)
            
            result = []
            for doc in docs:
                result.append({
                    "content": doc.page_content,
                    "metadata": doc.metadata
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error searching similar documents: {e}")
            return []
    
    def get_answer(self, question: str, chat_context: str = None) -> Dict:
        """
        Lấy câu trả lời từ RAG system với chat context
        
        Args:
            question (str): Câu hỏi
            chat_context (str, optional): Context từ lịch sử chat
            
        Returns:
            Dict: Câu trả lời và context
        """
        try:
            if not self.chat_agent:
                return {
                    "answer": "RAG system chưa được khởi tạo.",
                    "chat_context": chat_context or "",
                    "rag_context": "",
                    "sources": []
                }
            
            # Lấy documents tương tự để có RAG context TRƯỚC khi gọi workflow
            similar_docs = self.search_similar_documents(question, k=int(self.num_doc))
            rag_context = "\n\n".join([doc["content"] for doc in similar_docs])
            
            # Sử dụng workflow để tạo câu trả lời với chat context và rag context riêng biệt
            workflow = self.chat_agent.get_workflow()
            app = workflow.compile()
            
            # Input state với question, chat_context và rag_context riêng biệt
            input_state = {
                "question": question, 
                "chat_context": chat_context or "",
                "rag_context": rag_context
            }
            
            # Chạy workflow
            result = app.invoke(input_state)
            # ✅ FIXED: Workflow RAG nhận chat context và RAG context riêng biệt
            return {
                "answer": result.get("generation", "Không thể tạo câu trả lời."),
                "chat_context": chat_context or "",
                "rag_context": rag_context,
                "sources": similar_docs
            }
            
        except Exception as e:
            logger.error(f"Error getting answer from RAG: {e}")
            return {
                "answer": "Có lỗi xảy ra khi xử lý câu hỏi.",
                "chat_context": chat_context or "",
                "rag_context": "",
                "sources": []
            }
