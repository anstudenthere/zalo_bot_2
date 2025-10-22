import sqlite3
from datetime import datetime
import os
from app.config import settings


class ListPicture:
    def __init__(self):
        """Khởi tạo kết nối database SQLite cho ListPicture"""
        try:
            # Tạo thư mục database nếu chưa có
            db_dir = "database"
            if not os.path.exists(db_dir):
                os.makedirs(db_dir)
            
            # Đường dẫn database SQLite
            self.db_path = os.path.join(db_dir, "list_picture.db")
            
            self.conn = sqlite3.connect(self.db_path, check_same_thread=False)
            # Thiết lập Row factory để trả về dict như MySQL
            self.conn.row_factory = sqlite3.Row
            self.cursor = self.conn.cursor()
            
            # Tạo bảng nếu chưa có
            self._create_tables()
            
            print("✅ Kết nối SQLite ListPicture thành công!")
        except Exception as e:
            print(f"❌ Lỗi kết nối SQLite ListPicture: {e}")
            self.conn = None
            self.cursor = None

    def _create_tables(self):
        """Tạo bảng list_picture nếu chưa có"""
        try:
            create_table_query = """
            CREATE TABLE IF NOT EXISTS list_picture (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                token TEXT NOT NULL,
                path_image TEXT NOT NULL,
                text TEXT,
                create_time TEXT NOT NULL
            );
            """
            
            self.cursor.execute(create_table_query)
            
            # Tạo index để tăng hiệu suất truy vấn
            index_queries = [
                "CREATE INDEX IF NOT EXISTS idx_token ON list_picture(token);",
                "CREATE INDEX IF NOT EXISTS idx_create_time ON list_picture(create_time);",
            ]
            
            for query in index_queries:
                self.cursor.execute(query)
            
            self.conn.commit()
            print("✅ Tạo bảng ListPicture SQLite thành công!")
            
        except Exception as e:
            print(f"❌ Lỗi tạo bảng ListPicture: {e}")

    def get_all_pictures(self):
        query = "SELECT id, token, path_image, text, create_time FROM list_picture"
        self.cursor.execute(query)
        return self.cursor.fetchall()

    def get_all_pictures_by_token(self, token):
        query = "SELECT id, token, path_image, text, create_time FROM list_picture WHERE token = ?"
        self.cursor.execute(query, (token,))
        return self.cursor.fetchall()

    def get_picture_by_id(self, pic_id):
        query = "SELECT * FROM list_picture WHERE id = ?"
        self.cursor.execute(query, (pic_id,))
        return self.cursor.fetchone()

    def insert_picture(self, token, path_image, text):
        query = """
        INSERT INTO list_picture (token, path_image, text, create_time)
        VALUES (?, ?, ?, ?)
        """
        create_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.cursor.execute(query, (token, path_image, text, create_time))
        self.conn.commit()
        return self.cursor.lastrowid

    def update_picture(self, pic_id, text):
        query = "UPDATE list_picture SET text = ? WHERE id = ?"
        self.cursor.execute(query, (text, pic_id))
        self.conn.commit()

    def close(self):
        if self.conn:
            self.cursor.close()
            self.conn.close()
            print("🔒 Đã đóng kết nối.")
