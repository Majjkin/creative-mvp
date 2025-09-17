import os
import json
from typing import List, Dict, Any, Optional
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import logging

logger = logging.getLogger(__name__)

# Права доступа к Google Sheets
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']

class GoogleSheetsClient:
    def __init__(self, credentials_file: str, sheet_id: str):
        self.credentials_file = credentials_file
        self.sheet_id = sheet_id
        self.service = None
        
    def connect(self):
        """Подключение к Google Sheets API"""
        creds = None
        
        # Проверяем существующие токены
        if os.path.exists('token.json'):
            creds = Credentials.from_authorized_user_file('token.json', SCOPES)
            
        # Если нет валидных токенов, запрашиваем авторизацию
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                flow = InstalledAppFlow.from_client_secrets_file(
                    self.credentials_file, SCOPES)
                creds = flow.run_local_server(port=0)
                
            # Сохраняем токены для следующего использования
            with open('token.json', 'w') as token:
                token.write(creds.to_json())
                
        self.service = build('sheets', 'v4', credentials=creds)
        logger.info("Подключен к Google Sheets")
        
    def create_sheet_if_not_exists(self, sheet_name: str):
        """Создание листа, если его нет"""
        try:
            # Получаем информацию о таблице
            sheet_metadata = self.service.spreadsheets().get(
                spreadsheetId=self.sheet_id
            ).execute()
            
            # Проверяем, есть ли лист с таким именем
            existing_sheets = [sheet['properties']['title'] 
                             for sheet in sheet_metadata['sheets']]
            
            if sheet_name not in existing_sheets:
                # Создаем новый лист
                request_body = {
                    'requests': [{
                        'addSheet': {
                            'properties': {
                                'title': sheet_name
                            }
                        }
                    }]
                }
                
                self.service.spreadsheets().batchUpdate(
                    spreadsheetId=self.sheet_id,
                    body=request_body
                ).execute()
                
                logger.info(f"Создан лист {sheet_name}")
            else:
                logger.info(f"Лист {sheet_name} уже существует")
                
        except HttpError as e:
            logger.error(f"Ошибка при создании листа {sheet_name}: {e}")
            
    def save_prompt_to_sheet(
        self, 
        sheet_name: str, 
        prompt_data: Dict[str, Any]
    ) -> bool:
        """Сохранение промпта в Google Sheets"""
        try:
            if not self.service:
                self.connect()
                
            # Создаем лист, если его нет
            self.create_sheet_if_not_exists(sheet_name)
            
            # Подготавливаем данные для записи
            values = [
                [
                    prompt_data.get('id', ''),
                    prompt_data.get('category', ''),
                    prompt_data.get('prompt_ready', ''),
                    prompt_data.get('negative_prompt', ''),
                    prompt_data.get('template', ''),
                    prompt_data.get('generated_images', ''),
                    prompt_data.get('created_at', ''),
                    prompt_data.get('views', ''),
                    prompt_data.get('likes', ''),
                    prompt_data.get('post_url', '')
                ]
            ]
            
            # Записываем данные
            body = {'values': values}
            result = self.service.spreadsheets().values().append(
                spreadsheetId=self.sheet_id,
                range=f"{sheet_name}!A:J",
                valueInputOption='RAW',
                insertDataOption='INSERT_ROWS',
                body=body
            ).execute()
            
            logger.info(f"Промпт сохранен в лист {sheet_name}")
            return True
            
        except HttpError as e:
            logger.error(f"Ошибка при сохранении в Google Sheets: {e}")
            return False
            
    def get_prompts_from_sheet(self, sheet_name: str) -> List[Dict[str, Any]]:
        """Получение промптов из Google Sheets"""
        try:
            if not self.service:
                self.connect()
                
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.sheet_id,
                range=f"{sheet_name}!A:J"
            ).execute()
            
            values = result.get('values', [])
            if not values:
                return []
                
            # Первая строка - заголовки
            headers = values[0]
            prompts = []
            
            for row in values[1:]:
                prompt_data = {}
                for i, header in enumerate(headers):
                    if i < len(row):
                        prompt_data[header] = row[i]
                prompts.append(prompt_data)
                
            return prompts
            
        except HttpError as e:
            logger.error(f"Ошибка при получении данных из Google Sheets: {e}")
            return []

# Глобальный экземпляр
sheets_client = None

def get_sheets_client() -> GoogleSheetsClient:
    """Получение экземпляра клиента Google Sheets"""
    global sheets_client
    if not sheets_client:
        credentials_file = os.getenv('GOOGLE_SHEETS_CREDENTIALS_FILE')
        sheet_id = os.getenv('GOOGLE_SHEET_ID')
        
        if not credentials_file or not sheet_id:
            raise ValueError("GOOGLE_SHEETS_CREDENTIALS_FILE и GOOGLE_SHEET_ID должны быть заданы")
            
        sheets_client = GoogleSheetsClient(credentials_file, sheet_id)
        
    return sheets_client
