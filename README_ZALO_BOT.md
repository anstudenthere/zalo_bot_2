# Zalo Bot với RAG System - Python FastAPI

## Mô tả

Dự án chuyển đổi từ Node.js sang Python FastAPI để tạo Zalo Bot tích hợp RAG (Retrieval-Augmented Generation) system.

## Tính năng chính

### 🤖 Zalo Bot

- ✅ Webhook handler cho Zalo Bot API
- ✅ Hệ thống sticker với emotion detection
- ✅ Xử lý tin nhắn dài (auto-split)
- ✅ Google Gemini AI integration
- ✅ Error handling với fallback

### 📚 RAG System

- ✅ Vector storage với FAISS
- ✅ Document processing (TXT, PDF, DOCX)
- ✅ Embedding với Sentence Transformers
- ✅ Context retrieval cho AI responses
- ✅ Vector management (upload, reset)

### 🔧 API Endpoints

#### Zalo Bot Endpoints

- `POST /api/v1/zalo-bot/webhook` - Webhook nhận tin nhắn từ Zalo
- `POST /api/v1/zalo-bot/send-message` - Gửi tin nhắn test
- `POST /api/v1/zalo-bot/send-sticker` - Gửi sticker test
- `GET /api/v1/zalo-bot/stickers` - Danh sách stickers
- `GET /api/v1/zalo-bot/health` - Health check

#### RAG Management Endpoints

- `POST /api/v1/zalo-bot/upload-document` - Upload file để tạo vector
- `POST /api/v1/zalo-bot/reset-vectors` - Reset/xóa tất cả vectors
- `GET /api/v1/zalo-bot/vector-info` - Thông tin vector store
- `POST /api/v1/zalo-bot/search-documents` - Tìm kiếm documents
- `POST /api/v1/zalo-bot/ask-rag` - Test hỏi đáp với RAG

## Cài đặt

### 1. Cài đặt dependencies

```bash
# Kích hoạt môi trường ảo
.\.venv\Scripts\activate

# Cài đặt packages
pip install -r requirements.txt
```

### 2. Cấu hình file .env

Tạo file `.env` với các biến sau:

```env
# API Keys
API_KEY=your-api-key-here
SECRET_KEY=your-secret-key-here

# Security
ALLOW_ORIGINS=["*"]

# App Configuration
TITLE_APP=Zalo Bot RAG API
VERSION_APP=v1

# Database (MySQL)
HOST=localhost
USER=your-db-user
PASSWORD=your-db-password
DATABASE=your-database-name

# Zalo Bot Configuration
BOT_TOKEN=your-zalo-bot-token
WEBHOOK_SECRET=your-webhook-secret
PUBLIC_BASE_URL=https://your-domain.com

# Google AI Configuration
API_KEY_GOOGLE=your-google-ai-api-key
GOOGLE_LLM=gemini-2.5-flash-lite

# OpenAI Configuration (optional)
KEY_API_GPT=your-openai-api-key
OPENAI_LLM=gpt-4

# RAG Configuration
LLM_NAME=gemini
NUM_DOC=5
VECTOR_STORE_PATH=vector_storage
```

### 3. Chạy ứng dụng

```bash
python run_api.py
```

Server sẽ chạy tại: http://localhost:60074

## Cấu trúc dự án

```
├── app/
│   ├── config.py              # Cấu hình ứng dụng
│   ├── main.py               # FastAPI app chính
│   ├── routers/
│   │   ├── zalo_bot.py       # Router cho Zalo Bot
│   │   ├── auth.py           # Authentication
│   │   ├── base.py           # Base endpoints
│   │   └── file_upload.py    # File upload
│   ├── services/
│   │   ├── zalo_bot.py       # Zalo Bot Service
│   │   └── rag_service.py    # RAG Service
│   ├── security/
│   │   └── security.py       # Security utilities
│   └── models/               # Pydantic models
├── chatbot/
│   ├── services/
│   │   ├── files_chat_agent.py    # RAG Chat Agent
│   │   └── service_manager.py     # Embedding Service Manager
│   └── utils/
│       ├── llm.py            # LLM utilities
│       ├── retriever.py      # Document retriever
│       ├── answer_generator.py    # Answer generation
│       └── custom_prompt.py  # Custom prompts
├── vector_storage/           # Vector store files
├── requirements.txt          # Dependencies
└── server.js                # Node.js reference
```

