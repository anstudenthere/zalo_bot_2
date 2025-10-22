#!/usr/bin/env python3
"""
Script để kiểm tra việc migration từ MySQL sang SQLite
"""

import sys
import os

# Thêm thư mục gốc vào path để import được
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.services.context_storage import context_storage_service
from app.models.users_db import Users

def test_context_storage():
    """Test ContextStorageService với SQLite"""
    print("=== TESTING CONTEXT STORAGE SERVICE ===")
    
    try:
        # Test save user message
        result = context_storage_service.save_user_message(
            chat_id="test_chat_123",
            message_content="Xin chào bot!",
            user_id="user_123",
            display_name="Test User",
            message_id="msg_123"
        )
        print(f"✅ Save user message: {result}")
        
        # Test save bot response
        result = context_storage_service.save_bot_response(
            chat_id="test_chat_123",
            message_content="Xin chào! Tôi có thể giúp gì cho bạn?"
        )
        print(f"✅ Save bot response: {result}")
        
        # Test get context
        context = context_storage_service.get_chat_context("test_chat_123")
        print(f"✅ Get context length: {len(context)} characters")
        print("Context preview:")
        print(context[:200] + "..." if len(context) > 200 else context)
        
        # Test cleanup
        result = context_storage_service.cleanup_old_messages("test_chat_123", keep_count=10)
        print(f"✅ Cleanup old messages: {result}")
        
        return True
        
    except Exception as e:
        print(f"❌ Context Storage Test Failed: {e}")
        return False

def test_users_db():
    """Test Users class với SQLite"""
    print("\n=== TESTING USERS DATABASE ===")
    
    try:
        users_db = Users()
        
        if users_db.conn:
            print("✅ Users database connection: Success")
            
            # Kiểm tra bảng đã được tạo
            users_db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
            table_exists = users_db.cursor.fetchone()
            print(f"✅ Users table exists: {table_exists is not None}")
            
            users_db.close()
            return True
        else:
            print("❌ Users database connection failed")
            return False
            
    except Exception as e:
        print(f"❌ Users Database Test Failed: {e}")
        return False

def test_database_files():
    """Kiểm tra các file database đã được tạo"""
    print("\n=== TESTING DATABASE FILES ===")
    
    db_files = [
        "database/chat_context.db",
        "database/users.db"
    ]
    
    all_exist = True
    for db_file in db_files:
        exists = os.path.exists(db_file)
        print(f"✅ {db_file}: {'Exists' if exists else 'Not found'}")
        if not exists:
            all_exist = False
    
    return all_exist

def main():
    """Main test function"""
    print("🚀 TESTING SQLITE MIGRATION")
    print("=" * 50)
    
    tests = [
        ("Context Storage", test_context_storage),
        ("Users Database", test_users_db), 
        ("Database Files", test_database_files)
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
            results.append((test_name, False))
    
    print("\n" + "=" * 50)
    print("📊 TEST RESULTS:")
    all_passed = True
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name}: {status}")
        if not result:
            all_passed = False
    
    print("\n" + "=" * 50)
    if all_passed:
        print("🎉 ALL TESTS PASSED! SQLite migration successful!")
        print("✅ Bạn có thể xóa các biến môi trường MySQL từ file .env")
    else:
        print("❌ Some tests failed. Please check the errors above.")
    
    return all_passed

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
