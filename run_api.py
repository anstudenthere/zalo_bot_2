import uvicorn
import asyncio
import argparse
import sys
from app.services.zalo_bot import ZaloBotService
from app.config import settings

async def register_webhook_if_needed():
    """
    Tự động đăng ký webhook nếu cần
    """
    try:
        if not all([settings.BOT_TOKEN, settings.WEBHOOK_SECRET, settings.PUBLIC_BASE_URL]):
            print("⚠️  Webhook config không đầy đủ, bỏ qua auto-register")
            return
            
        print("🔄 Tự động đăng ký webhook...")
        zalo_service = ZaloBotService()
        result = await zalo_service.register_webhook()
        
        if result["success"]:
            print(f"✅ Webhook đăng ký thành công: {result['webhook_url']}")
        else:
            print(f"⚠️  Webhook registration failed: {result['error']}")
            
    except Exception as e:
        print(f"⚠️  Lỗi khi đăng ký webhook: {e}")

def main():
    """
    Main function với options
    """
    parser = argparse.ArgumentParser(description='Chạy FastAPI Server cho Zalo Bot')
    parser.add_argument('--register-webhook', action='store_true', 
                       help='Tự động đăng ký webhook khi start server')
    parser.add_argument('--port', type=int, default=3000, 
                       help='Port để chạy server (default: 3000)')
    parser.add_argument('--host', default="0.0.0.0", 
                       help='Host để chạy server (default: 0.0.0.0)')
    parser.add_argument('--no-reload', action='store_true',
                       help='Tắt auto-reload (cho production)')
    
    args = parser.parse_args()
    
    # Tự động đăng ký webhook nếu requested
    if args.register_webhook:
        print("🚀 Starting server với auto webhook registration...")
        try:
            asyncio.run(register_webhook_if_needed())
        except Exception as e:
            print(f"❌ Webhook registration failed: {e}")
            print("⚠️  Server vẫn sẽ chạy, nhưng webhook có thể chưa hoạt động")
    
    # Chạy server
    print(f"🚀 Starting FastAPI server on {args.host}:{args.port}")
    reload = not args.no_reload
    uvicorn.run("app.main:app", host=args.host, port=args.port, workers=1, reload=reload)

# Chạy ứng dụng FastAPI
if __name__ == "__main__":
    main()