## Sử dụng

### 1. Upload tài liệu để tạo vector

```bash
curl -X POST "http://localhost:60074/api/v1/zalo-bot/upload-document" \
  -H "Authorization: Bearer your-api-key" \
  -F "file=@document.pdf"
```

### 2. Test RAG system

```bash
curl -X POST "http://localhost:60074/api/v1/zalo-bot/ask-rag" \
  -H "Authorization: Bearer your-api-key" \
  -d "question=Câu hỏi của bạn"
```

### 3. Reset vector store

```bash
curl -X POST "http://localhost:60074/api/v1/zalo-bot/reset-vectors" \
  -H "Authorization: Bearer your-api-key"
```

### 4. Cấu hình Zalo Webhook

Đăng ký webhook URL với Zalo:

```
POST https://bot-api.zapps.me/bot{BOT_TOKEN}/setWebhook
{
  "url": "https://your-domain.com/api/v1/zalo-bot/webhook",
  "secret_token": "your-webhook-secret"
}
```

## Tính năng chuyển đổi từ Node.js

### ✅ Đã chuyển đổi:

1. **Zalo Bot Framework** → Python httpx + FastAPI
2. **Google Gemini Integration** → google-generativeai package
3. **Sticker System** → Mapping emotions với sticker IDs
4. **Message Processing** → Split long messages, typing indicator
5. **Error Handling** → Try-catch với fallback mechanisms
6. **Webhook Authentication** → Header validation

### 🆕 Tính năng mới (RAG):

1. **Vector Storage** → FAISS với sentence-transformers
2. **Document Processing** → TXT, PDF, DOCX support
3. **Context Retrieval** → Intelligent document search
4. **RAG Integration** → Context-aware AI responses
5. **Vector Management** → Upload, reset, search APIs

## API Documentation

Sau khi chạy server, truy cập:

- Swagger UI: http://localhost:60074/api/v1/docs
- ReDoc: http://localhost:60074/api/v1/redoc

## Logs và Debugging

Application sử dụng Python logging để debug:

- INFO level cho hoạt động bình thường
- ERROR level cho lỗi và exceptions
- Logs webhook payloads và AI responses

## Troubleshooting

### 1. Lỗi import modules

```bash
# Cài đặt lại dependencies
pip install -r requirements.txt --force-reinstall
```

### 2. Vector store không hoạt động

```bash
# Reset vector store
curl -X POST "http://localhost:60074/api/v1/zalo-bot/reset-vectors" \
  -H "Authorization: Bearer your-api-key"
```

### 3. Google AI API errors

- Kiểm tra API_KEY_GOOGLE trong file .env
- Verify Google AI API quota

### 4. Zalo webhook không nhận

- Kiểm tra BOT_TOKEN và WEBHOOK_SECRET
- Verify PUBLIC_BASE_URL accessible từ internet
- Check webhook registration với Zalo

## Performance Notes

- RAG system sử dụng FAISS cho vector search nhanh
- Message processing có rate limiting để tránh spam
- Sentence transformers cache models locally
- Vector store persistence với local files

## Dependencies chính

- **FastAPI**: Web framework
- **httpx**: HTTP client cho Zalo API
- **google-generativeai**: Google Gemini integration
- **langchain**: RAG framework
- **faiss-cpu**: Vector similarity search
- **sentence-transformers**: Text embeddings
- **PyPDF2, python-docx**: Document processing
