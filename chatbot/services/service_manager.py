try:
    from langchain_community.embeddings import SentenceTransformerEmbeddings
except ImportError:
    SentenceTransformerEmbeddings = None

try:
    from langchain_openai import OpenAIEmbeddings
except ImportError:
    OpenAIEmbeddings = None
    
try:
    from langchain_google_genai import GoogleGenerativeAIEmbeddings
except ImportError:
    GoogleGenerativeAIEmbeddings = None

from app.config import settings


class ServiceManager:
    """
    Service Manager để quản lý các embedding models
    
    NOTE: CHỈ SỬ DỤNG API-BASED MODELS (OpenAI, Google) - KHÔNG DÙNG OFFLINE
    Tất cả model names và configurations được load từ file .env
    """
    
    def __init__(self):
        self._embedding_models = {}
    
    def get_embedding_model(self, model_name: str):
        """
        Lấy embedding model theo tên - CHỈ API-BASED MODELS
        
        Args:
            model_name (str): Tên model từ settings.EMBEDDING_MODEL_NAME
            
        Returns:
            LangChain Embedding model instance
            
        Note:
            - openai: Sử dụng settings.OPENAI_EMBEDDING_MODEL (KHUYẾN NGHỊ)
            - google: Sử dụng settings.GOOGLE_EMBEDDING_MODEL (MIỄN PHÍ)
            - sentence-transformers: Chỉ dùng khi test (CHẬM)
        """
        # 📝 VALIDATION: BẮT BUỘC PHẢI CÓ EMBEDDING_MODEL_NAME TRONG .ENV
        if not model_name:
            raise ValueError(
                "EMBEDDING_MODEL_NAME not found in .env file. "
                "Please add one of these lines to your .env file:\n"
                "EMBEDDING_MODEL_NAME=openai  (recommended)\n"
                "EMBEDDING_MODEL_NAME=google  (free)"
            )
        
        if model_name in self._embedding_models:
            return self._embedding_models[model_name]
        
        if model_name == "openai":
            if OpenAIEmbeddings is None:
                raise ImportError("langchain_openai required for OpenAI embeddings. Install: pip install langchain-openai")
            
            # Kiểm tra API key
            if not settings.KEY_API_GPT:
                raise ValueError("KEY_API_GPT not found in .env file. Please add your OpenAI API key.")
            
            model = OpenAIEmbeddings(
                openai_api_key=settings.KEY_API_GPT,
                model=settings.OPENAI_EMBEDDING_MODEL  # 📝 LOAD TỪ .ENV: text-embedding-ada-002
            )
            
        elif model_name == "google":
            if GoogleGenerativeAIEmbeddings is None:
                raise ImportError("langchain_google_genai required for Google embeddings. Install: pip install langchain-google-genai")
            
            # Kiểm tra API key (sửa tên biến cho đúng)
            if not settings.KEY_API_GOOGLE:
                raise ValueError("API_KEY_GOOGLE not found in .env file. Please add your Google AI API key.")
            
            model = GoogleGenerativeAIEmbeddings(
                google_api_key=settings.KEY_API_GOOGLE,
                model=settings.GOOGLE_EMBEDDING_MODEL  # 📝 BẮT BUỘC: models/embedding-001
            )
            
        elif model_name == "sentence-transformers":
            # ⚠️ CHỈ DÙNG KHI TEST - KHÔNG KHUYẾN NGHỊ CHO PRODUCTION
            if SentenceTransformerEmbeddings is None:
                raise ImportError("langchain_community required for SentenceTransformer embeddings. Install: pip install langchain-community")
            
            model = SentenceTransformerEmbeddings(
                model_name=settings.SENTENCE_TRANSFORMERS_MODEL  # 📝 LOAD TỪ .ENV: all-MiniLM-L6-v2
            )
            
        else:
            # 📝 KHÔNG CÓ DEFAULT - BẮT BUỘC PHẢI CHỌN TRONG .ENV
            raise ValueError(
                f"Invalid embedding model '{model_name}'. "
                "Please set EMBEDDING_MODEL_NAME in .env to 'openai' or 'google'. "
                "Example: EMBEDDING_MODEL_NAME=openai"
            )
        
        # Cache model để tránh khởi tạo lại
        self._embedding_models[model_name] = model
        return model
