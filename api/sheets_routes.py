from fastapi import APIRouter, HTTPException, Depends
from typing import List, Dict, Any
from pydantic import BaseModel
from ..sheets.client import get_sheets_client, GoogleSheetsClient
import logging

router = APIRouter(prefix="/sheets", tags=["sheets"])
logger = logging.getLogger(__name__)

class PromptData(BaseModel):
    id: str
    category: str
    prompt_ready: str
    negative_prompt: str
    template: str
    generated_images: str
    created_at: str
    views: int
    likes: int
    post_url: str

@router.post("/save")
async def save_prompt(
    prompt_data: PromptData,
    sheets_client: GoogleSheetsClient = Depends(get_sheets_client)
):
    """Сохранение промпта в Google Sheets"""
    try:
        success = sheets_client.save_prompt_to_sheet(
            sheet_name=prompt_data.category,
            prompt_data=prompt_data.dict()
        )
        
        if success:
            return {"message": "Промпт успешно сохранен", "success": True}
        else:
            raise HTTPException(status_code=500, detail="Ошибка при сохранении")
            
    except Exception as e:
        logger.error(f"Ошибка при сохранении промпта: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/prompts/{category}")
async def get_prompts(
    category: str,
    sheets_client: GoogleSheetsClient = Depends(get_sheets_client)
):
    """Получение промптов из Google Sheets по категории"""
    try:
        prompts = sheets_client.get_prompts_from_sheet(category)
        return {
            "category": category,
            "prompts": prompts,
            "total": len(prompts)
        }
        
    except Exception as e:
        logger.error(f"Ошибка при получении промптов: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/categories")
async def get_categories(
    sheets_client: GoogleSheetsClient = Depends(get_sheets_client)
):
    """Получение списка категорий из Google Sheets"""
    try:
        # Проверяем подключение
        if not sheets_client.service:
            sheets_client.connect()
        
        # Получаем информацию о всех листах
        sheet_metadata = sheets_client.service.spreadsheets().get(
            spreadsheetId=sheets_client.sheet_id
        ).execute()
        
        categories = [sheet['properties']['title'] 
                     for sheet in sheet_metadata['sheets']]
        
        return {"categories": categories}
        
    except Exception as e:
        logger.error(f"Ошибка при получении категорий: {e}")
        raise HTTPException(status_code=500, detail=str(e))
