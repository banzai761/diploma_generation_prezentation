"""
RT Presentation Generator
Десктопное приложение для автоматизированного создания презентаций
в корпоративном стиле Russia Today (RT)

Автор: Пикуев Александр
Дипломный проект для АНО "ТВ-Новости"
"""
import sys
import os
import shutil
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QTextEdit, QComboBox, QCheckBox, QPushButton,
    QFileDialog, QProgressBar, QMessageBox, QFrame
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QSettings
from PyQt6.QtGui import QFont

from deepseek_client import DeepSeekClient, LANGUAGES
from presentation_generator import PresentationGenerator
from pixabay_client import PixabayClient


# Стили в стиле RT
RT_STYLES = """
QMainWindow {
    background-color: #0a0a0a;
}

QWidget {
    background-color: #0a0a0a;
    color: #ffffff;
    font-family: 'Segoe UI', Arial, sans-serif;
}

QLabel {
    color: #ffffff;
    font-size: 13px;
}

QLabel#header_label {
    color: #00c853;
    font-size: 32px;
    font-weight: bold;
    padding: 5px;
}

QLabel#subheader_label {
    color: #888888;
    font-size: 13px;
    padding-bottom: 10px;
}

QLabel#section_label {
    color: #00c853;
    font-size: 13px;
    font-weight: bold;
    padding-top: 8px;
    padding-bottom: 3px;
}

QLineEdit {
    background-color: #1a1a1a;
    border: 2px solid #333333;
    border-radius: 6px;
    padding: 8px;
    color: #ffffff;
    font-size: 13px;
    selection-background-color: #00c853;
}

QLineEdit:focus {
    border: 2px solid #00c853;
}

QTextEdit {
    background-color: #1a1a1a;
    border: 2px solid #333333;
    border-radius: 6px;
    padding: 8px;
    color: #ffffff;
    font-size: 13px;
    selection-background-color: #00c853;
}

QTextEdit:focus {
    border: 2px solid #00c853;
}

QComboBox {
    background-color: #1a1a1a;
    border: 2px solid #333333;
    border-radius: 6px;
    padding: 8px;
    color: #ffffff;
    font-size: 13px;
}

QComboBox:focus {
    border: 2px solid #00c853;
}

QComboBox QAbstractItemView {
    background-color: #1a1a1a;
    border: 2px solid #00c853;
    color: #ffffff;
    selection-background-color: #00c853;
}

QCheckBox {
    color: #ffffff;
    font-size: 13px;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 20px;
    height: 20px;
    border: 2px solid #333333;
    border-radius: 4px;
    background-color: #1a1a1a;
}

QCheckBox::indicator:checked {
    background-color: #00c853;
    border: 2px solid #00c853;
}

QPushButton#generate_btn {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
        stop:0 #00c853, stop:1 #00a344);
    border: none;
    border-radius: 8px;
    padding: 12px 30px;
    color: #000000;
    font-size: 15px;
    font-weight: bold;
}

QPushButton#generate_btn:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
        stop:0 #00e676, stop:1 #00c853);
}

QPushButton#generate_btn:disabled {
    background-color: #333333;
    color: #666666;
}

QPushButton#browse_btn {
    background-color: #1a1a1a;
    border: 2px solid #333333;
    border-radius: 6px;
    padding: 8px 15px;
    color: #ffffff;
    font-size: 12px;
}

QPushButton#browse_btn:hover {
    border: 2px solid #00c853;
}

QProgressBar {
    border: 2px solid #333333;
    border-radius: 8px;
    text-align: center;
    color: #ffffff;
    font-size: 11px;
    font-weight: bold;
    height: 22px;
}

QProgressBar::chunk {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, 
        stop:0 #00c853, stop:1 #00a344);
    border-radius: 6px;
}

QFrame#card_frame {
    background-color: #141414;
    border: 2px solid #222222;
    border-radius: 10px;
}
"""


