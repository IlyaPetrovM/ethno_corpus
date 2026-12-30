from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QTextBrowser, QLabel, QCheckBox
from PyQt5.QtCore import Qt, QUrl
from hsluv import hpluv_to_rgb
import random
import os
import subprocess
import sys
from pathlib import Path
from html import escape
from ..utils import get_logger

logger = get_logger(__name__)


class SearchWidget(QWidget):
    """!
    @brief Поле запроса и список результатов
    """
    def __init__(self):
        """!
        @brief Строит виджет
        """
        super().__init__()
        self.on_search_callback = None
        self.tree_widget = None
        self.last_expanded_path = None
        self.search_results = []

        layout = QVBoxLayout()

        # Строка поиска
        search_layout = QHBoxLayout()
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Введите текст для поиска...")
        self.search_input.returnPressed.connect(self.on_search_clicked)
        self.search_btn = QPushButton("Искать")
        self.search_btn.clicked.connect(self.on_search_clicked)

        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_btn)

        self.strict_checkbox = QCheckBox("Строгий поиск")
        search_layout.addWidget(self.strict_checkbox)
        for symbol in ("?", "*"):
            button = QPushButton(symbol)
            button.setMaximumWidth(32)
            button.clicked.connect(lambda checked=False, s=symbol: self.search_input.insert(s))
            search_layout.addWidget(button)

        # Результаты поиска
        self.results_count_label = QLabel("Результатов: 0")
        self.results_browser = QTextBrowser()
        self.results_browser.setOpenLinks(False)
        self.results_browser.anchorClicked.connect(self.on_result_clicked)

        layout.addLayout(search_layout)
        guide = QLabel("Пробел разделяет слова; ? — один символ, * — любое число символов. "
                       "Строгий поиск: слова целиком и подряд; нестрогий: фрагменты по порядку.")
        guide.setWordWrap(True)
        layout.addWidget(guide)
        layout.addWidget(self.results_count_label)
        layout.addWidget(self.results_browser)

        self.setLayout(layout)

    def on_search_clicked(self):
        """!
        @brief Читает запрос, шлёт сигнал поиска
        """
        query = self.search_input.text().strip()
        if not query or not self.on_search_callback:
            return

        logger.info(f"Search query: {query}")
        self.on_search_callback(query)

    @staticmethod
    def _file_color(file_path: str, color_cache: dict) -> str:
        """!
        @brief Стабильный цвет файла
        @param file_path str
        @param color_cache dict
        @return str (HEX)
        """
        if file_path not in color_cache:
            hue = random.uniform(0, 360)
            r, g, b = hpluv_to_rgb([hue, 100, 95])
            color_cache[file_path] = "#{:02x}{:02x}{:02x}".format(
                int(r * 255), int(g * 255), int(b * 255)
            )
        return color_cache[file_path]

    def display_results(self, results: list):
        """!
        @brief Показ результатов с подсветкой
        @param results list
        """
        self.results_browser.clear()
        self.results_count_label.setText(f"Результатов: {len(results)}")
        self.search_results = results

        color_cache = {}
        html_content = '<div style="font-family: Arial; font-size: 10pt;">'

        for i, result in enumerate(results):
            context = result.get("context", "")
            file_path = result.get("file_path", "")
            bg_color = self._file_color(file_path, color_cache)

            html_content += f'<div style="margin-bottom: 4px; padding: 6px; background-color: {bg_color};">'
            file_name = result.get("file_name", "Без названия")
            file_path = result.get("file_path", "")
            html_content += f'<a href="result_{i}" style="color: #333; text-decoration: none; line-height: 1.5;">'
            html_content += f'<b>{escape(file_name)}</b><br><small>{escape(file_path)}</small><br>{context}</a>'
            html_content += f'<br><a href="folder_{i}">Открыть папку</a> | <a href="audio_{i}">Открыть аудио</a>'
            html_content += '</div>'

        html_content += '</div>'
        self.results_browser.setHtml(html_content)

    def on_result_clicked(self, url: QUrl):
        """!
        @brief Клик по результату открывает документ в дереве
        @param url QUrl
        """
        if not self.tree_widget:
            return

        # Парсим номер результата из URL
        anchor = url.toString()
        if anchor.startswith(("folder_", "audio_")):
            from PyQt5.QtWidgets import QMessageBox
            try:
                action, number = anchor.split("_", 1)
                document = Path(self.search_results[int(number)]["file_path"])
                target = document.parent
                if action == "audio":
                    extensions = {".mp3", ".wav", ".m4a", ".flac", ".ogg", ".wma", ".aac"}
                    target = next((p for p in document.parent.iterdir()
                                   if p.is_file() and p.stem.casefold() == document.stem.casefold()
                                   and p.suffix.lower() in extensions), None)
                    if target is None:
                        QMessageBox.information(self, "Аудио", "Аудиофайл с таким именем не найден рядом с документом.")
                        return
                if os.name == "nt":
                    os.startfile(str(target))
                else:
                    subprocess.Popen(["open" if sys.platform == "darwin" else "xdg-open", str(target)])
            except (OSError, ValueError, IndexError, KeyError) as exc:
                QMessageBox.warning(self, "Ошибка", f"Не удалось открыть: {exc}")
            return
        if anchor.startswith("result_"):
            try:
                result_idx = int(anchor.split("_")[1])
                if 0 <= result_idx < len(self.search_results):
                    result = self.search_results[result_idx]
                    file_path = result.get("file_path")
                    if file_path:
                        self.navigate_tree_to_document(file_path)
            except (ValueError, IndexError):
                pass

    def navigate_tree_to_document(self, file_path):
        """!
        @brief Раскрывает ветку документа в дереве
        @param file_path str
        """
        if not self.tree_widget:
            return

        root = self.tree_widget.invisibleRootItem()

        # Закрываем предыдущую открытую ветку
        if self.last_expanded_path:
            for item in self.last_expanded_path:
                self.tree_widget.collapseItem(item)

        # Поиск документа в дереве по file_path
        def search_and_expand(parent_item):
            """!
            @brief Рекурсивный поиск и раскрытие узла
            @param parent_item QTreeWidgetItem
            @return bool (найден)
            """
            for i in range(parent_item.childCount()):
                child = parent_item.child(i)
                stored_path = child.data(0, Qt.ItemDataRole.UserRole)

                if stored_path == file_path:
                    # Нашли документ - раскрываем все родительские узлы и сохраняем путь
                    expanded_items = []
                    current = child
                    while current:
                        parent = current.parent()
                        if parent and parent != root:
                            self.tree_widget.expandItem(parent)
                            expanded_items.append(parent)
                        current = parent

                    self.last_expanded_path = expanded_items
                    # Выбираем документ
                    self.tree_widget.setCurrentItem(child)
                    self.tree_widget.scrollToItem(child)
                    return True

                # Рекурсивно ищем в потомках
                if search_and_expand(child):
                    return True

            return False

        search_and_expand(root)
