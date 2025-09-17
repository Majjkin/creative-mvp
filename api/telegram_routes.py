from fastapi import APIRouter, HTTPException, BackgroundTasks
from typing import List, Dict, Any
import asyncio
from ..telegram.client import telegram_scraper
import logging

router = APIRouter(prefix="/telegram", tags=["telegram"])
logger = logging.getLogger(__name__)

@router.get("/channels/{category}")
async def get_channel_posts(category: str, limit: int = 50):
    """Получение постов из каналов по категории"""
    
    # Маппинг категорий на каналы
    channels = {
        "fashion": ["burimovasasha", "rogov24", "zarina_brand", "limeofficial", "ekonika"],
        "beauty": ["goldapple_ru", "glamguruu", "marietells", "sofikshenzdes", "writeforfriends"],
        "home": ["casacozy", "homiesapiens", "home_where", "objectdesigner"]
    }
    
    if category not in channels:
        raise HTTPException(status_code=400, detail="Неверная категория")
    
    try:
        # Временно используем демо режим для стабильности
        logger.info(f"Получение постов для категории {category} в демо режиме")
        
        all_posts = []
        for channel in channels[category]:
            try:
                posts = await telegram_scraper.get_channel_posts(
                    channel, 
                    limit=limit//len(channels[category]),
                    min_views=10000
                )
                all_posts.extend(posts)
            except Exception as e:
                logger.error(f"Ошибка при получении постов из {channel}: {e}")
                continue
                
        # Сортируем по просмотрам
        all_posts.sort(key=lambda x: x['views'], reverse=True)
        
        return {
            "category": category,
            "posts": all_posts[:limit],
            "total": len(all_posts)
        }
        
    except Exception as e:
        logger.error(f"Ошибка при получении постов: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/sync/{category}")
async def sync_category_posts(category: str, background_tasks: BackgroundTasks):
    """Фоновая синхронизация постов категории"""
    
    async def sync_task():
        try:
            # В демо режиме не подключаемся к Telegram
            logger.info(f"Синхронизация категории {category} в демо режиме")
        except Exception as e:
            logger.error(f"Ошибка синхронизации {category}: {e}")
    
    background_tasks.add_task(sync_task)
    return {"message": f"Синхронизация категории {category} запущена в фоне"}