class GenerationWorker(QThread):
    """Поток для генерации презентации"""
    progress = pyqtSignal(int, str)
    finished = pyqtSignal(bool, str, bool)  # success, result/path, vpn_needed
    
    def __init__(self, text: str, title: str, author: str, template: str, 
                 clean_text: bool, num_slides: int, target_lang: str, do_translate: bool,
                 include_images: bool = True):
        super().__init__()
        self.text = text
        self.title = title
        self.author = author
        self.template = template
        self.clean_text = clean_text
        self.num_slides = num_slides
        self.target_lang = target_lang
        self.do_translate = do_translate
        self.include_images = include_images
        self.deepseek = DeepSeekClient()
        self.pixabay = PixabayClient() if include_images else None
    
    def run(self):
        try:
            processed_text = self.text
            
            # Шаг 1: Перевод если включен
            if self.do_translate:
                lang_names = {'ru': 'русский', 'en': 'английский', 'tr': 'турецкий', 'es': 'испанский', 'ar': 'арабский'}
                lang_display = lang_names.get(self.target_lang, self.target_lang)
                self.progress.emit(5, f"🌐 Перевод на {lang_display}...")
                processed_text = self.deepseek.translate_text(processed_text, self.target_lang)
            
            # Шаг 2: Очистка текста если нужно
            if self.clean_text:
                self.progress.emit(20, "🧹 Очистка текста...")
                processed_text = self.deepseek.clean_text(processed_text)
            
            # Шаг 3: Разбиение на слайды
            self.progress.emit(40, "📊 Создание слайдов...")
            slides_data = self.deepseek.split_into_slides(processed_text, self.num_slides)
            
            # Шаг 3.5: Загрузка картинок для слайдов
            images = []
            if self.pixabay and slides_data:
                self.progress.emit(50, "🖼️ Поиск картинок...")
                for i, slide in enumerate(slides_data):
                    keywords = slide.get('image_keywords', '')
                    if keywords:
                        image = self.pixabay.search_image(keywords)
                        if image:
                            images.append(image)
                        else:
                            images.append(None)
                    else:
                        images.append(None)
            
            # Шаг 4: Генерация презентации
            self.progress.emit(70, "🎨 Применение шаблона...")
            generator = PresentationGenerator(self.template)
            
            output_path = os.path.join(os.path.expanduser("~"), "Documents", f"temp_{self.title}.pptx")
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            self.progress.emit(90, "💾 Сохранение...")
            generator.generate_presentation(slides_data, self.title, self.author, output_path, images)
            
            self.progress.emit(100, "✅ Готово!")
            # Проверяем, нужен ли VPN для картинок
            vpn_needed = self.pixabay.network_error if self.pixabay else False
            self.finished.emit(True, output_path, vpn_needed)
            
        except Exception as e:
            import traceback
            print(f"❌ Ошибка при генерации: {e}")
            print(traceback.format_exc())
            self.finished.emit(False, str(e), False)


