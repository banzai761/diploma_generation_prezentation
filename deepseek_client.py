"""
Модуль для работы с DeepSeek API
"""
import os
import json
from openai import OpenAI
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()


# Доступные языки перевода
LANGUAGES = {
    'ru': '🇷🇺 Русский',
    'en': '🇬🇧 English',
    'tr': '🇹🇷 Türkçe',
    'es': '🇪🇸 Español',
    'ar': '🇸🇦 العربية'
}


class DeepSeekClient:
    """Клиент для работы с DeepSeek API"""
    
    def __init__(self):
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise ValueError("API ключ не найден! Проверь файл .env")
        
        self.client = OpenAI(
            api_key=api_key,
            base_url="https://api.deepseek.com/v1"
        )
    
    def translate_text(self, text: str, target_lang: str) -> str:
        """
        Переводит текст на выбранный язык
        """
        if not target_lang:
            return text
        
        lang_names = {
            'ru': 'Russian',
            'en': 'English',
            'tr': 'Turkish',
            'es': 'Spanish',
            'ar': 'Arabic'
        }
        
        target_language = lang_names.get(target_lang)
        if not target_language:
            return text
        
        prompt = f"""Translate the following text to {target_language}.

CRITICAL RULES:
1. Translate EVERYTHING completely. Do not skip any sentences.
2. Preserve the original structure and formatting (bullet points, line breaks).
3. Keep the same number of paragraphs and bullet points.
4. If the text is already in {target_language}, return it unchanged.

Text to translate:
{text}

Provide ONLY the translation, nothing else:"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": f"You are a professional translator. Translate the entire text to {target_language}. Be thorough and complete. Preserve all formatting and structure."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.2,
                max_tokens=8000,
                top_p=0.95
            )
            
            translated = response.choices[0].message.content.strip()
            
            # Возвращаем результат если он не пустой
            if translated and len(translated) > 0:
                return translated
            return text
            
        except Exception as e:
            print(f"Ошибка при переводе: {e}")
            return text
    
    def clean_text(self, text: str) -> str:
        """
        Очищает текст: удаляет ссылки, лишние символы, сокращает
        """
        prompt = f"""Clean the following text for a presentation.

REMOVE:
- URLs, emails, phone numbers
- Hashtags, mentions
- Markdown symbols
- Excessive punctuation
- Empty lines

KEEP the main content, make it concise.

Text:
{text}

