# File cấu hình chung cho ứng dụng

import os
from dotenv import load_dotenv

# Load các biến môi trường từ file .env
load_dotenv()


class Settings:
    # SETTING
    DIR_ROOT = os.path.dirname(os.path.abspath(".env"))
    
    # API KEY
    API_KEY = os.environ.get("API_KEY")
    SECRET_KEY = os.environ.get("SECRET_KEY")
    
    # SECURITY
    ALLOW_ORIGINS = os.environ["ALLOW_ORIGINS"]

    # TITLE
    TITLE_APP = os.environ["TITLE_APP"]
    VERSION_APP = os.environ["VERSION_APP"]
    

    # DB - MySQL Settings (Không còn sử dụng - đã chuyển sang SQLite)
    # HOST = os.environ.get("HOST", "")
    # USER = os.environ.get("USER", "")
    # PASSWORD = os.environ.get("PASSWORD", "")
    # DATABASE = os.environ.get("DATABASE", "")
    
    # SQLite sử dụng file database local, không cần config connection
    
    # Zalo Bot Configuration
    BOT_TOKEN = os.environ.get("BOT_TOKEN")
    WEBHOOK_SECRET = os.environ.get("WEBHOOK_SECRET")
    PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL")
    
    # Google AI Configuration
    KEY_API_GOOGLE = os.environ.get("API_KEY_GOOGLE")
    GOOGLE_LLM = os.environ.get("GOOGLE_LLM", "gemini-2.5-flash-lite")
    
    
    # OpenAI Configuration (existing)
    KEY_API_GPT = os.environ.get("KEY_API_GPT")
    OPENAI_LLM = os.environ.get("OPENAI_LLM", "gpt-4")
    
    # RAG Configuration
    LLM_NAME = os.environ.get("LLM_NAME", "gemini")
    NUM_DOC = os.environ.get("NUM_DOC", "5")
    VECTOR_STORE_PATH = os.environ.get("VECTOR_STORE_PATH", "vector_storage")
    
    # Embedding Models Configuration - CHỈ API-BASED MODELS
    # 📝 BẮT BUỘC PHẢI CÓ TRONG .ENV - KHÔNG CÓ DEFAULT OFFLINE
    EMBEDDING_MODEL_NAME = os.environ.get("EMBEDDING_MODEL_NAME")
    
    # OpenAI Embedding Model - KHUYẾN NGHỊ
    OPENAI_EMBEDDING_MODEL = os.environ.get("OPENAI_EMBEDDING_MODEL", "text-embedding-ada-002")
    
    # Google Embedding Model - MIỄN PHÍ
    GOOGLE_EMBEDDING_MODEL = os.environ.get("GOOGLE_EMBEDDING_MODEL", "models/embedding-001")
    
    # ⚠️ Sentence Transformers - CHỈ CHO TEST (KHÔNG KHUYẾN NGHỊ)
    SENTENCE_TRANSFORMERS_MODEL = os.environ.get("SENTENCE_TRANSFORMERS_MODEL", "all-MiniLM-L6-v2")
    
    # Text Splitter Configuration - Cấu hình chia nhỏ documents
    CHUNK_SIZE = int(os.environ.get("CHUNK_SIZE", "1000"))
    CHUNK_OVERLAP = int(os.environ.get("CHUNK_OVERLAP", "200"))
    
    # FAISS Configuration - Cấu hình FAISS vector search
    FAISS_FETCH_K = int(os.environ.get("FAISS_FETCH_K", "20"))
    
    # Chat Context Configuration - Số lượng tin nhắn lưu trữ cho context
    CONTEXT_CHAT = int(os.environ.get("CONTEXT_CHAT", "20"))


settings = Settings()
