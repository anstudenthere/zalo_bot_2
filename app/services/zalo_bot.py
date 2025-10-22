import httpx
import asyncio
import logging
from typing import Dict, List, Optional
from app.config import settings
from app.services.context_storage import context_storage_service

# Thiết lập logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ZaloBotService:
    """
    Service xử lý Zalo Bot tương ứng với logic từ server.js
    """
    
    def __init__(self):
        """Khởi tạo Zalo Bot Service"""
        self.bot_token = settings.BOT_TOKEN
        self.webhook_secret = settings.WEBHOOK_SECRET
        self.public_base_url = settings.PUBLIC_BASE_URL
        
        # Danh sách ID sticker từ bộ Zalo chính thức (tương ứng với server.js)
        self.stickers = {
            "hello": "0e078a2fb66a5f34067b",  # "HI" - Chào hỏi
            "shy": "c74842607e25977bce34",    # "Shín lỗi" - Xin lỗi
            "sleepy": "cf3e49167553960dc542",  # "Mơn nhờ" - Buồn ngủ
            "drink": "88840fac33e9dab783f8",   # "Uống trời" - Uống nước
            "cool": "7914f93cc5792c277568",   # "Dạ" - Đồng ý
            "love": "9abb1b932766ce6897c7",   # "Khum" - Yêu
            "okayyy": "8100032835f6dd6338f7c", # "Okayyy" - Đồng ý vui vẻ
            "sleep": "5974da5ce6190f475608",  # "Chắm kêm" - Ngủ say
            "shock": "72e9eec1d2843bda6295",  # Sốc/bất ngờ
            "dizzy": "e5e878c04485addbf494",  # "Ờm trời" - Chóng mặt
            "drink2": "01869faea3eb4ab513fa",  # "Hét nước chữa" - Uống nước khác
            "sad": "e81d77354b70a22efb61",    # "Tăi cổng chùa" - Buồn bã
            # Thêm các sticker bổ sung
            "happy": "0e078a2fb66a5f34067b",  # Dùng backup
            "no": "0e078a2fb66a5f34067b",     # Dùng backup
            "thinking": "72e9eec1d2843bda6295", # Dùng shock cho thinking
            "angry": "e5e878c04485addbf494",  # Dùng dizzy cho angry
            "thankYou": "7914f93cc5792c277568", # Dùng "Dạ" cho cảm ơn
            "excited": "8100032835f6dd6338f7c", # Dùng "Okayyy"
            "tired": "5974da5ce6190f475608",  # Dùng sleep
            "exhausted": "cf3e49167553960dc542", # Dùng sleepy
            # Backup sticker luôn hoạt động
            "backup": "0e078a2fb66a5f34067b"
        }
    
    async def send_sticker(self, chat_id: str, sticker_id: str) -> Dict:
        """
        Gửi sticker với fallback tương ứng với logic server.js
        
        Args:
            chat_id (str): ID của chat
            sticker_id (str): ID của sticker
            
        Returns:
            Dict: Response từ API
        """
        try:
            sticker_endpoint = f"https://bot-api.zapps.me/bot{self.bot_token}/sendSticker"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(sticker_endpoint, json={
                    "chat_id": chat_id,
                    "sticker": sticker_id
                })
                response.raise_for_status()
                logger.info(f"Sticker sent: {response.json()}")
                return response.json()
                
        except Exception as error:
            logger.error(f"Error sending sticker, trying backup: {error}")
            # Thử với sticker backup nếu lỗi
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.post(sticker_endpoint, json={
                        "chat_id": chat_id,
                        "sticker": self.stickers["backup"]
                    })
                    response.raise_for_status()
                    logger.info(f"Backup sticker sent: {response.json()}")
                    return response.json()
            except Exception as backup_error:
                logger.error(f"Backup sticker also failed: {backup_error}")
                raise backup_error
    
    def split_long_message(self, text: str, max_length: int = 1900) -> List[str]:
        """
        Chia nhỏ tin nhắn dài thành nhiều phần tương ứng với logic server.js
        
        Args:
            text (str): Text cần chia
            max_length (int): Độ dài tối đa mỗi phần
            
        Returns:
            List[str]: Danh sách các phần đã chia
        """
        if len(text) <= max_length:
            return [text]
        
        messages = []
        current_message = ''
        sentences = text.split('. ')
        
        for sentence in sentences:
            if len(current_message + sentence) <= max_length:
                current_message += ('. ' if current_message else '') + sentence
            else:
                if current_message:
                    messages.append(current_message + '.')
                    current_message = sentence
                else:
                    # Nếu câu quá dài, chia theo từ
                    words = sentence.split(' ')
                    for word in words:
                        if len(current_message + ' ' + word) <= max_length:
                            current_message += (' ' if current_message else '') + word
                        else:
                            if current_message:
                                messages.append(current_message)
                                current_message = word
                            else:
                                messages.append(word)
        
        if current_message:
            messages.append(current_message + ('.' if not current_message.endswith('.') else ''))
        
        return messages
    
    async def send_message(self, chat_id: str, text: str) -> Dict:
        """
        Gửi tin nhắn đến Zalo
        
        Args:
            chat_id (str): ID của chat
            text (str): Nội dung tin nhắn
            
        Returns:
            Dict: Response từ API
        """
        message_endpoint = f"https://bot-api.zapps.me/bot{self.bot_token}/sendMessage"
        
        async with httpx.AsyncClient() as client:
            response = await client.post(message_endpoint, json={
                "chat_id": chat_id,
                "text": text
            })
            response.raise_for_status()
            return response.json()
    
    async def send_long_message(self, chat_id: str, text: str):
        """
        Gửi tin nhắn dài (chia nhỏ nếu cần) tương ứng với logic server.js
        
        Args:
            chat_id (str): ID của chat
            text (str): Nội dung tin nhắn
        """
        message_parts = self.split_long_message(text)
        
        for i, part in enumerate(message_parts):
            try:
                await self.send_message(chat_id, part)
                # Delay nhỏ giữa các tin nhắn để tránh spam
                if i < len(message_parts) - 1:
                    await asyncio.sleep(0.5)
            except Exception as error:
                logger.error(f"Lỗi gửi phần {i + 1}: {error}")
                # Nếu vẫn lỗi, thử rút ngắn hơn nữa
                if "exceed 2000 characters" in str(error):
                    shorter_parts = self.split_long_message(part, 1000)
                    for short_part in shorter_parts:
                        try:
                            await self.send_message(chat_id, short_part)
                            await asyncio.sleep(0.3)
                        except Exception as short_error:
                            logger.error(f"Lỗi gửi tin nhắn ngắn: {short_error}")
    
    async def send_chat_action(self, chat_id: str, action: str = "typing"):
        """
        Gửi typing indicator
        
        Args:
            chat_id (str): ID của chat
            action (str): Loại action (typing, upload_photo, etc.)
        """
        try:
            action_endpoint = f"https://bot-api.zapps.me/bot{self.bot_token}/sendChatAction"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(action_endpoint, json={
                    "chat_id": chat_id,
                    "action": action
                })
                response.raise_for_status()
        except Exception as error:
            logger.error(f"Error sending chat action: {error}")
    
    def detect_emotion_from_message(self, message: str) -> Optional[str]:
        """
        Phát hiện cảm xúc từ message để chọn sticker phù hợp
        Tương ứng với logic emotion detection trong server.js
        
        Args:
            message (str): Nội dung tin nhắn
            
        Returns:
            Optional[str]: ID sticker phù hợp hoặc None
        """
        lower_message = message.lower()
        
        if any(keyword in lower_message for keyword in ['xin chào', 'hello', 'hi']):
            return self.stickers["hello"]
        elif any(keyword in lower_message for keyword in ['vui', 'happy', 'haha']):
            return self.stickers["excited"]
        elif any(keyword in lower_message for keyword in ['yêu', 'love', 'thích']):
            return self.stickers["love"]
        elif any(keyword in lower_message for keyword in ['không', 'no']):
            return self.stickers["sad"]
        elif any(keyword in lower_message for keyword in ['cảm ơn', 'thank']):
            return self.stickers["thankYou"]
        elif any(keyword in lower_message for keyword in ['suy nghĩ', 'thinking']):
            return self.stickers["thinking"]
        elif any(keyword in lower_message for keyword in ['buồn', 'sad']):
            return self.stickers["sad"]
        elif any(keyword in lower_message for keyword in ['mệt', 'tired']):
            return self.stickers["tired"]
        elif any(keyword in lower_message for keyword in ['giận', 'angry']):
            return self.stickers["angry"]
        elif any(keyword in lower_message for keyword in ['xin lỗi', 'sorry']):
            return self.stickers["shy"]
        elif any(keyword in lower_message for keyword in ['ngủ', 'sleepy']):
            return self.stickers["sleep"]
        elif any(keyword in lower_message for keyword in ['uống', 'drink']):
            return self.stickers["drink"]
        
        return None
    
    async def process_message(self, message_data: Dict, rag_service=None) -> Dict:
        """
        Xử lý message từ webhook với context chat
        
        Args:
            message_data (Dict): Dữ liệu message từ webhook
            rag_service: RAG service để lấy context
            
        Returns:
            Dict: Kết quả xử lý
        """
        try:
            chat_id = message_data.get("chat", {}).get("id")
            user_message = message_data.get("text", "Xin chào")
            
            if not chat_id:
                return {"error": "Missing chat_id"}
            
            # Gửi typing indicator
            await self.send_chat_action(chat_id, "typing")
            
            # 📝 Lưu tin nhắn user vào context
            context_storage_service.save_user_message(
                chat_id=chat_id,
                message_content=user_message,
                user_id=message_data.get("from", {}).get("id"),
                display_name=message_data.get("from", {}).get("display_name"),
                message_id=message_data.get("message_id"),
                timestamp=message_data.get("date"),
                chat_type=message_data.get("chat", {}).get("chat_type", "PRIVATE")
            )
            
            # Kiểm tra nếu user yêu cầu sticker
            if any(keyword in user_message.lower() for keyword in ['sticker', 'nhãn dán', 'gửi sticker']):
                # Gửi sticker ngẫu nhiên
                import random
                sticker_keys = [key for key in self.stickers.keys() if key != 'backup']
                random_sticker = self.stickers[random.choice(sticker_keys)]
                
                try:
                    await self.send_sticker(chat_id, random_sticker)
                    sticker_message = "Đây là sticker từ bộ Zalo mới! 😊"
                    await self.send_message(chat_id, sticker_message)
                    # Lưu response bot
                    context_storage_service.save_bot_response(chat_id, sticker_message)
                except Exception as sticker_error:
                    logger.error(f"Lỗi gửi sticker: {sticker_error}")
                    error_message = "Xin lỗi, tôi không thể gửi sticker lúc này."
                    await self.send_message(chat_id, error_message)
                    context_storage_service.save_bot_response(chat_id, error_message)
                
                return {"status": "sticker_sent"}
            
            # Phát hiện cảm xúc để gửi sticker phù hợp
            selected_sticker = self.detect_emotion_from_message(user_message)
            
            # 📖 Lấy chat context để gửi kèm RAG workflow
            chat_context = context_storage_service.get_chat_context(chat_id)
            
            # ✅ Sử dụng RAG workflow duy nhất với chat context
            if rag_service:
                rag_response = rag_service.get_answer(user_message, chat_context)
                ai_response = rag_response.get("answer", "Xin lỗi, tôi không thể xử lý yêu cầu của bạn lúc này.")
            else:
                # Không có RAG service - lỗi hệ thống
                logger.error("RAG service not available")
                ai_response = "Hệ thống RAG không khả dụng. Vui lòng thử lại sau."
            
            # Gửi phản hồi về Zalo
            await self.send_long_message(chat_id, ai_response)
            
            # 📝 Lưu response bot vào context
            context_storage_service.save_bot_response(chat_id, ai_response)
            
            # Gửi sticker nếu có (delay 1s như server.js)
            if selected_sticker:
                await asyncio.sleep(1.0)
                await self.send_sticker(chat_id, selected_sticker)
            
            return {
                "status": "success",
                "message": "Message processed successfully",
                "response_length": len(ai_response),
                "sticker_sent": selected_sticker is not None,
                "context_used": bool(chat_context)
            }
            
        except Exception as error:
            logger.error(f"Lỗi khi xử lý tin nhắn: {error}")
            try:
                chat_id = message_data.get("chat", {}).get("id")
                if chat_id:
                    error_response = 'Xin lỗi, tôi không thể xử lý yêu cầu của bạn lúc này.'
                    await self.send_long_message(chat_id, error_response)
                    # Lưu error response
                    context_storage_service.save_bot_response(chat_id, error_response)
                    # Gửi sticker buồn khi có lỗi
                    await self.send_sticker(chat_id, self.stickers["sad"])
            except Exception as error_sending_error:
                logger.error(f"Lỗi khi gửi tin nhắn lỗi: {error_sending_error}")
            
            return {"error": str(error)}
    
    def validate_webhook_secret(self, provided_secret: str) -> bool:
        """
        Validate webhook secret
        
        Args:
            provided_secret (str): Secret được cung cấp
            
        Returns:
            bool: True nếu hợp lệ
        """
        return provided_secret == self.webhook_secret
    
    async def register_webhook(self, webhook_url: Optional[str] = None) -> Dict:
        """
        Đăng ký webhook với Zalo API (tương ứng với registerWebhook() trong server.js)
        
        Args:
            webhook_url (str, optional): URL webhook. Nếu không cung cấp sẽ dùng từ config
            
        Returns:
            Dict: Response từ Zalo API
        """
        try:
            # Sử dụng URL từ parameter hoặc config
            url = webhook_url or f"{self.public_base_url}/webhook"
            
            # Endpoint đăng ký webhook
            entrypoint = f"https://bot-api.zapps.me/bot{self.bot_token}/setWebhook"
            
            # Payload đăng ký
            payload = {
                "url": url,
                "secret_token": self.webhook_secret
            }
            
            logger.info(f"🔄 Đăng ký webhook với Zalo API...")
            logger.info(f"📡 Webhook URL: {url}")
            logger.info(f"🔐 Secret token: {self.webhook_secret[:10]}...")
            
            async with httpx.AsyncClient() as client:
                response = await client.post(entrypoint, json=payload)
                response.raise_for_status()
                
                result = response.json()
                logger.info(f"✅ Webhook đăng ký thành công: {result}")
                
                return {
                    "success": True,
                    "message": "Webhook registered successfully",
                    "webhook_url": url,
                    "response": result
                }
                
        except httpx.HTTPStatusError as http_error:
            error_msg = f"HTTP error {http_error.response.status_code}: {http_error.response.text}"
            logger.error(f"❌ Lỗi HTTP khi đăng ký webhook: {error_msg}")
            return {
                "success": False,
                "error": error_msg,
                "status_code": http_error.response.status_code
            }
            
        except Exception as error:
            error_msg = f"Lỗi khi đăng ký webhook: {str(error)}"
            logger.error(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg
            }
    
    async def get_webhook_info(self) -> Dict:
        """
        Lấy thông tin webhook hiện tại từ Zalo API
        
        Returns:
            Dict: Thông tin webhook
        """
        try:
            entrypoint = f"https://bot-api.zapps.me/bot{self.bot_token}/getWebhookInfo"
            
            async with httpx.AsyncClient() as client:
                response = await client.get(entrypoint)
                response.raise_for_status()
                
                result = response.json()
                logger.info(f"📋 Thông tin webhook hiện tại: {result}")
                
                return {
                    "success": True,
                    "webhook_info": result
                }
                
        except Exception as error:
            error_msg = f"Lỗi khi lấy thông tin webhook: {str(error)}"
            logger.error(f"❌ {error_msg}")
            return {
                "success": False,
                "error": error_msg
            }