Cleaned text:"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "Clean and optimize text for presentations."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=4000,
                top_p=0.95
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            print(f"Ошибка при очистке текста: {e}")
            return text
    
    def split_into_slides(self, text: str, num_slides: int = 10) -> list:
        """
        Разбивает текст (уже переведённый если нужно) на слайды с ПЛОТНЫМ заполнением
        """
        prompt = f"""Create EXACTLY {num_slides} presentation slides from this text:

{text}

RULES:
1. Create EXACTLY {num_slides} slides
2. Each slide: 3-5 full sentences as ONE flowing paragraph (NOT bullet points)
3. If text is short — EXPAND with details and examples
4. Fill each slide 80-100% with content
5. Use SHORT titles (2-5 words)
6. VERY IMPORTANT: Write ALL content in the SAME LANGUAGE as the input text above
7. image_keywords: 2-4 English keywords for photo search

Return JSON:
[
    {{"title": "Title", "content": "Full paragraph with 3-5 sentences.", "image_keywords": "english keywords"}}
]"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": f"Create {num_slides} presentation slides. Each slide must have 3-5 full sentences as a flowing paragraph. EXPAND any short content significantly. Make every slide FULL (50-100% content density). Output in the same language as the input text."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=8000,
                top_p=0.95
            )
            
            content = response.choices[0].message.content.strip()
            
            # Извлекаем JSON
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            content = content.strip()
            
            try:
                slides = json.loads(content)
            except json.JSONDecodeError:
                start = content.find('[')
                end = content.rfind(']')
                if start != -1 and end != -1:
                    slides = json.loads(content[start:end+1])
                else:
                    raise ValueError("Invalid JSON")
            
            if isinstance(slides, list):
                # Дополняем если мало слайдов
                while len(slides) < num_slides:
                    idx = len(slides)
                    slides.append({
                        "title": f"Дополнительная информация {idx+1}",
                        "content": "Ключевые аспекты этой темы. Поддерживающий контекст и дополнительные детали. Практическое применение и примеры использования.",
                        "image_keywords": f"business presentation {idx}"
                    })
                
                slides = slides[:num_slides]
                
                # Нормализуем контент каждого слайда и добавляем image_keywords если отсутствуют
                for slide in slides:
                    slide['content'] = self._normalize_slide_content(slide)
                    if 'image_keywords' not in slide or not slide['image_keywords']:
                        slide['image_keywords'] = self._generate_image_keywords(slide)
                
                return slides
            
            return self._create_basic_slides(text, num_slides)
                
        except Exception as e:
            print(f"Ошибка при разбиении на слайды: {e}")
            return self._create_basic_slides(text, num_slides)
    
    def _normalize_slide_content(self, slide: dict) -> str:
        """Нормализует контент: убирает bullet point markers, сохраняет весь текст"""
        content_text = slide.get('content', '')
        
        # Убираем bullet point markers если есть (оставляя текст)
        content_text = content_text.replace('• ', '').replace('•', '')
        content_text = content_text.replace('- ', '').replace('* ', '')
        content_text = content_text.replace('\\n', ' ').replace('  ', ' ')
        
        return content_text.strip()
    
    def _generate_image_keywords(self, slide: dict) -> str:
        """Генерирует ключевые слова для поиска картинки на основе заголовка и контента"""
        title = slide.get('title', '').lower()
        content = slide.get('content', '').lower()
        
        # Словарь для сопоставления тем с ключевыми словами
        topic_keywords = {
            'business': 'business corporate office',
            'technology': 'technology digital innovation',
            'marketing': 'marketing strategy digital',
            'finance': 'finance economy money',
            'health': 'healthcare medical hospital',
            'education': 'education learning school',
            'nature': 'nature landscape environment',
            'science': 'science research laboratory',
            'art': 'art creative design',
            'travel': 'travel tourism vacation',
            'food': 'food cuisine restaurant',
            'sport': 'sport fitness exercise',
            'music': 'music concert instrument',
            'history': 'history ancient monument',
            'culture': 'culture tradition festival'
        }
        
        # Ищем соответствие теме
        for topic, keywords in topic_keywords.items():
            if topic in title or topic in content:
                return keywords
        
        # Если не нашли, возвращаем общие ключевые слова
        words = title.split()[:3] if title else ['abstract', 'concept']
        return ' '.join(words) if words else 'abstract background'
    
    def _generate_rich_content(self, title: str, existing: str) -> str:
        """Генерирует контент для разреженного слайда"""
        prompt = f"""Create 5 concise bullet points for a presentation slide.

Slide Title: {title}
Existing content: {existing}

Rules:
- Exactly 5 bullet points
- Each bullet: 1 concise sentence (10-20 words)
- No more than 5 points!

Return ONLY the bullet points:"""

        try:
            response = self.client.chat.completions.create(
                model="deepseek-chat",
                messages=[
                    {"role": "system", "content": "Create concise presentation content. Exactly 5 bullet points, each 1 short sentence."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.5,
                max_tokens=1000,
                top_p=0.95
            )
            
            result = response.choices[0].message.content.strip()
            if result and len(result) > 50:
                return result
                
        except Exception as e:
            print(f"Ошибка при генерации контента: {e}")
        
        # Fallback - абзац вместо bullet points
        return f"{title}: ключевые аспекты и практическое применение. Важные соображения и рекомендации. Связанные концепции и основные выводы."
    
    def _create_basic_slides(self, text: str, num_slides: int) -> list:
        """Базовое создание слайдов с image_keywords"""
        sentences = [s.strip() for s in text.replace('!', '.').replace('?', '.').split('.') if len(s.strip()) > 10]
        
        slides = []
        
        for i in range(num_slides):
            if i == 0:
                title = "Введение"
                content = "Обзор основной темы и целей. Ключевые моменты, которые будут рассмотрены. Контекст и начальная информация."
                image_keywords = "business presentation introduction"
                if sentences:
                    content += " " + sentences[0]
                    
            elif i == num_slides - 1:
                title = "Заключение"
                content = "Сводка ключевых выводов и результатов. Основные заключения из анализа. Рекомендации для будущих действий."
                image_keywords = "success achievement conclusion"
                
            else:
                title = f"Основной момент {i}"
                start = (i - 1) * 2
                content_parts = []
                
                # Добавляем реальные предложения
                for j in range(4):
                    idx = start + j
                    if idx < len(sentences):
                        content_parts.append(sentences[idx])
                
                # Дополняем если мало
                while len(content_parts) < 3:
                    content_parts.append(f"Дополнительный контекст и детали для раздела.")
                
                content = " ".join(content_parts[:5])
                image_keywords = f"abstract concept professional {i}"
            
            slides.append({
                "title": title, 
                "content": content,
                "image_keywords": image_keywords
            })
        
        return slides
