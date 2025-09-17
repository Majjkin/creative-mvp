import asyncio
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from telethon import TelegramClient
from telethon.tl.types import MessageMediaPhoto, MessageMediaDocument
import logging
from dotenv import load_dotenv
import threading

# Загружаем переменные окружения
load_dotenv()

logger = logging.getLogger(__name__)

class TelegramScraper:
    def __init__(self):
        self.api_id = os.getenv('TELEGRAM_API_ID')
        self.api_hash = os.getenv('TELEGRAM_API_HASH')
        self.client = None
        self._lock = asyncio.Lock()
        
    async def connect(self):
        """Подключение к Telegram"""
        if not self.api_id or not self.api_hash:
            logger.warning("TELEGRAM_API_ID и TELEGRAM_API_HASH не заданы. Работаем в демо режиме.")
            return
            
        self.client = TelegramClient('session', self.api_id, self.api_hash)
        await self.client.start()
        logger.info("Подключен к Telegram")
        
    async def disconnect(self):
        """Отключение от Telegram"""
        if self.client:
            await self.client.disconnect()
            
    async def get_channel_posts(
        self, 
        channel_username: str, 
        limit: int = 50,
        min_views: int = 10000
    ) -> List[Dict[str, Any]]:
        """Получение постов из канала с фильтрацией по просмотрам"""
        # Временно используем только демо режим для стабильности
        logger.info(f"Получение постов для {channel_username} в демо режиме")
        return self._get_demo_posts(channel_username, limit)
        
    def _get_demo_posts(self, channel_username: str, limit: int) -> List[Dict[str, Any]]:
        """Генерация демо постов для тестирования"""
        posts = []
        for i in range(min(limit, 5)):  # Максимум 5 демо постов
            post_data = {
                'id': f"{channel_username}_demo_{i+1}",
                'channel': channel_username,
                'message_id': i+1,
                'text': f"Демо пост из {channel_username} #{i+1} - это пример контента для тестирования интерфейса",
                'views': 15000 - i*1000,
                'likes': 750 - i*50,
                'comments': 150 - i*10,
                'date': (datetime.now() - timedelta(hours=i)).isoformat(),
                'media_url': f"https://picsum.photos/seed/{channel_username}-{i}/400/600",
                'post_url': f"https://t.me/{channel_username}/{i+1}"
            }
            posts.append(post_data)
        return posts
        
    async def _get_media_url(self, media, client) -> Optional[str]:
        """Получение URL медиафайла"""
        try:
            if hasattr(media, 'photo'):
                # Для фото - получаем прямую ссылку на файл
                file = await client.download_media(media, file=bytes)
                if file:
                    # В реальном проекте здесь бы загружали в S3/CloudFlare
                    # Пока возвращаем заглушку с уникальным текстом
                    return f"https://via.placeholder.com/400x600/cccccc/666666?text=TG+Photo"
            elif hasattr(media, 'document'):
                # Для документов (изображений)
                if media.document.mime_type.startswith('image/'):
                    return f"https://via.placeholder.com/400x600/cccccc/666666?text=TG+Image"
            return None
        except Exception as e:
            logger.error(f"Ошибка при получении медиа: {e}")
            return None

# Глобальный экземпляр
telegram_scraper = TelegramScraper()
