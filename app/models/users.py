from pydantic import BaseModel

# Định nghĩa mô hình dữ liệu cho người dùng
class Users(BaseModel):
    id: str
    name: str
