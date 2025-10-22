#!/usr/bin/env python3
"""
Script debug để kiểm tra cấu hình .env
Chạy: python debug_config.py
"""

import os
from dotenv import load_dotenv

# Load .env
load_dotenv()

print("🔍 DEBUG CONFIG CHECK:")
print("=" * 50)

# Kiểm tra các biến quan trọng
important_vars = [
    "API_KEY_GOOGLE",
    "EMBEDDING_MODEL_NAME", 
    "GOOGLE_EMBEDDING_MODEL",
    "GOOGLE_LLM",
    "LLM_NAME"
]

for var in important_vars:
    value = os.environ.get(var)
    print(f"{var:25} = {value if value else '❌ NOT SET'}")

print("=" * 50)

# Test import config
try:
    from app.config import settings
    print("✅ Config imported successfully")
    print(f"settings.KEY_API_GOOGLE = {'SET' if settings.KEY_API_GOOGLE else '❌ NOT SET'}")
    print(f"settings.EMBEDDING_MODEL_NAME = {settings.EMBEDDING_MODEL_NAME}")
    print(f"settings.GOOGLE_EMBEDDING_MODEL = {settings.GOOGLE_EMBEDDING_MODEL}")
    print(f"settings.GOOGLE_LLM = {settings.GOOGLE_LLM}")
except Exception as e:
    print(f"❌ Error importing config: {e}")

print("=" * 50)

# Test embedding service
try:
    from chatbot.services.service_manager import ServiceManager
    service_manager = ServiceManager()
    
    embedding_name = os.environ.get("EMBEDDING_MODEL_NAME")
    if embedding_name:
        print(f"🧠 Testing embedding model: {embedding_name}")
        model = service_manager.get_embedding_model(embedding_name)
        print(f"✅ Embedding model created: {type(model).__name__}")
    else:
        print("❌ EMBEDDING_MODEL_NAME not set")
        
except Exception as e:
    print(f"❌ Error creating embedding model: {e}")

print("=" * 50)
print("🎯 FIXES NEEDED:")
print("1. Đảm bảo file .env có các biến bắt buộc")
print("2. API_KEY_GOOGLE phải có giá trị thực")
print("3. EMBEDDING_MODEL_NAME=google hoặc openai")
print("4. Nếu dùng google, cần API_KEY_GOOGLE")
print("5. Nếu dùng openai, cần KEY_API_GPT")
