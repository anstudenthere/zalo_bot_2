import sqlite3
import bcrypt
import os
import logging
from app.config import settings


class Users:
    def __init__(self):
        """Khởi tạo kết nối database SQLite cho Users"""
        try:
            # Tạo thư mục database nếu chưa có
            db_dir = "database"
            if not os.path.exists(db_dir):
                os.makedirs(db_dir)
            
            # Đường dẫn database SQLite
            self.db_path = os.path.join(db_dir, "users.db")
            
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            # Thiết lập Row factory để trả về dict như MySQL
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
            
            # Tạo bảng nếu chưa có
            self._create_tables()
            
            print("✅ Kết nối SQLite Users thành công!")
        except Exception as e:
            print(f"❌ Lỗi kết nối SQLite Users: {e}")
            self.conn = None
            self.cursor = None

    def _create_tables(self):
        """Tạo bảng users nếu chưa có"""
        try:
            create_table_query = """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE,
                password_hash TEXT NOT NULL,
                full_name TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
            );
            """
            
            self.cursor.execute(create_table_query)
            
            # Tạo index để tăng hiệu suất truy vấn
            index_queries = [
                "CREATE INDEX IF NOT EXISTS idx_username ON users(username);",
                "CREATE INDEX IF NOT EXISTS idx_email ON users(email);",
            ]
            
            for query in index_queries:
                self.cursor.execute(query)
            
            self.conn.commit()
            print("✅ Tạo bảng Users SQLite thành công!")
            
        except Exception as e:
            print(f"❌ Lỗi tạo bảng Users: {e}")

    #   ... (Các method khác có thể được thêm vào đây)

    def close(self):
        """Đóng kết nối DB"""
        if self.cursor:
            self.cursor.close()
        if self.conn:
            self.conn.close()
