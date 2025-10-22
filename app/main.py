from fastapi import FastAPI, Request
from app.routers import auth
from app.routers import base
from app.routers import file_upload
from app.routers import zalo_bot
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings

# Prefix API theo version
api_prefix = f"/api/{settings.VERSION_APP}"

# Tạo instance của FastAPI
app = FastAPI(
    title=settings.TITLE_APP,
    docs_url=f"{api_prefix}/docs",
    redoc_url=f"{api_prefix}/redoc",
    openapi_url=f"{api_prefix}/openapi.json",
)

# Cấu hình CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOW_ORIGINS,  # Cho phép tất cả nguồn (hoặc chỉ định danh sách ["http://example.com"])
    allow_credentials=True,
    allow_methods=["*"],  # Cho phép tất cả phương thức (GET, POST, PUT, DELETE, v.v.)
    allow_headers=["*"],  # Cho phép tất cả headers
)


# Include các router vào ứng dụng chính
app.include_router(auth.router, prefix=api_prefix)
app.include_router(base.router, prefix=api_prefix)
app.include_router(file_upload.router, prefix=api_prefix)
app.include_router(zalo_bot.router, prefix=api_prefix)


@app.get("/")
def read_root_basic():
    """Root endpoint để kiểm tra app hoạt động"""
    return {
        "message": f"Welcome to {settings.TITLE_APP}",
        "docs": f"{api_prefix}/docs",
        "api_version": settings.VERSION_APP,
        "status": "running"
    }

@app.get(f"{api_prefix}/")
def read_root():
    return {"message": f"Welcome to {settings.TITLE_APP}"}


# Webhook trực tiếp (không có prefix) để tương thích với Zalo
@app.post("/webhook")
async def webhook_direct(request: Request):
    """
    Webhook endpoint trực tiếp để tương thích với server.js cũ
    Forward request đến zalo-bot webhook
    """
    from app.routers.zalo_bot import zalo_webhook
    return await zalo_webhook(request)
