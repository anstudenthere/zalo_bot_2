import sqlite3
from typing import List, Dict, Optional
import logging
import os
from app.config import settings

# Thiết lập logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ContextStorageService:
    """
    Service quản lý context chat storage - tương tự pattern users_db.py
    """
    
    def __init__(self):
        """Khởi tạo kết nối database SQLite"""
        try:
            # Tạo thư mục database nếu chưa có
            db_dir = "database"
            if not os.path.exists(db_dir):
                os.makedirs(db_dir)
            
            # Đường dẫn database SQLite
            self.db_path = os.path.join(db_dir, "chat_context.db")
            
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            # Thiết lập Row factory để trả về dict như MySQL
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
            
            # Tạo bảng nếu chưa có
            self._create_tables()
            
            logger.info("✅ Context Storage - Kết nối SQLite thành công!")
        except Exception as e:
            logger.error(f"❌ Context Storage - Lỗi kết nối SQLite: {e}")
            self.conn = None
            self.cursor = None
    
    def _create_tables(self):
        """Tạo bảng chat_messages nếu chưa có"""
        try:
            create_table_query = """
            CREATE TABLE IF NOT EXISTS chat_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id TEXT NOT NULL,
                user_id TEXT,
                display_name TEXT,
                message_id TEXT,
                message_type TEXT NOT NULL,
                message_content TEXT NOT NULL,
                chat_type TEXT DEFAULT 'PRIVATE',
                timestamp INTEGER NOT NULL,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            """
            
            self.cursor.execute(create_table_query)
            
            # Tạo index để tăng hiệu suất truy vấn
            index_queries = [
                "CREATE INDEX IF NOT EXISTS idx_chat_id ON chat_messages(chat_id);",
                "CREATE INDEX IF NOT EXISTS idx_timestamp ON chat_messages(timestamp);",
                "CREATE INDEX IF NOT EXISTS idx_chat_timestamp ON chat_messages(chat_id, timestamp);"
            ]
            
            for query in index_queries:
                self.cursor.execute(query)
            
            self.conn.commit()
            logger.info("✅ Context Storage - Tạo bảng SQLite thành công!")
            
        except Exception as e:
            logger.error(f"❌ Context Storage - Lỗi tạo bảng: {e}")
    
    def save_user_message(self, chat_id: str, message_content: str, user_id: str = None, 
                         display_name: str = None, message_id: str = None, 
                         timestamp: int = None, chat_type: str = "PRIVATE") -> bool:
        """
        Lưu tin nhắn từ user vào database
        
        Args:
            chat_id (str): ID của chat
            message_content (str): Nội dung tin nhắn
            user_id (str, optional): ID người gửi
            display_name (str, optional): Tên hiển thị người gửi
            message_id (str, optional): ID tin nhắn từ Zalo
            timestamp (int, optional): Unix timestamp
            chat_type (str): Loại chat (PRIVATE/GROUP)
            
        Returns:
            bool: True nếu lưu thành công
        """
        if not self.conn or not self.cursor:
            logger.error("❌ Không có kết nối database")
            return False
            
        try:
            # Lấy timestamp hiện tại nếu không có
            if timestamp is None:
                import time
                timestamp = int(time.time() * 1000)
            
            query = """
            INSERT INTO chat_messages 
            (chat_id, user_id, display_name, message_id, message_type, 
             message_content, chat_type, timestamp) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            values = (chat_id, user_id, display_name, message_id, 
                     'user', message_content, chat_type, timestamp)
            
            self.cursor.execute(query, values)
            self.conn.commit()
            
            logger.info(f"✅ Lưu user message: chat_id={chat_id}, user={display_name}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Lỗi lưu user message: {e}")
            if self.conn:
                self.conn.rollback()
            return False
    
    def save_bot_response(self, chat_id: str, message_content: str, 
                         timestamp: int = None, chat_type: str = "PRIVATE") -> bool:
        """
        Lưu phản hồi từ bot vào database
        
        Args:
            chat_id (str): ID của chat
            message_content (str): Nội dung phản hồi
            timestamp (int, optional): Unix timestamp
            chat_type (str): Loại chat
            
        Returns:
            bool: True nếu lưu thành công
        """
        if not self.conn or not self.cursor:
            logger.error("❌ Không có kết nối database")
            return False
            
        try:
            # Lấy timestamp hiện tại nếu không có
            if timestamp is None:
                import time
                timestamp = int(time.time() * 1000)
            
            query = """
            INSERT INTO chat_messages 
            (chat_id, user_id, display_name, message_id, message_type, 
             message_content, chat_type, timestamp) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """
            
            values = (chat_id, None, "Bot", None, 
                     'bot', message_content, chat_type, timestamp)
            
            self.cursor.execute(query, values)
            self.conn.commit()
            
            logger.info(f"✅ Lưu bot response: chat_id={chat_id}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Lỗi lưu bot response: {e}")
            if self.conn:
                self.conn.rollback()
            return False
    
    def get_chat_context(self, chat_id: str, limit: Optional[int] = None) -> str:
        """
        Lấy context chat để gửi cho LLM
        
        Args:
            chat_id (str): ID của chat
            limit (int, optional): Số lượng tin nhắn lấy (mặc định từ settings.CONTEXT_CHAT)
            
        Returns:
            str: Context chat formatted cho LLM
        """
        if not self.conn or not self.cursor:
            logger.error("❌ Không có kết nối database")
            return ""
            
        try:
            # Sử dụng limit từ settings nếu không cung cấp
            if limit is None:
                limit = settings.CONTEXT_CHAT * 2  # x2 vì có cả user và bot messages
            
            query = """
            SELECT message_type, message_content, display_name, timestamp
            FROM chat_messages 
            WHERE chat_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
            """
            
            self.cursor.execute(query, (chat_id, limit))
            messages = self.cursor.fetchall()
            
            if not messages:
                return ""
            
            # Đảo ngược để có thứ tự thời gian đúng (cũ -> mới)
            messages.reverse()
            
            # Format context cho LLM
            context_lines = []
            context_lines.append("=== LỊCH SỬ HỘI THOẠI ===")
            
            for msg in messages:
                # SQLite Row object có thể access như dict
                if msg['message_type'] == 'user':
                    name = msg['display_name'] or "User"
                    context_lines.append(f"{name}: {msg['message_content']}")
                else:
                    context_lines.append(f"Bot: {msg['message_content']}")
            
            context_lines.append("=== KẾT THÚC LỊCH SỬ ===")
            
            context = "\n".join(context_lines)
            logger.info(f"✅ Lấy context cho chat_id={chat_id}, {len(messages)} tin nhắn")
            
            return context
            
        except Exception as e:
            logger.error(f"❌ Lỗi lấy chat context: {e}")
            return ""
    
    def cleanup_old_messages(self, chat_id: str, keep_count: Optional[int] = None) -> bool:
        """
        Xóa tin nhắn cũ để giữ database gọn nhẹ
        
        Args:
            chat_id (str): ID của chat
            keep_count (int, optional): Số tin nhắn giữ lại (mặc định settings.CONTEXT_CHAT * 3)
            
        Returns:
            bool: True nếu cleanup thành công
        """
        if not self.conn or not self.cursor:
            logger.error("❌ Không có kết nối database")
            return False
            
        try:
            if keep_count is None:
                keep_count = settings.CONTEXT_CHAT * 3  # Giữ lại nhiều hơn một chút
            
            # Lấy ID của tin nhắn cần giữ lại
            query = """
            SELECT id FROM chat_messages 
            WHERE chat_id = ? 
            ORDER BY timestamp DESC 
            LIMIT ?
            """
            
            self.cursor.execute(query, (chat_id, keep_count))
            keep_ids = [row['id'] for row in self.cursor.fetchall()]
            
            if not keep_ids:
                return True
                
            # Xóa những tin nhắn không trong danh sách giữ lại
            placeholders = ','.join(['?'] * len(keep_ids))
            delete_query = f"""
            DELETE FROM chat_messages 
            WHERE chat_id = ? AND id NOT IN ({placeholders})
            """
            
            params = [chat_id] + keep_ids
            self.cursor.execute(delete_query, params)
            deleted_count = self.cursor.rowcount
            self.conn.commit()
            
            if deleted_count > 0:
                logger.info(f"✅ Cleanup: Xóa {deleted_count} tin nhắn cũ cho chat_id={chat_id}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Lỗi cleanup old messages: {e}")
            if self.conn:
                self.conn.rollback()
            return False
    
    def close(self):
        """Đóng kết nối database"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
        logger.info("✅ Context Storage - Đóng kết nối database")


# Khởi tạo service singleton
context_storage_service = ContextStorageService()
