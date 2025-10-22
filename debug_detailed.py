#!/usr/bin/env python3
"""
Script debug chi tiết cho API key issues
"""

import os
from dotenv import load_dotenv

print("🔍 DETAILED API KEY DEBUG:")
print("=" * 60)

# Load .env
load_dotenv()

# Kiểm tra từng biến một
required_vars = [
    "API_KEY", "SECRET_KEY", "ALLOW_ORIGINS", "TITLE_APP", "VERSION_APP",
    "HOST", "USER", "PASSWORD", "DATABASE"
]

print("📋 CHECKING REQUIRED VARIABLES:")
for var in required_vars:
    value = os.environ.get(var)
    if value:
        if len(value) > 50:
            print(f"✅ {var:15} = {value[:20]}... (length: {len(value)})")
        else:
            print(f"✅ {var:15} = {value}")
    else:
        print(f"❌ {var:15} = NOT SET")

print("=" * 60)

# Test import config
print("📦 Testing config import...")
try:
    from app.config import settings
    print("✅ Config imported successfully!")
    
    # Test access to key properties
    print(f"✅ API_KEY: {'SET' if settings.API_KEY else 'EMPTY'}")
    print(f"✅ SECRET_KEY: {'SET' if settings.SECRET_KEY else 'EMPTY'}")
    print(f"✅ TITLE_APP: {settings.TITLE_APP}")
    
except Exception as e:
    print(f"❌ FAILED to import config: {e}")
    print(f"❌ Error type: {type(e).__name__}")
    
    # Kiểm tra biến nào bị thiếu
    print("\n🔍 Checking which variable is missing:")
    for var in required_vars:
        try:
            value = os.environ[var]  # Test trực tiếp
            print(f"✅ {var} = OK")
        except KeyError:
            print(f"❌ {var} = MISSING!")

print("=" * 60)
print("💡 SOLUTIONS:")
print("1. Đảm bảo TẤT CẢ biến có trong .env")
print("2. Hoặc thay đổi config.py về dùng .get() với defaults")
print("3. Restart server sau khi sửa")
