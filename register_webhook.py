#!/usr/bin/env python3
"""
Script đăng ký webhook với Zalo API
Chạy: python register_webhook.py
"""

import asyncio
import sys
import os

# Thêm path để import từ app
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.zalo_bot import ZaloBotService
from app.config import settings

async def register_webhook():
    """
    Đăng ký webhook với Zalo API
    """
    print("🔄 ĐĂNG KÝ WEBHOOK VỚI ZALO API")
    print("=" * 50)
    
    # Kiểm tra config
    if not settings.BOT_TOKEN:
        print("❌ BOT_TOKEN không tìm thấy trong .env")
        return False
        
    if not settings.WEBHOOK_SECRET:
        print("❌ WEBHOOK_SECRET không tìm thấy trong .env")
        return False
        
    if not settings.PUBLIC_BASE_URL:
        print("❌ PUBLIC_BASE_URL không tìm thấy trong .env")
        print("💡 Ví dụ: PUBLIC_BASE_URL=https://your-ngrok-url.ngrok.io")
        return False
    
    print(f"🤖 Bot Token: {settings.BOT_TOKEN[:15]}...")
    print(f"🔐 Webhook Secret: {settings.WEBHOOK_SECRET[:10]}...")
    print(f"🌐 Public URL: {settings.PUBLIC_BASE_URL}")
    
    # Khởi tạo service
    zalo_service = ZaloBotService()
    
    # Đăng ký webhook
    print("\n🔄 Đang đăng ký webhook...")
    result = await zalo_service.register_webhook()
    
    if result["success"]:
        print("✅ ĐĂNG KÝ WEBHOOK THÀNH CÔNG!")
        print(f"📡 Webhook URL: {result['webhook_url']}")
        print(f"📋 Response: {result['response']}")
        return True
    else:
        print("❌ ĐĂNG KÝ WEBHOOK THẤT BẠI!")
        print(f"🚫 Lỗi: {result['error']}")
        if 'status_code' in result:
            print(f"📊 Status Code: {result['status_code']}")
        return False

async def check_webhook_info():
    """
    Kiểm tra thông tin webhook hiện tại
    """
    print("\n📋 KIỂM TRA THÔNG TIN WEBHOOK")
    print("-" * 40)
    
    zalo_service = ZaloBotService()
    result = await zalo_service.get_webhook_info()
    
    if result["success"]:
        print("✅ Thông tin webhook:")
        print(f"📄 {result['webhook_info']}")
    else:
        print(f"❌ Không thể lấy thông tin webhook: {result['error']}")

async def main():
    """
    Main function
    """
    try:
        # Đăng ký webhook
        success = await register_webhook()
        
        if success:
            # Kiểm tra thông tin webhook sau khi đăng ký
            await check_webhook_info()
            
            print("\n🎉 HOÀN THÀNH!")
            print("💡 Bây giờ bạn có thể:")
            print("   1. Chạy server: python run_api.py")
            print("   2. Test webhook qua Swagger UI: http://localhost:3000/api/v1/docs")
            print("   3. Gửi message từ Zalo để kiểm tra")
        else:
            print("\n💡 KHUYẾN NGHỊ:")
            print("   1. Kiểm tra lại BOT_TOKEN và WEBHOOK_SECRET")
            print("   2. Đảm bảo PUBLIC_BASE_URL có thể truy cập từ internet")
            print("   3. Thử chạy ngrok: ngrok http 3000")
            
    except Exception as e:
        print(f"❌ Lỗi không mong muốn: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    asyncio.run(main())
