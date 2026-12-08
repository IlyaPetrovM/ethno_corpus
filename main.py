#!/usr/bin/env python3
import sys
from pathlib import Path

# Добавляем ethno_corpus в путь поиска
sys.path.insert(0, str(Path(__file__).parent))

from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QProgressBar, QVBoxLayout
from PyQt5.QtCore import Qt
from ethno_corpus.utils import get_logger

logger = get_logger(__name__)


def main():
    """!
    @brief Точка входа GUI
    @note sys.argv[1] - папка с документами (опц.)
    @return exit code
    """
    logger.info("Starting application...")
    app = QApplication(sys.argv)

    # MainWindow performs synchronous setup (database read and tree creation).
    # Keep a visible, non-interactive splash while that work is in progress.
    splash = QWidget(flags=Qt.WindowType.SplashScreen | Qt.WindowType.FramelessWindowHint)
    splash.setFixedSize(420, 120)
    splash_layout = QVBoxLayout(splash)
    splash_layout.setContentsMargins(24, 18, 24, 18)
    splash_label = QLabel("Запуск приложения…")
    splash_bar = QProgressBar()
    splash_bar.setRange(0, 100)
    splash_bar.setValue(0)
    splash_layout.addWidget(splash_label)
    splash_layout.addWidget(splash_bar)
    splash.show()
    app.processEvents()

    # Import the application modules only after the splash is painted.  The
    # document/Whoosh stack is relatively heavy and used to delay any visible
    # window on cold start.
    from ethno_corpus.ui import MainWindow

    def report_startup(value, message):
        splash_bar.setValue(value)
        splash_label.setText(message)
        app.processEvents()

    # Получаем папку из параметра командной строки (если передана)
    input_dir = None
    if len(sys.argv) > 1:
        input_dir = sys.argv[1]
        logger.info(f"Input folder from command line: {input_dir}")

    window = MainWindow(input_dir=input_dir, startup_progress=report_startup)
    window.show()
    splash.close()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
