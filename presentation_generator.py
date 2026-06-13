"""
Модуль для генерации презентаций PowerPoint с шаблонами в стиле RT
"""
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.oxml.ns import nsmap
from pptx.oxml import parse_xml
import os


# Цветовая палитра RT (Russia Today)
RT_COLORS = {
    'black': RGBColor(0, 0, 0),
    'dark_green': RGBColor(0, 100, 60),
    'rt_green': RGBColor(0, 150, 80),
    'light_green': RGBColor(140, 200, 100),
    'white': RGBColor(255, 255, 255),
    'gray': RGBColor(80, 80, 80),
    'light_gray': RGBColor(200, 200, 200),
}


class PresentationGenerator:
    """Генератор презентаций в стиле RT"""
    
    # Доступные шаблоны
    TEMPLATES = {
        'classic': 'Классический RT',
        'modern': 'Современный',
        'minimal': 'Минималистичный',
        'bold': 'Яркий акцент',
        'elegant': 'Элегантный'
    }
    
    def __init__(self, template: str = 'classic'):
        """
        Инициализация генератора
        
        Args:
            template: Название шаблона
        """
        self.template = template if template in self.TEMPLATES else 'classic'
        self.prs = Presentation()
        self.prs.slide_width = Inches(13.333)
        self.prs.slide_height = Inches(7.5)
    
    def generate_presentation(self, slides_data: list, title: str, author: str, output_path: str, images: list = None):
        """
        Генерирует презентацию
        
        Args:
            slides_data: Список словарей с данными слайдов
            title: Название презентации
            author: Автор
            output_path: Путь для сохранения
            images: Список BytesIO с изображениями (опционально)
        """
        # Создаем титульный слайд
        self._create_title_slide(title, author)
        
        # Создаем слайды с контентом
        for i, slide_data in enumerate(slides_data):
            image = images[i] if images and i < len(images) else None
            self._create_content_slide(slide_data, i + 1, image)
        
        # Сохраняем
        self.prs.save(output_path)
    
    def _create_title_slide(self, title: str, author: str):
        """Создает титульный слайд"""
        blank_layout = self.prs.slide_layouts[6]  # Пустой макет
        slide = self.prs.slides.add_slide(blank_layout)
        
        if self.template == 'classic':
            self._apply_classic_title(slide, title, author)
        elif self.template == 'modern':
            self._apply_modern_title(slide, title, author)
        elif self.template == 'minimal':
            self._apply_minimal_title(slide, title, author)
        elif self.template == 'bold':
            self._apply_bold_title(slide, title, author)
        elif self.template == 'elegant':
            self._apply_elegant_title(slide, title, author)
    
    def _create_content_slide(self, slide_data: dict, slide_num: int, image=None):
        """Создает слайд с контентом и опциональной картинкой"""
        blank_layout = self.prs.slide_layouts[6]
        slide = self.prs.slides.add_slide(blank_layout)
        
        if self.template == 'classic':
            self._apply_classic_content(slide, slide_data, slide_num, image)
        elif self.template == 'modern':
            self._apply_modern_content(slide, slide_data, slide_num, image)
        elif self.template == 'minimal':
            self._apply_minimal_content(slide, slide_data, slide_num, image)
        elif self.template == 'bold':
            self._apply_bold_content(slide, slide_data, slide_num, image)
        elif self.template == 'elegant':
            self._apply_elegant_content(slide, slide_data, slide_num, image)
    
    @staticmethod
    def _calc_font_size(content: str, base_size: int = 20) -> int:
        """Рассчитывает размер шрифта в зависимости от объёма контента"""
        lines = [l.strip() for l in content.split('\n') if l.strip()]
        num_lines = len(lines)
        total_chars = sum(len(l) for l in lines)
        
        if num_lines <= 4 and total_chars < 300:
            return base_size  # Мало контента — базовый размер
        elif num_lines <= 5 and total_chars < 450:
            return base_size - 2  # Средний — чуть меньше
        elif num_lines <= 6 and total_chars < 600:
            return base_size - 4  # Много — ещё меньше
        else:
            return base_size - 6  # Очень много — минимальный
    
    # ============ КЛАССИЧЕСКИЙ ШАБЛОН ============
    def _apply_classic_title(self, slide, title: str, author: str):
        """Классический титульный слайд RT"""
        # Черный фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['black']
        background.line.fill.background()
        
        # Зеленая полоса сверху
        top_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, Inches(0.15)
        )
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = RT_COLORS['rt_green']
        top_bar.line.fill.background()
        
        # Зеленая полоса снизу
        bottom_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, Inches(7.35), self.prs.slide_width, Inches(0.15)
        )
        bottom_bar.fill.solid()
        bottom_bar.fill.fore_color.rgb = RT_COLORS['rt_green']
        bottom_bar.line.fill.background()
        
        # Логотип RT (текст)
        logo_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(2), Inches(0.8))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(48)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['rt_green']
        
        # Заголовок
        title_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(2.5), Inches(11.7), Inches(1.5)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = title
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(44)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['white']
        title_para.alignment = PP_ALIGN.CENTER
        
        # Автор
        author_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(5), Inches(11.7), Inches(0.8)
        )
        author_frame = author_box.text_frame
        author_frame.text = f"Автор: {author}"
        author_para = author_frame.paragraphs[0]
        author_para.font.size = Pt(24)
        author_para.font.color.rgb = RT_COLORS['light_gray']
        author_para.alignment = PP_ALIGN.CENTER
    
    def _apply_classic_content(self, slide, slide_data: dict, slide_num: int, image=None):
        """Классический слайд контента с картинкой справа"""
        # Черный фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['black']
        background.line.fill.background()
        
        # Зеленая полоса сверху
        top_bar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, Inches(0.1)
        )
        top_bar.fill.solid()
        top_bar.fill.fore_color.rgb = RT_COLORS['rt_green']
        top_bar.line.fill.background()
        
        # Логотип
        logo_box = slide.shapes.add_textbox(Inches(0.3), Inches(0.2), Inches(1), Inches(0.5))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(28)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['rt_green']
        
        # Номер слайда
        num_box = slide.shapes.add_textbox(Inches(12.5), Inches(0.2), Inches(0.5), Inches(0.5))
        num_frame = num_box.text_frame
        num_frame.text = str(slide_num)
        num_para = num_frame.paragraphs[0]
        num_para.font.size = Pt(18)
        num_para.font.color.rgb = RT_COLORS['gray']
        
        # Заголовок слайда
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(1), Inches(12.3), Inches(1)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = slide_data.get('title', '')
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(36)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['rt_green']
        
        # Содержимое — текст слева (7.5 дюймов), картинка справа
        content_text = slide_data.get('content', '')
        
        # Если есть картинка — уменьшаем ширину текста и увеличиваем шрифт для компактности
        if image:
            text_width = Inches(7.8)
            # Добавляем картинку справа
            try:
                image.seek(0)  # Сбросить позицию в начало
                slide.shapes.add_picture(
                    image, 
                    Inches(8.6), Inches(2.2), 
                    width=Inches(4.3)
                )
            except Exception as e:
                print(f"⚠️ Не удалось добавить картинку: {e}")
                text_width = Inches(12.3)  # Возвращаем полную ширину если картинка не загрузилась
        else:
            text_width = Inches(12.3)
        
        content_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(2.2), text_width, Inches(4.3)
        )
        content_frame = content_box.text_frame
        content_frame.word_wrap = True
        content_frame.text = content_text
        # Применяем форматирование ко ВСЕМ параграфам - фиксированный размер 16pt
        for para in content_frame.paragraphs:
            para.font.size = Pt(16)
            para.font.color.rgb = RT_COLORS['white']
            para.line_spacing = 1.25
    
    # ============ СОВРЕМЕННЫЙ ШАБЛОН ============
    def _apply_modern_title(self, slide, title: str, author: str):
        """Современный титульный слайд"""
        # Темно-зеленый градиент фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['dark_green']
        background.line.fill.background()
        
        # Диагональная черная полоса
        diagonal = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(-2), Inches(4), Inches(20), Inches(0.3)
        )
        diagonal.fill.solid()
        diagonal.fill.fore_color.rgb = RT_COLORS['black']
        diagonal.line.fill.background()
        diagonal.rotation = -15
        
        # RT логотип
        logo_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.4), Inches(2), Inches(1))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(60)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['white']
        
        # Заголовок
        title_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(2.8), Inches(11.7), Inches(1.5)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = title
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(40)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['white']
        
        # Автор
        author_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(5.5), Inches(11.7), Inches(0.8)
        )
        author_frame = author_box.text_frame
        author_frame.text = f"Автор: {author}"
        author_para = author_frame.paragraphs[0]
        author_para.font.size = Pt(22)
        author_para.font.color.rgb = RT_COLORS['light_green']
    
    def _apply_modern_content(self, slide, slide_data: dict, slide_num: int, image=None):
        """Современный слайд контента с картинкой справа"""
        # Белый фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['white']
        background.line.fill.background()
        
        # Зеленая боковая панель
        sidebar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.4), self.prs.slide_height
        )
        sidebar.fill.solid()
        sidebar.fill.fore_color.rgb = RT_COLORS['rt_green']
        sidebar.line.fill.background()
        
        # Черная шапка
        header = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.4), 0, Inches(12.9), Inches(1.2)
        )
        header.fill.solid()
        header.fill.fore_color.rgb = RT_COLORS['black']
        header.line.fill.background()
        
        # RT в шапке
        logo_box = slide.shapes.add_textbox(Inches(0.6), Inches(0.25), Inches(1), Inches(0.7))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(32)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['rt_green']
        
        # Заголовок в шапке
        title_box = slide.shapes.add_textbox(
            Inches(2), Inches(0.3), Inches(10.5), Inches(0.8)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = slide_data.get('title', '')
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(28)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['white']
        
        # Содержимое — текст слева, картинка справа
        content_text = slide_data.get('content', '')
        
        if image:
            text_width = Inches(7.5)
            # Добавляем картинку справа
            try:
                image.seek(0)
                slide.shapes.add_picture(
                    image,
                    Inches(8.5), Inches(1.6),
                    width=Inches(4.3)
                )
            except Exception as e:
                print(f"⚠️ Не удалось добавить картинку: {e}")
                text_width = Inches(11.7)
        else:
            text_width = Inches(11.7)
        
        content_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(1.6), text_width, Inches(5.0)
        )
        content_frame = content_box.text_frame
        content_frame.word_wrap = True
        content_frame.text = content_text
        for para in content_frame.paragraphs:
            para.font.size = Pt(16)
            para.font.color.rgb = RT_COLORS['black']
            para.line_spacing = 1.25
        
        # Номер слайда
        num_box = slide.shapes.add_textbox(Inches(12.5), Inches(7), Inches(0.6), Inches(0.4))
        num_frame = num_box.text_frame
        num_frame.text = str(slide_num)
        num_para = num_frame.paragraphs[0]
        num_para.font.size = Pt(16)
        num_para.font.color.rgb = RT_COLORS['gray']
    
    # ============ МИНИМАЛИСТИЧНЫЙ ШАБЛОН ============
    def _apply_minimal_title(self, slide, title: str, author: str):
        """Минималистичный титульный слайд"""
        # Белый фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['white']
        background.line.fill.background()
        
        # Тонкая зеленая линия
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(4), Inches(3.5), Inches(5.3), Inches(0.03)
        )
        line.fill.solid()
        line.fill.fore_color.rgb = RT_COLORS['rt_green']
        line.line.fill.background()
        
        # RT
        logo_box = slide.shapes.add_textbox(Inches(5.8), Inches(1.5), Inches(2), Inches(1))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(72)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['black']
        
        # Заголовок
        title_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(3.8), Inches(11.7), Inches(1.5)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = title
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(36)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['black']
        title_para.alignment = PP_ALIGN.CENTER
        
        # Автор
        author_box = slide.shapes.add_textbox(
            Inches(0.8), Inches(5.8), Inches(11.7), Inches(0.8)
        )
        author_frame = author_box.text_frame
        author_frame.text = f"Автор: {author}"
        author_para = author_frame.paragraphs[0]
        author_para.font.size = Pt(20)
        author_para.font.color.rgb = RT_COLORS['gray']
        author_para.alignment = PP_ALIGN.CENTER
    
    def _apply_minimal_content(self, slide, slide_data: dict, slide_num: int, image=None):
        """Минималистичный слайд контента с картинкой справа"""
        # Белый фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['white']
        background.line.fill.background()
        
        # Верхняя зеленая линия
        top_line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, Inches(0.08)
        )
        top_line.fill.solid()
        top_line.fill.fore_color.rgb = RT_COLORS['rt_green']
        top_line.line.fill.background()
        
        # RT в углу
        logo_box = slide.shapes.add_textbox(Inches(0.4), Inches(0.2), Inches(1), Inches(0.6))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(24)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['black']
        
        # Заголовок
        title_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(1.2), Inches(12.3), Inches(1)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = slide_data.get('title', '')
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(32)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['rt_green']
        
        # Содержимое — текст слева, картинка справа
        content_text = slide_data.get('content', '')
        
        if image:
            text_width = Inches(7.5)
            try:
                image.seek(0)
                slide.shapes.add_picture(
                    image,
                    Inches(8.4), Inches(2.5),
                    width=Inches(4.4)
                )
            except Exception as e:
                print(f"⚠️ Не удалось добавить картинку: {e}")
                text_width = Inches(12.3)
        else:
            text_width = Inches(12.3)
        
        content_box = slide.shapes.add_textbox(
            Inches(0.5), Inches(2.5), text_width, Inches(4.0)
        )
        content_frame = content_box.text_frame
        content_frame.word_wrap = True
        content_frame.text = content_text
        for para in content_frame.paragraphs:
            para.font.size = Pt(16)
            para.font.color.rgb = RT_COLORS['black']
            para.line_spacing = 1.3
        
        # Нижняя линия
        bottom_line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, Inches(7.42), self.prs.slide_width, Inches(0.08)
        )
        bottom_line.fill.solid()
        bottom_line.fill.fore_color.rgb = RT_COLORS['rt_green']
        bottom_line.line.fill.background()
    
    # ============ ЯРКИЙ АКЦЕНТ ============
    def _apply_bold_title(self, slide, title: str, author: str):
        """Яркий титульный слайд"""
        # Ярко-зеленый фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['rt_green']
        background.line.fill.background()
        
        # Черный прямоугольник для текста
        text_box_bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(1), Inches(2), Inches(11.3), Inches(3.5)
        )
        text_box_bg.fill.solid()
        text_box_bg.fill.fore_color.rgb = RT_COLORS['black']
        text_box_bg.line.fill.background()
        
        # RT
        logo_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(2), Inches(1))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(56)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['white']
        
        # Заголовок
        title_box = slide.shapes.add_textbox(
            Inches(1.3), Inches(2.5), Inches(10.7), Inches(1.5)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = title
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(38)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['rt_green']
        title_para.alignment = PP_ALIGN.CENTER
        
        # Автор
        author_box = slide.shapes.add_textbox(
            Inches(1.3), Inches(4.5), Inches(10.7), Inches(0.8)
        )
        author_frame = author_box.text_frame
        author_frame.text = f"Автор: {author}"
        author_para = author_frame.paragraphs[0]
        author_para.font.size = Pt(22)
        author_para.font.color.rgb = RT_COLORS['white']
        author_para.alignment = PP_ALIGN.CENTER
    
    def _apply_bold_content(self, slide, slide_data: dict, slide_num: int, image=None):
        """Яркий слайд контента с картинкой"""
        # Черный фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['black']
        background.line.fill.background()
        
        # Зеленая боковая панель
        sidebar = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, Inches(4), self.prs.slide_height
        )
        sidebar.fill.solid()
        sidebar.fill.fore_color.rgb = RT_COLORS['rt_green']
        sidebar.line.fill.background()
        
        # Номер слайда на панели
        num_box = slide.shapes.add_textbox(Inches(1.2), Inches(3), Inches(2), Inches(1.5))
        num_frame = num_box.text_frame
        num_frame.text = str(slide_num)
        num_para = num_frame.paragraphs[0]
        num_para.font.size = Pt(72)
        num_para.font.bold = True
        num_para.font.color.rgb = RT_COLORS['white']
        num_para.alignment = PP_ALIGN.CENTER
        
        # RT на панели
        logo_box = slide.shapes.add_textbox(Inches(1.2), Inches(0.5), Inches(2), Inches(1))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(36)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['white']
        logo_para.alignment = PP_ALIGN.CENTER
        
        # Заголовок
        title_box = slide.shapes.add_textbox(
            Inches(4.5), Inches(0.5), Inches(8.5), Inches(1)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = slide_data.get('title', '')
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(32)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['rt_green']
        
        # Содержимое — текст сверху, картинка снизу-справа
        content_text = slide_data.get('content', '')
        
        # Добавляем картинку если есть
        if image:
            try:
                image.seek(0)
                slide.shapes.add_picture(
                    image,
                    Inches(8.5), Inches(4.0),
                    width=Inches(4.3)
                )
            except Exception as e:
                print(f"⚠️ Не удалось добавить картинку: {e}")
        
        # Определяем высоту текстового блока
        if image:
            text_height = Inches(3.2)
        else:
            text_height = Inches(5.0)
        
        content_box = slide.shapes.add_textbox(
            Inches(4.5), Inches(1.8), Inches(8.5), text_height
        )
        content_frame = content_box.text_frame
        content_frame.word_wrap = True
        content_frame.text = content_text
        for para in content_frame.paragraphs:
            para.font.size = Pt(16)
            para.font.color.rgb = RT_COLORS['white']
            para.line_spacing = 1.2
    
    # ============ ЭЛЕГАНТНЫЙ ШАБЛОН ============
    def _apply_elegant_title(self, slide, title: str, author: str):
        """Элегантный титульный слайд"""
        # Черный фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['black']
        background.line.fill.background()
        
        # Зеленая рамка
        border = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(0.5), Inches(12.3), Inches(6.5)
        )
        border.fill.background()
        border.line.color.rgb = RT_COLORS['rt_green']
        border.line.width = Pt(3)
        
        # RT
        logo_box = slide.shapes.add_textbox(Inches(5.5), Inches(1), Inches(2.5), Inches(1.2))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(64)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['rt_green']
        logo_para.alignment = PP_ALIGN.CENTER
        
        # Декоративная линия
        deco_line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(5), Inches(2.5), Inches(3.3), Inches(0.05)
        )
        deco_line.fill.solid()
        deco_line.fill.fore_color.rgb = RT_COLORS['light_green']
        deco_line.line.fill.background()
        
        # Заголовок
        title_box = slide.shapes.add_textbox(
            Inches(1), Inches(3), Inches(11.3), Inches(1.5)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = title
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(36)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['white']
        title_para.alignment = PP_ALIGN.CENTER
        
        # Автор
        author_box = slide.shapes.add_textbox(
            Inches(1), Inches(5.5), Inches(11.3), Inches(0.8)
        )
        author_frame = author_box.text_frame
        author_frame.text = f"Автор: {author}"
        author_para = author_frame.paragraphs[0]
        author_para.font.size = Pt(20)
        author_para.font.color.rgb = RT_COLORS['light_gray']
        author_para.alignment = PP_ALIGN.CENTER
    
    def _apply_elegant_content(self, slide, slide_data: dict, slide_num: int, image=None):
        """Элегантный слайд контента с картинкой справа"""
        # Черный фон
        background = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, self.prs.slide_height
        )
        background.fill.solid()
        background.fill.fore_color.rgb = RT_COLORS['black']
        background.line.fill.background()
        
        # Зеленая шапка с градиентным эффектом
        header = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, 0, 0, self.prs.slide_width, Inches(1.5)
        )
        header.fill.solid()
        header.fill.fore_color.rgb = RT_COLORS['dark_green']
        header.line.fill.background()
        
        # RT в шапке
        logo_box = slide.shapes.add_textbox(Inches(0.4), Inches(0.35), Inches(1), Inches(0.8))
        logo_frame = logo_box.text_frame
        logo_frame.text = "RT"
        logo_para = logo_frame.paragraphs[0]
        logo_para.font.size = Pt(36)
        logo_para.font.bold = True
        logo_para.font.color.rgb = RT_COLORS['white']
        
        # Заголовок в шапке
        title_box = slide.shapes.add_textbox(
            Inches(1.8), Inches(0.4), Inches(10.8), Inches(1)
        )
        title_frame = title_box.text_frame
        title_frame.word_wrap = True
        title_frame.text = slide_data.get('title', '')
        title_para = title_frame.paragraphs[0]
        title_para.font.size = Pt(28)
        title_para.font.bold = True
        title_para.font.color.rgb = RT_COLORS['white']
        
        # Содержимое — текст слева, картинка справа
        content_text = slide_data.get('content', '')
        
        if image:
            text_width = Inches(7.8)
            try:
                image.seek(0)
                slide.shapes.add_picture(
                    image,
                    Inches(8.5), Inches(1.9),
                    width=Inches(4.3)
                )
            except Exception as e:
                print(f"⚠️ Не удалось добавить картинку: {e}")
                text_width = Inches(12.1)
        else:
            text_width = Inches(12.1)
        
        content_box = slide.shapes.add_textbox(
            Inches(0.6), Inches(1.9), text_width, Inches(4.7)
        )
        content_frame = content_box.text_frame
        content_frame.word_wrap = True
        content_frame.text = content_text
        for para in content_frame.paragraphs:
            para.font.size = Pt(16)
            para.font.color.rgb = RT_COLORS['white']
            para.line_spacing = 1.25
        
        # Номер слайда
        num_box = slide.shapes.add_textbox(Inches(12.3), Inches(7), Inches(0.7), Inches(0.4))
        num_frame = num_box.text_frame
        num_frame.text = str(slide_num)
        num_para = num_frame.paragraphs[0]
        num_para.font.size = Pt(16)
        num_para.font.color.rgb = RT_COLORS['gray']
