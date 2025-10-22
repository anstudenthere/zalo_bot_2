from fastapi import APIRouter, Request, HTTPException, Depends, UploadFile, File, Form
from fastapi.responses import JSONResponse
import logging
import asyncio
from typing import Dict, Optional

from app.services.zalo_bot import ZaloBotService
from app.services.rag_service import RAGService
from app.security.security import verify_api_key
from app.config import settings
import os
import tempfile

# Thiết lập logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Tạo router cho Zalo Bot
router = APIRouter(prefix="/zalo-bot", tags=["zalo-bot"])

# Khởi tạo services
zalo_bot_service = ZaloBotService()
rag_service = RAGService()


@router.post("/webhook")
async def zalo_webhook(request: Request):
    """
    Webhook endpoint để nhận message từ Zalo
    Tương ứng với endpoint /webhook trong server.js
    """
    try:
        # Kiểm tra webhook secret
        webhook_secret = request.headers.get('x-bot-api-secret-token')
        if not zalo_bot_service.validate_webhook_secret(webhook_secret):
            logger.warning(f'Unauthorized request: {request.headers}')
            raise HTTPException(status_code=403, detail="Unauthorized")
        
        # Lấy payload
        body = await request.json()
        logger.info(f'Webhook received: {body}')
        
        # Xử lý message nếu có
        if "message" in body:
            message_data = body["message"]
            
            # Xử lý message với RAG service
            result = await zalo_bot_service.process_message(message_data, rag_service)
            logger.info(f"Message processed: {result}")
        
        return JSONResponse(content={"status": "ok"}, status_code=200)
        
    except Exception as e:
        logger.error(f"Error processing webhook: {e}")
        return JSONResponse(content={"status": "error", "message": str(e)}, status_code=500)


@router.post("/send-message")
async def send_message(
    chat_id: str = Form(...),
    message: str = Form(...),
):
    """
    API để gửi message test đến Zalo chat
    
    Args:
        chat_id (str): ID của chat
        message (str): Nội dung tin nhắn
        api_key (str): API key để xác thực
    """
    try:
        await zalo_bot_service.send_long_message(chat_id, message)
        return {"success": True, "message": "Message sent successfully"}
    except Exception as e:
        logger.error(f"Error sending message: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/send-sticker")
async def send_sticker(
    chat_id: str = Form(...),
    sticker_id: str = Form(...),
):
    """
    API để gửi sticker test đến Zalo chat
    
    Args:
        chat_id (str): ID của chat
        sticker_id (str): ID của sticker
        api_key (str): API key để xác thực
    """
    try:
        result = await zalo_bot_service.send_sticker(chat_id, sticker_id)
        return {"success": True, "result": result}
    except Exception as e:
        logger.error(f"Error sending sticker: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stickers")
async def get_stickers():
    """
    API để lấy danh sách stickers có sẵn
    """
    return {
        "stickers": zalo_bot_service.stickers,
        "total": len(zalo_bot_service.stickers)
    }


@router.post("/upload-document")
async def upload_document(
    file: UploadFile = File(...),
):
    """
    API để upload file (txt, docx, pdf) để tạo vector cho RAG
    
    Args:
        file (UploadFile): File upload
        api_key (str): API key để xác thực
    """
    try:
        # Kiểm tra file extension
        allowed_extensions = ['.txt', '.pdf', '.docx', '.doc']
        file_extension = os.path.splitext(file.filename)[1].lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"File type not supported. Allowed: {', '.join(allowed_extensions)}"
            )
        
        # Tạo file tạm để xử lý
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as temp_file:
            temp_file.write(await file.read())
            temp_file_path = temp_file.name
        
        try:
            # Upload file vào RAG system
            result = rag_service.upload_file(temp_file_path)
            
            if result.get("success"):
                return {
                    "success": True,
                    "message": result["message"],
                    "filename": file.filename,
                    "documents_count": result.get("documents_count", 0)
                }
            else:
                raise HTTPException(status_code=500, detail=result.get("error", "Upload failed"))
                
        finally:
            # Xóa file tạm
            if os.path.exists(temp_file_path):
                os.unlink(temp_file_path)
                
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/reset-vectors")
async def reset_vectors():
    """
    API để reset/xóa tất cả vectors trong RAG system
    
    Args:
        api_key (str): API key để xác thực
    """
    try:
        result = rag_service.reset_vector_store()
        
        if result.get("success"):
            return {
                "success": True,
                "message": result["message"]
            }
        else:
            raise HTTPException(status_code=500, detail=result.get("error", "Reset failed"))
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error resetting vectors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/vector-info")
async def get_vector_info():
    """
    API để lấy thông tin về vector store
    
    Args:
        api_key (str): API key để xác thực
    """
    try:
        info = rag_service.get_vector_store_info()
        return info
    except Exception as e:
        logger.error(f"Error getting vector info: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/search-documents")
async def search_documents(
    query: str = Form(...),
    k: int = Form(5),
):
    """
    API để tìm kiếm documents tương tự trong vector store
    
    Args:
        query (str): Câu hỏi tìm kiếm
        k (int): Số lượng documents trả về
        api_key (str): API key để xác thực
    """
    try:
        docs = rag_service.search_similar_documents(query, k)
        return {
            "query": query,
            "documents": docs,
            "total": len(docs)
        }
    except Exception as e:
        logger.error(f"Error searching documents: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ask-rag")
async def ask_rag(
    question: str = Form(...),
):
    """
    API để hỏi đáp với RAG system (test RAG)
    
    Args:
        question (str): Câu hỏi
        api_key (str): API key để xác thực
    """
    try:
        answer = rag_service.get_answer(question)
        return answer
    except Exception as e:
        logger.error(f"Error asking RAG: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    try:
        # Kiểm tra các service
        rag_info = rag_service.get_vector_store_info()
        
        return {
            "status": "healthy",
            "services": {
                "zalo_bot": "operational",
                "rag": "operational",
                "vector_store": rag_info
            },
            "config": {
                "llm_name": settings.LLM_NAME,
                "google_llm": settings.GOOGLE_LLM,
                "webhook_configured": bool(settings.BOT_TOKEN and settings.WEBHOOK_SECRET)
            }
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return {
            "status": "unhealthy",
            "error": str(e)
        }


@router.post("/register-webhook")
async def register_webhook(webhook_url: Optional[str] = None):
    """
    Đăng ký webhook với Zalo API
    
    Args:
        webhook_url (str, optional): URL webhook custom. Nếu không cung cấp sẽ dùng từ config
        
    Returns:
        Dict: Kết quả đăng ký webhook
    """
    try:
        result = await zalo_bot_service.register_webhook(webhook_url)
        
        if result["success"]:
            return {
                "success": True,
                "message": "Webhook đăng ký thành công",
                "webhook_url": result["webhook_url"],
                "zalo_response": result["response"]
            }
        else:
            raise HTTPException(
                status_code=400, 
                detail=f"Webhook registration failed: {result['error']}"
            )
            
    except Exception as e:
        logger.error(f"Error registering webhook: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/webhook-info")
async def get_webhook_info():
    """
    Lấy thông tin webhook hiện tại từ Zalo API
    
    Returns:
        Dict: Thông tin webhook
    """
    try:
        result = await zalo_bot_service.get_webhook_info()
        
        if result["success"]:
            return {
                "success": True,
                "webhook_info": result["webhook_info"]
            }
        else:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to get webhook info: {result['error']}"
            )
            
    except Exception as e:
        logger.error(f"Error getting webhook info: {e}")
        raise HTTPException(status_code=500, detail=str(e))
