# 🚀 HƯỚNG DẪN DEPLOY ZALO BOT RAG LÊN RAILWAY

## 📋 Tổng quan

Hướng dẫn chi tiết từng bước để deploy dự án Zalo Bot RAG lên Railway với MySQL database. Sau khi deploy thành công, bạn chỉ cần chạy lệnh `python run_api.py --register-webhook` để bot hoạt động.

## 🎯 Tại sao chọn Railway?

- ✅ **Miễn phí $5/tháng credit** - đủ cho bot nhỏ đến trung bình
- ✅ **Hỗ trợ Docker & Python** - deploy dễ dàng
- ✅ **MySQL database miễn phí** - tương thích hoàn toàn với code hiện tại
- ✅ **Auto deployments** - tự động deploy từ GitHub
- ✅ **Persistent storage** - lưu trữ vector database an toàn
- ✅ **Custom domains** - domain chuyên nghiệp miễn phí
- ✅ **Không sleep mode** - bot luôn sẵn sàng 24/7

---

## 🚀 HƯỚNG DẪN DEPLOY CHI TIẾT

### BƯỚC 1: CHUẨN BỊ TÀI KHOẢN VÀ GITHUB

#### 1.1 Tạo tài khoản Railway

1. Truy cập [railway.app](https://railway.app)
2. Đăng ký bằng **GitHub account** (khuyến nghị)
3. Verify email nếu được yêu cầu
4. Có $5 miễn phí mỗi tháng cho tài khoản mới

#### 1.2 Chuẩn bị GitHub Repository

1. Push toàn bộ code dự án lên GitHub repository
2. Đảm bảo có các files quan trọng: `run_api.py`, `requirements.txt`, `Dockerfile`
3. Repository có thể public hoặc private (Railway đều hỗ trợ)

### BƯỚC 2: CẤU HÌNH FILES CHO RAILWAY

#### 2.1 Tạo file `railway.json` (tùy chọn nhưng khuyến nghị)

Tạo file `railway.json` tại thư mục gốc:

```json
{
  "build": {
    "builder": "dockerfile"
  },
  "deploy": {
    "restartPolicyType": "always",
    "healthcheckPath": "/api/v1/",
    "healthcheckTimeout": 100
  }
}
```

#### 2.2 Cập nhật Dockerfile cho Railway

Kiểm tra và cập nhật `Dockerfile`:

```dockerfile
# Dockerfile tối ưu cho Railway
FROM python:3.10-slim

# Cài đặt dependencies system cần thiết
RUN apt-get update && apt-get install -y \
    build-essential \
    pkg-config \
    default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy requirements và cài đặt dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Copy toàn bộ source code
COPY . .

# Tạo thư mục vector_storage nếu chưa có
RUN mkdir -p vector_storage

# Expose port
EXPOSE 3000

# Command để chạy app với production settings
CMD ["python", "run_api.py", "--host", "0.0.0.0", "--port", "3000", "--no-reload"]
```

#### 2.3 Kiểm tra file requirements.txt

Đảm bảo file `requirements.txt` có đầy đủ dependencies. Nếu chưa có MySQL connector, thêm vào:

```txt
# Thêm vào requirements.txt nếu chưa có
mysql-connector-python==9.3.0
# hoặc
PyMySQL==1.1.0
```

### BƯỚC 3: DEPLOY LÊN RAILWAY

#### 3.1 Tạo Project mới

1. Đăng nhập Railway dashboard
2. Click **"New Project"**
3. Chọn **"Deploy from GitHub repo"**
4. Authorize Railway truy cập GitHub nếu chưa có
5. Chọn repository dự án của bạn
6. Railway sẽ tự động detect Dockerfile và bắt đầu build

#### 3.2 Thêm MySQL Database

1. Trong Railway project dashboard, click **"New"**
2. Chọn **"Database"** → **"Add MySQL"**
3. Railway sẽ tự động tạo MySQL instance
4. Lấy thông tin connection:
   - Vào MySQL service → **"Connect"** → **"Variables"**
   - Copy các giá trị: `MYSQL_HOST`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE`

### BƯỚC 4: CẤU HÌNH ENVIRONMENT VARIABLES

#### 4.1 Setup Environment Variables

Trong Railway dashboard → vào **Web Service** → **"Variables"**, thêm từng biến:

```env
# FAST API
API_KEY=XXXX
SECRET_KEY=1Iw8487MTvZ6dbNRjblztaxemJs7rS4g6Xwd8tF1zzrw8rhNN4AuAX9DuHgrZ6LMhBmvNsNKFCGXMUgvrX

# App Configuration
ALLOW_ORIGINS=["*"]
TITLE_APP=API DUYVO26
VERSION_APP=v1

# Database - Sử dụng thông tin từ Railway MySQL
HOST=${{MySQL.MYSQL_HOST}}
USER=${{MySQL.MYSQL_USER}}
PASSWORD=${{MySQL.MYSQL_PASSWORD}}
DATABASE=${{MySQL.MYSQL_DATABASE}}
PORT=3306

# Zalo Bot Configuration
BOT_TOKEN=4503564582250866077:IqISXbtxAueMFQOuyDoFSxPmBxnYmwHvCzMMAewEUcGRICvAmPpQjdMYqXUsVGzg
WEBHOOK_SECRET=mykey-abcyxz

# ⚠️ QUAN TRỌNG: PUBLIC_BASE_URL - Sẽ cập nhật sau khi có domain
PUBLIC_BASE_URL=https://your-railway-domain.up.railway.app

# Google AI Configuration
API_KEY_GOOGLE=AIzaSyB-JRnvH_j13LMhLgLxTvwLtd-Y0pF59v0
GOOGLE_LLM=models/gemini-2.0-flash

# OpenAI Configuration

OPENAI_LLM=gpt-5-nano-2025-08-07

# RAG Configuration
LLM_NAME=openai
NUM_DOC=5
VECTOR_STORE_PATH=vector_storage

# Embedding Configuration
EMBEDDING_MODEL_NAME=google
OPENAI_EMBEDDING_MODEL=gpt-5-nano-2025-08-07
SENTENCE_TRANSFORMERS_MODEL=all-MiniLM-L6-v2
GOOGLE_EMBEDDING_MODEL=models/embedding-001

# Text Splitter Configuration
CHUNK_SIZE=1000
CHUNK_OVERLAP=200

# FAISS Configuration
FAISS_FETCH_K=20
CONTEXT_CHAT=20
```

**🔥 LƯU Ý QUAN TRỌNG:**

- Railway có **variable interpolation**: `${{MySQL.MYSQL_HOST}}` sẽ tự động lấy giá trị từ MySQL service
- **PUBLIC_BASE_URL** sẽ được cập nhật ở bước tiếp theo

### BƯỚC 5: LẤY DOMAIN VÀ CẬP NHẬT PUBLIC_BASE_URL

#### 5.1 Lấy Railway domain

1. Trong Railway dashboard → Web Service → **"Settings"** → **"Domains"**
2. Copy domain được generate (dạng: `https://your-project-name-production.up.railway.app`)
3. Hoặc thêm custom domain nếu muốn

#### 5.2 Cập nhật PUBLIC_BASE_URL

1. Quay lại **"Variables"**
2. Sửa biến `PUBLIC_BASE_URL` thành domain thật:

```env
PUBLIC_BASE_URL=https://your-project-name-production.up.railway.app
```

3. **Save** - Railway sẽ tự động redeploy

### BƯỚC 6: KIỂM TRA DEPLOYMENT

#### 6.1 Theo dõi Build Logs

1. Trong Railway dashboard → **"Deployments"**
2. Click vào deployment đang chạy để xem logs
3. Đợi cho đến khi thấy: `🚀 Starting FastAPI server on 0.0.0.0:3000`

#### 6.2 Test API Endpoints

```bash
# Test root endpoint
curl https://your-domain.up.railway.app/api/v1/

# Test health check
curl https://your-domain.up.railway.app/api/v1/health

# Test webhook endpoint
curl https://your-domain.up.railway.app/webhook
```

Phản hồi thành công sẽ có dạng:

```json
{
  "message": "Welcome to API DUYVO26"
}
```

### BƯỚC 7: ĐĂNG KÝ WEBHOOK VỚI ZALO

#### 7.1 Sử dụng lệnh tự động (Khuyến nghị)

Sau khi deployment thành công, chạy lệnh:

```bash
# Sẽ tự động đăng ký webhook với domain đã cấu hình
python run_api.py --register-webhook
```

#### 7.2 Hoặc đăng ký manual

```bash
curl -X POST "https://bot-api.zapps.me/bot4503564582250866077:IqISXbtxAueMFQOuyDoFSxPmBxnYmwHvCzMMAewEUcGRICvAmPpQjdMYqXUsVGzg/setWebhook" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://your-domain.up.railway.app/webhook",
    "secret_token": "mykey-abcyxz"
  }'
```

### BƯỚC 8: KIỂM TRA BOT HOẠT ĐỘNG

#### 8.1 Test gửi tin nhắn đến bot Zalo

1. Mở app Zalo
2. Tìm và nhắn tin cho bot của bạn
3. Kiểm tra logs trong Railway dashboard để xem bot có nhận được tin nhắn không

#### 8.2 Monitor trong Railway

1. **"Metrics"** - Xem CPU, Memory usage
2. **"Logs"** - Theo dõi real-time logs
3. **"Settings"** → **"Environment"** - Kiểm tra tất cả biến môi trường

---

## 🔧 CẤU HÌNH NÂNG CAO

### Thêm Health Check Endpoint

Nếu chưa có, thêm vào `app/main.py`:

```python
from datetime import datetime

@app.get(f"{api_prefix}/health")
async def health_check():
    """Health check endpoint cho Railway"""
    return {
        "status": "healthy",
        "service": "zalo-bot-rag",
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.VERSION_APP,
        "database": "connected" if settings.HOST else "not_configured"
    }
```

### Tối ưu run_api.py cho Production

Cập nhật `run_api.py` để tự động nhận PORT từ environment:

```python
import os

def main():
    parser = argparse.ArgumentParser(description='Chạy FastAPI Server cho Zalo Bot')

    # Railway tự động set PORT, fallback về 3000
    default_port = int(os.environ.get("PORT", 3000))

    parser.add_argument('--port', type=int, default=default_port,
                       help=f'Port để chạy server (default: {default_port})')

    # Production mode cho Railway
    parser.add_argument('--no-reload', action='store_true', default=True,
                       help='Tắt auto-reload (cho production)')

    # ... rest of your code
```

---

## 🔍 XỬ LÝ LỖI THƯỜNG GẶP

### 1. Lỗi Build Docker

**Triệu chứng:** Build failed với lỗi dependencies
**Giải pháp:**

```bash
# Thêm vào Dockerfile
RUN apt-get update && apt-get install -y \
    build-essential \
    pkg-config \
    default-libmysqlclient-dev \
    && rm -rf /var/lib/apt/lists/*
```

### 2. Lỗi kết nối MySQL

**Triệu chứng:** `Can't connect to MySQL server`
**Giải pháp:**

1. Kiểm tra biến `HOST`, `USER`, `PASSWORD`, `DATABASE` đã đúng chưa
2. Đảm bảo sử dụng Railway variable interpolation: `${{MySQL.MYSQL_HOST}}`
3. Kiểm tra MySQL service đã start chưa

### 3. Lỗi Webhook registration

**Triệu chứng:** Webhook registration failed
**Giải pháp:**

1. Kiểm tra `PUBLIC_BASE_URL` đã cập nhật domain thật chưa
2. Đảm bảo domain accessible từ internet
3. Kiểm tra `BOT_TOKEN` và `WEBHOOK_SECRET` đúng chưa

### 4. Lỗi Vector Storage

**Triệu chứng:** Không tìm thấy vector files
**Giải pháp:**

```dockerfile
# Thêm vào Dockerfile
RUN mkdir -p vector_storage
COPY vector_storage/ ./vector_storage/
```

### 5. Lỗi Memory/Timeout

**Triệu chứng:** Out of memory hoặc timeout
**Giải pháp:**

- Giảm `CHUNK_SIZE=500`
- Giảm `FAISS_FETCH_K=10`
- Sử dụng `EMBEDDING_MODEL_NAME=google` thay vì sentence-transformers

---

## 📊 MONITORING VÀ MAINTENANCE

### Railway Dashboard Features

1. **Metrics**: Theo dõi CPU, Memory, Network usage
2. **Logs**: Real-time logs và historical logs
3. **Deployments**: History và rollback capabilities
4. **Variables**: Quản lý environment variables
5. **Settings**: Domain, scaling, integrations

### Alerts và Notifications

1. Setup GitHub webhook để auto-deploy khi push code
2. Theo dõi usage để không vượt quá $5/tháng limit
3. Monitor logs để catch errors sớm

### Backup Strategy

1. **Code**: Luôn keep trên GitHub
2. **Database**: Railway có automatic backups
3. **Vector Storage**: Backup vector files định kỳ

---

## 🎯 CHECKLIST HOÀN THÀNH

- [ ] ✅ Tạo tài khoản Railway và connect GitHub
- [ ] ✅ Push code lên GitHub repository
- [ ] ✅ Deploy từ GitHub lên Railway
- [ ] ✅ Thêm MySQL database
- [ ] ✅ Cấu hình environment variables
- [ ] ✅ Lấy domain và cập nhật PUBLIC_BASE_URL
- [ ] ✅ Test API endpoints
- [ ] ✅ Đăng ký webhook với Zalo
- [ ] ✅ Test bot hoạt động
- [ ] ✅ Monitor logs và metrics

---

## 🚀 TÍNH NĂNG NÂNG CAO (SAU KHI DEPLOY THÀNH CÔNG)

### Custom Domain

1. Railway → Settings → Domains → Add Custom Domain
2. Cập nhật DNS records theo hướng dẫn
3. Cập nhật `PUBLIC_BASE_URL` với domain mới

### Scaling

1. Railway auto-scale based on traffic
2. Monitor usage trong Metrics
3. Upgrade plan nếu cần more resources

### CI/CD

1. Setup GitHub Actions cho automated testing
2. Railway sẽ auto-deploy khi push main branch
3. Setup staging environment nếu cần

---

**🎉 CHÚC MỪNG! Bot Zalo RAG của bạn đã live trên Railway!**

Sau khi hoàn thành, bạn có:

- ✅ Bot Zalo hoạt động 24/7 trên Railway
- ✅ MySQL database persistent
- ✅ Vector storage cho RAG system
- ✅ Auto webhook registration
- ✅ Professional domain
- ✅ Real-time monitoring

**Lệnh quan trọng để nhớ:**

```bash
python run_api.py --register-webhook
```

Bất cứ khi nào thay đổi domain hoặc cấu hình webhook!
