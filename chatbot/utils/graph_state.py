from typing import List
from typing_extensions import TypedDict


class GraphState(TypedDict):
    """
    Lớp GraphState đại diện cho trạng thái của đồ thị.

    Attributes:
        question (str): Câu hỏi của người dùng.
        generation (str): Kết quả sinh ra từ mô hình LLM.
        documents (List[str]): Danh sách tài liệu được truy xuất.
        chat_context (str): Context từ lịch sử hội thoại.
        rag_context (str): Context từ tài liệu RAG.
    """

    question: str
    generation: str
    documents: List[str]
    chat_context: str
    rag_context: str