class MainWindow(QMainWindow):
    """Главное окно приложения"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("RT Presentation Generator")
        self.setMinimumSize(900, 700)
        self.resize(1000, 870)
        self.worker = None
        
        # Загружаем сохраненные настройки
        self.settings = QSettings("RT", "PresentationGenerator")
        self.saved_path = self.settings.value("save_path", "")
        
        self.setup_ui()
        self.apply_styles()
    
    def setup_ui(self):
        """Настройка интерфейса"""
        main_container = QWidget()
        self.setCentralWidget(main_container)
        
        main_layout = QVBoxLayout(main_container)
        main_layout.setContentsMargins(20, 15, 20, 15)
        main_layout.setSpacing(15)
        
        # ===== ЗАГОЛОВОК =====
        header_frame = QFrame()
        header_frame.setObjectName("card_frame")
        header_layout = QVBoxLayout(header_frame)
        header_layout.setContentsMargins(15, 10, 15, 10)
        
        logo_label = QLabel("RT")
        logo_label.setStyleSheet("font-size: 42px; font-weight: bold; color: #00c853;")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(logo_label)
        
        title_label = QLabel("Генератор презентаций")
        title_label.setObjectName("header_label")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(title_label)
        
        subtitle_label = QLabel("Автоматизированное создание презентаций в корпоративном стиле")
        subtitle_label.setObjectName("subheader_label")
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(subtitle_label)
        
        main_layout.addWidget(header_frame)
        
        # ===== ОСНОВНОЙ КОНТЕНТ =====
        content_layout = QHBoxLayout()
        content_layout.setSpacing(15)
        
        # === ЛЕВАЯ КОЛОНКА ===
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(12)
        
        # Название и автор
        info_frame = QFrame()
        info_frame.setObjectName("card_frame")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setContentsMargins(15, 12, 15, 12)
        
        title_section = QLabel("Название презентации")
        title_section.setObjectName("section_label")
        info_layout.addWidget(title_section)
        
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("Введите название презентации...")
        info_layout.addWidget(self.title_input)
        
        author_section = QLabel("Автор")
        author_section.setObjectName("section_label")
        info_layout.addWidget(author_section)
        
        self.author_input = QLineEdit()
        self.author_input.setPlaceholderText("Введите имя автора...")
        info_layout.addWidget(self.author_input)
        
        left_layout.addWidget(info_frame)
        
        # Текст
        text_frame = QFrame()
        text_frame.setObjectName("card_frame")
        text_layout = QVBoxLayout(text_frame)
        text_layout.setContentsMargins(15, 12, 15, 12)
        
        text_section = QLabel("Текст для презентации")
        text_section.setObjectName("section_label")
        text_layout.addWidget(text_section)
        
        self.text_input = QTextEdit()
        self.text_input.setPlaceholderText(
            "Вставьте текст для презентации...\n\n"
            "Например:\n"
            "Сегодня мы обсудим результаты работы за квартал. "
            "Основные достижения включают увеличение продаж на 25%, "
            "запуск нового продукта и расширение команды."
        )
        self.text_input.setMinimumHeight(200)
        text_layout.addWidget(self.text_input)
        
        left_layout.addWidget(text_frame)
        
        # Путь сохранения
        path_frame = QFrame()
        path_frame.setObjectName("card_frame")
        path_layout = QVBoxLayout(path_frame)
        path_layout.setContentsMargins(15, 12, 15, 12)
        
        path_section = QLabel("Папка для сохранения")
        path_section.setObjectName("section_label")
        path_layout.addWidget(path_section)
        
        path_input_layout = QHBoxLayout()
        self.path_input = QLineEdit()
        self.path_input.setPlaceholderText("По умолчанию: Документы")
        # Загружаем сохраненный путь
        if self.saved_path and os.path.exists(self.saved_path):
            self.path_input.setText(self.saved_path)
        path_input_layout.addWidget(self.path_input)
        
        browse_btn = QPushButton("📁 Обзор")
        browse_btn.setObjectName("browse_btn")
        browse_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        browse_btn.clicked.connect(self.on_browse_click)
        path_input_layout.addWidget(browse_btn)
        
        path_layout.addLayout(path_input_layout)
        left_layout.addWidget(path_frame)
        
        left_layout.addStretch()
        
        # === ПРАВАЯ КОЛОНКА ===
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(12)
        
        # Настройки
        settings_frame = QFrame()
        settings_frame.setObjectName("card_frame")
        settings_layout = QVBoxLayout(settings_frame)
        settings_layout.setContentsMargins(15, 12, 15, 12)
        
        settings_title = QLabel("⚙️ Настройки")
        settings_title.setObjectName("section_label")
        settings_layout.addWidget(settings_title)
        
        # Шаблон
        template_label = QLabel("Шаблон оформления:")
        settings_layout.addWidget(template_label)
        
        self.template_combo = QComboBox()
        self.template_combo.addItem("🎨 Классический RT", "classic")
        self.template_combo.addItem("🌟 Современный", "modern")
        self.template_combo.addItem("✨ Минималистичный", "minimal")
        self.template_combo.addItem("🔥 Яркий акцент", "bold")
        self.template_combo.addItem("💎 Элегантный", "elegant")
        settings_layout.addWidget(self.template_combo)
        
        settings_layout.addSpacing(8)
        
        # Количество слайдов
        slides_label = QLabel("Количество слайдов:")
        settings_layout.addWidget(slides_label)
        
        self.slides_combo = QComboBox()
        for num in [5, 10, 15, 20, 25, 30]:
            self.slides_combo.addItem(f"{num} слайдов", num)
        self.slides_combo.setCurrentIndex(1)
        settings_layout.addWidget(self.slides_combo)
        
        settings_layout.addSpacing(8)
        
        # Язык
        lang_label = QLabel("Язык презентации:")
        settings_layout.addWidget(lang_label)
        
        self.lang_combo = QComboBox()
        for code, name in LANGUAGES.items():
            self.lang_combo.addItem(name, code)
        self.lang_combo.currentIndexChanged.connect(self.on_lang_changed)
        settings_layout.addWidget(self.lang_combo)
        
        right_layout.addWidget(settings_frame)
        
        # Опции
        options_frame = QFrame()
        options_frame.setObjectName("card_frame")
        options_layout = QVBoxLayout(options_frame)
        options_layout.setContentsMargins(15, 12, 15, 12)
        
        options_title = QLabel("🔧 Опции обработки")
        options_title.setObjectName("section_label")
        options_layout.addWidget(options_title)
        
        self.clean_checkbox = QCheckBox("🧹 Очистить текст")
        self.clean_checkbox.setChecked(False)
        options_layout.addWidget(self.clean_checkbox)
        
        clean_desc = QLabel("Удаляет URL, email, сокращает на 30-40%")
        clean_desc.setStyleSheet("color: #888888; font-size: 11px; padding-left: 28px;")
        clean_desc.setWordWrap(True)
        options_layout.addWidget(clean_desc)
        
        options_layout.addSpacing(10)
        
        self.translate_checkbox = QCheckBox("🌐 Перевести на выбранный язык")
        self.translate_checkbox.setChecked(False)
        self.translate_checkbox.setEnabled(False)
        self.translate_checkbox.stateChanged.connect(self.on_translate_checkbox_clicked)
        options_layout.addWidget(self.translate_checkbox)
        
        self.trans_desc = QLabel("Выберите язык отличный от русского для перевода")
        self.trans_desc.setStyleSheet("color: #888888; font-size: 11px; padding-left: 28px;")
        self.trans_desc.setWordWrap(True)
        options_layout.addWidget(self.trans_desc)
        
        options_layout.addStretch()
        right_layout.addWidget(options_frame)
        
        # Кнопка генерации
        button_frame = QFrame()
        button_frame.setObjectName("card_frame")
        button_layout = QVBoxLayout(button_frame)
        button_layout.setContentsMargins(15, 12, 15, 12)
        
        self.generate_btn = QPushButton("Сгенерировать презентацию")
        self.generate_btn.setObjectName("generate_btn")
        self.generate_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.generate_btn.clicked.connect(self.on_generate_click)
        button_layout.addWidget(self.generate_btn, alignment=Qt.AlignmentFlag.AlignCenter)
        
        right_layout.addWidget(button_frame)
        
        # Прогресс
        progress_frame = QFrame()
        progress_frame.setObjectName("card_frame")
        progress_layout = QVBoxLayout(progress_frame)
        progress_layout.setContentsMargins(15, 10, 15, 10)
        
        self.progress_label = QLabel("")
        self.progress_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.progress_label.setStyleSheet("color: #00c853; font-size: 13px;")
        progress_layout.addWidget(self.progress_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.hide()
        progress_layout.addWidget(self.progress_bar)
        
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #888888; font-size: 11px;")
        progress_layout.addWidget(self.status_label)
        
        right_layout.addWidget(progress_frame)
        
        right_layout.addStretch()
        
        # Добавляем колонки
        content_layout.addWidget(left_widget, 3)
        content_layout.addWidget(right_widget, 2)
        
        main_layout.addLayout(content_layout, 1)
        
        # Футер
        footer = QLabel("© 2026 АНО «ТВ-Новости» | Дипломный проект Пикуев А.В.")
        footer.setStyleSheet("color: #444444; font-size: 10px;")
        footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(footer)
    
    def on_lang_changed(self):
        """Автоматическое управление чекбоксом перевода при смене языка"""
        target_lang = self.lang_combo.currentData()
        if target_lang == 'ru':
            # Русский — снимаем галочку и разрешаем ручное управление
            self.translate_checkbox.setChecked(False)
            self.translate_checkbox.setEnabled(False)
            self.trans_desc.setText("Выберите язык отличный от русского для перевода")
        else:
            # Не русский — автоматически ставим галочку и блокируем снятие
            self.translate_checkbox.setChecked(True)
            self.translate_checkbox.setEnabled(False)
            lang_name = LANGUAGES.get(target_lang, '')
            self.trans_desc.setText(f"Текст будет переведён на: {lang_name}")
    
    def on_translate_checkbox_clicked(self, state):
        """Запрещаем снимать галочку перевода если выбран не русский язык"""
        target_lang = self.lang_combo.currentData()
        if target_lang != 'ru' and not self.translate_checkbox.isChecked():
            # Принудительно возвращаем галочку если язык не русский
            self.translate_checkbox.setChecked(True)
    
    def on_browse_click(self):
        """Выбор папки для сохранения"""
        current_path = self.path_input.text().strip()
        if not current_path or not os.path.exists(current_path):
            current_path = os.path.expanduser("~")
        
        folder = QFileDialog.getExistingDirectory(
            self,
            "Выберите папку для сохранения презентаций",
            current_path
        )
        
        if folder:
            self.path_input.setText(folder)
            # Сохраняем в настройки
            self.settings.setValue("save_path", folder)
            self.saved_path = folder
    
    def apply_styles(self):
        """Применение стилей"""
        self.setStyleSheet(RT_STYLES)
    
    def on_generate_click(self):
        """Обработчик нажатия кнопки генерации"""
        title = self.title_input.text().strip()
        author = self.author_input.text().strip()
        text = self.text_input.toPlainText().strip()
        
        if not title:
            QMessageBox.warning(self, "Ошибка", "Введите название презентации!")
            return
        
        if not author:
            QMessageBox.warning(self, "Ошибка", "Введите имя автора!")
            return
        
        if not text:
            QMessageBox.warning(self, "Ошибка", "Введите текст для презентации!")
            return
        
        # Получаем настройки
        template = self.template_combo.currentData()
        num_slides = self.slides_combo.currentData()
        target_lang = self.lang_combo.currentData()
        clean_text = self.clean_checkbox.isChecked()
        do_translate = self.translate_checkbox.isChecked()
        
        # Определяем путь сохранения
        save_folder = self.path_input.text().strip()
        
        # Если путь не указан или не существует - используем сохраненный
        if not save_folder or not os.path.exists(save_folder):
            if self.saved_path and os.path.exists(self.saved_path):
                save_folder = self.saved_path
            else:
                save_folder = os.path.join(os.path.expanduser("~"), "Documents")
        
        file_path = os.path.join(save_folder, f"{title}.pptx")
        
        # Проверяем существование файла
        if os.path.exists(file_path):
            reply = QMessageBox.question(
                self,
                "Файл существует",
                f"Файл '{title}.pptx' уже существует.\nПерезаписать?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if reply == QMessageBox.StandardButton.No:
                return
        
        # Блокируем кнопку
        self.generate_btn.setEnabled(False)
        self.generate_btn.setText("⏳ Генерация...")
        self.progress_bar.show()
        self.progress_bar.setValue(0)
        self.progress_label.setText("Подготовка...")
        self.status_label.setText("Инициализация...")
        
        # Запускаем генерацию
        self.worker = GenerationWorker(
            text, title, author, template, 
            clean_text, num_slides, target_lang, do_translate,
            include_images=True
        )
        self.worker.progress.connect(self.on_progress_update)
        self.worker.finished.connect(lambda success, result, vpn_needed: self.on_generation_finished(success, result, file_path, vpn_needed))
        self.worker.start()
    
    def on_progress_update(self, value: int, message: str):
        """Обновление прогресса"""
        self.progress_bar.setValue(value)
        self.progress_label.setText(message)
        
        if value < 20:
            self.status_label.setText("ИИ обрабатывает текст...")
        elif value < 40:
            self.status_label.setText("Анализ структуры...")
        elif value < 60:
            self.status_label.setText("Создание слайдов...")
        elif value < 80:
            self.status_label.setText("Применение шаблона...")
        elif value < 100:
            self.status_label.setText("Сохранение файла...")
    
    def on_generation_finished(self, success: bool, result: str, target_path: str, vpn_needed: bool = False):
        """Обработка завершения генерации"""
        self.generate_btn.setEnabled(True)
        self.generate_btn.setText("🚀 Сгенерировать презентацию")
        
        if success:
            # Копируем файл из temp в выбранную папку
            try:
                shutil.copy2(result, target_path)
                os.remove(result)  # Удаляем temp файл
                
                # Формируем сообщение
                msg_text = (f"Презентация успешно создана!\n\n📁 Сохранено в:\n{target_path}\n\n"
                           f"✨ Количество слайдов: {self.slides_combo.currentData()}\n"
                           f"🎨 Шаблон: {self.template_combo.currentText()}\n"
                           f"🌐 Язык: {self.lang_combo.currentText()}")
                
                # Добавляем предупреждение о VPN если картинки не загрузились
                if vpn_needed:
                    msg_text += "\n\n⚠️ ВНИМАНИЕ:\nДля добавления картинок в презентацию требуется VPN.\n"
                    msg_text += "Без VPN презентация создана только с текстом.\n"
                    msg_text += "Включите VPN и попробуйте снова, чтобы добавить изображения."
                    QMessageBox.warning(self, "Готово (без картинок)", msg_text)
                else:
                    QMessageBox.information(self, "Успех! 🎉", msg_text)
                
                self.status_label.setText("Готово! ✅")
                self.progress_label.setText("Презентация создана!")
                
            except Exception as e:
                QMessageBox.warning(
                    self,
                    "Внимание",
                    f"Презентация создана, но не удалось сохранить в выбранную папку:\n{e}\n\n"
                    f"Файл сохранён в: {result}"
                )
        else:
            
            QMessageBox.critical(
                self,
                "Ошибка",
                f"Не удалось создать презентацию:<br><br><code>{result}</code>"
            )


def main():
    """Точка входа в приложение"""
    app = QApplication(sys.argv)
    
    font = QFont("Segoe UI", 10)
    font.setStyleHint(QFont.StyleHint.SansSerif)
    app.setFont(font)
    
    window = MainWindow()
    window.show()
    
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
