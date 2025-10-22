# 🔧 HƯỚNG DẪN THIẾT LẬP .ENV CHO PRODUCTION

## 📋 Tạo file .env của bạn

**Bước 1:** Copy file env_example.txt thành .env:

```bash
copy env_example.txt .env
```

**Bước 2:** Chỉnh sửa file .env với thông tin thực của bạn:

```env
# File .env - Cấu hình Production cho Zalo Bot với RAG

# API Keys - BẮT BUỘC: Thay đổi các giá trị này
API_KEY=your-api-key-here
SECRET_KEY=your-jwt-secret-key-here

# Security
ALLOW_ORIGINS=["*"]

# App Configuration
TITLE_APP=Zalo Bot RAG API
VERSION_APP=v1

# Database (MySQL) - Thay đổi theo database của bạn
HOST=localhost
USER=root
PASSWORD=your-db-password
DATABASE=zalo_bot_db

# 📱 ZALO BOT CONFIGURATION - BẮT BUỘC
BOT_TOKEN=your-zalo-bot-token-here
WEBHOOK_SECRET=your-webhook-secret-here
PUBLIC_BASE_URL=https://your-domain.com

# 🤖 AI CONFIGURATION
API_KEY_GOOGLE=your-google-ai-api-key-here
GOOGLE_LLM=gemini-2.5-flash-lite

# 💰 OPENAI CONFIGURATION (Cho embedding chất lượng cao)
KEY_API_GPT=your-openai-api-key-here
OPENAI_LLM=gpt-4

# 🚀 RAG CONFIGURATION
LLM_NAME=gemini
NUM_DOC=5
VECTOR_STORE_PATH=vector_storage

# 🎯 EMBEDDING MODEL CHOICE - CHỌN 1 TRONG 2

# OPTION 1: OpenAI Embeddings (KHUYẾN NGHỊ)
EMBEDDING_MODEL_NAME=openai
OPENAI_EMBEDDING_MODEL=text-embedding-ada-002

# OPTION 2: Google Embeddings (MIỄN PHÍ)
# EMBEDDING_MODEL_NAME=google
# GOOGLE_EMBEDDING_MODEL=models/embedding-001

# 📄 TEXT PROCESSING CONFIGURATION
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# 🔍 VECTOR SEARCH CONFIGURATION
FAISS_FETCH_K=20
```

---

## 🎯 HƯỚNG DẪN CHỌN EMBEDDING MODEL

### 🥇 **Option 1: OpenAI (KHUYẾN NGHỊ)**

```env
EMBEDDING_MODEL_NAME=openai
OPENAI_EMBEDDING_MODEL=text-embedding-ada-002
KEY_API_GPT=sk-your-openai-api-key-here
```

**Ưu điểm:**

- ✅ Chất lượng embedding tốt nhất
- ✅ Xử lý tiếng Việt rất tốt
- ✅ Nhanh và ổn định
- ✅ Phù hợp production

**Chi phí:**

- 💰 ~$0.0001/1K tokens (rất rẻ)
- 📊 Ví dụ: 1000 trang văn bản ~ $1-2

**Cách lấy API key:**

1. Truy cập: https://platform.openai.com/api-keys
2. Tạo API key mới
3. Copy và paste vào KEY_API_GPT

### 🥈 **Option 2: Google (MIỄN PHÍ)**

```env
EMBEDDING_MODEL_NAME=google
GOOGLE_EMBEDDING_MODEL=models/embedding-001
API_KEY_GOOGLE=your-google-ai-api-key-here
```

**Ưu điểm:**

- ✅ Hoàn toàn miễn phí
- ✅ Tích hợp tốt với Gemini
- ✅ Chất lượng tốt
- ✅ Phù hợp development và production

**Cách lấy API key:**

1. Truy cập: https://makersuite.google.com/app/apikey
2. Tạo API key mới
3. Copy và paste vào API_KEY_GOOGLE

---

## 🚀 **KHUYẾN NGHỊ SETUP**

### Cho **Production/Commercial:**

```env
EMBEDDING_MODEL_NAME=openai
KEY_API_GPT=sk-your-openai-key
```

### Cho **Development/Testing:**

```env
EMBEDDING_MODEL_NAME=google
API_KEY_GOOGLE=your-google-key
```

### Cho **Demo/POC:**

```env
EMBEDDING_MODEL_NAME=google
API_KEY_GOOGLE=your-google-key
```

---

## ⚠️ **QUAN TRỌNG**

### ❌ **KHÔNG nên dùng:**

```env
EMBEDDING_MODEL_NAME=sentence-transformers
```

**Lý do:** Chậm, tốn RAM, chất lượng thấp hơn, không phù hợp production.

### ✅ **NÊN dùng:**

- **OpenAI** cho chất lượng tốt nhất
- **Google** cho miễn phí với chất lượng tốt

---

## 🔧 **TEST SETUP**

Sau khi cấu hình .env, test embedding model:

```bash
# Kích hoạt venv
.\.venv\Scripts\activate

# Chạy server
python run_api.py

# Test health check
curl http://localhost:3000/api/v1/zalo-bot/health
```

Kết quả sẽ hiển thị:

```json
{
  "status": "healthy",
  "services": {
    "zalo_bot": "operational",
    "rag": "operational"
  },
  "config": {
    "llm_name": "gemini",
    "embedding_model": "openai", // hoặc "google"
    "webhook_configured": true
  }
}
```

---

## 📊 **SO SÁNH CHI TIẾT**

| Feature        | OpenAI          | Google      | Sentence-Transformers |
| -------------- | --------------- | ----------- | --------------------- |
| **Chất lượng** | ⭐⭐⭐⭐⭐      | ⭐⭐⭐⭐    | ⭐⭐⭐                |
| **Tiếng Việt** | ⭐⭐⭐⭐⭐      | ⭐⭐⭐⭐    | ⭐⭐                  |
| **Tốc độ**     | ⭐⭐⭐⭐⭐      | ⭐⭐⭐⭐    | ⭐⭐                  |
| **Chi phí**    | ~$1-2/1000 docs | Miễn phí    | Miễn phí              |
| **Setup**      | Cần API key     | Cần API key | Không cần             |
| **Production** | ✅ Tuyệt vời    | ✅ Tốt      | ❌ Không nên          |

---

## 🎯 **KẾT LUẬN**

**Cho hầu hết các use cases:** Sử dụng **Google Embeddings** (miễn phí, chất lượng tốt)

**Cho production quan trọng:** Sử dụng **OpenAI Embeddings** (chất lượng tốt nhất)

**Tránh:** sentence-transformers (chậm, không phù hợp production)
