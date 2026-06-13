"""
Модуль для работы с Pixabay API - поиск изображений
"""
import os
import requests
from io import BytesIO
from PIL import Image
from dotenv import load_dotenv

load_dotenv()


class PixabayClient:
    """Клиент для поиска изображений на Pixabay"""
    
    BASE_URL = "https://pixabay.com/api/"
    
    def __init__(self):
        self.api_key = os.getenv("PIXABAY_API_KEY")
        self.network_error = False  # Флаг ошибки сети (VPN)
        if not self.api_key:
            print("⚠️ PIXABAY_API_KEY не найден! Картинки не будут добавляться.")
    
    def is_accessible(self) -> bool:
        """Проверяет доступность Pixabay API"""
        if not self.api_key:
            return False
        try:
            params = {
                "key": self.api_key,
                "q": "test",
                "image_type": "photo",
                "per_page": 1
            }
            response = requests.get(self.BASE_URL, params=params, timeout=5)
            return response.status_code == 200
        except requests.exceptions.ConnectionError:
            self.network_error = True
            return False
        except Exception:
            return False
    
    def search_image(self, query: str, width: int = 400, height: int = 300) -> BytesIO | None:
        """
        Ищет изображение по запросу и возвращает его как BytesIO
        
        Args:
            query: Поисковый запрос (на английском)
            width: Минимальная ширина
            height: Минимальная высота
            
        Returns:
            BytesIO с изображением или None если не найдено
        """
        if not self.api_key:
            return None
        
        try:
            params = {
                "key": self.api_key,
                "q": query,
                "image_type": "photo",
                "orientation": "horizontal",
                "min_width": width,
                "min_height": height,
                "safesearch": "true",
                "per_page": 5
            }
            
            response = requests.get(self.BASE_URL, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            hits = data.get("hits", [])
            
            if not hits:
                print(f"⚠️ Нет результатов для: {query}")
                return None
            
            # Берём первое подходящее изображение
            for hit in hits:
                image_url = hit.get("webformatURL")
                if image_url:
                    img_response = requests.get(image_url, timeout=15)
                    img_response.raise_for_status()
                    return BytesIO(img_response.content)
            
            return None
            
        except requests.exceptions.ConnectionError:
            self.network_error = True
            print(f"❌ Ошибка подключения к Pixabay. Возможно нужен VPN.")
            return None
        except Exception as e:
            print(f"❌ Ошибка при поиске картинки '{query}': {e}")
            return None
    
    def get_image_for_slide(self, title: str, content: str) -> BytesIO | None:
        """
        Генерирует поисковый запрос на основе заголовка и контента слайда
        
        Args:
            title: Заголовок слайда
            content: Текст слайда
            
        Returns:
            BytesIO с изображением или None
        """
        # Простая эвристика: берём ключевые слова из заголовка
        # Убираем короткие слова и общие термины
        words = title.lower().replace("'", "").replace('"', "").split()
        
        # Фильтруем общие слова
        stop_words = {'the', 'a', 'an', 'and', 'or', 'of', 'in', 'on', 'at', 'to', 'for', 
                      'with', 'by', 'from', 'as', 'is', 'are', 'was', 'were', 'be', 'been',
                      'introduction', 'conclusion', 'overview', 'summary', 'and', 'or'}
        
        keywords = [w for w in words if len(w) > 2 and w not in stop_words]
        
        if not keywords:
            # Если нет ключевых слов, берём из контента
            content_words = content.lower().split()[:10]
            keywords = [w for w in content_words if len(w) > 3 and w not in stop_words][:3]
        
        if keywords:
            query = " ".join(keywords[:4])  # Максимум 4 слова
            return self.search_image(query)
        
        return None
