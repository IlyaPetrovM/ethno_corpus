from typing import Optional
from ..utils.logger import get_logger

logger = get_logger(__name__)


class PassportExtractor:
    """!
    @brief Извлечение паспорта интервью
    """

    @staticmethod
    def extract(content: str) -> str:
        """!
        @brief Первый абзац как паспорт
        @param content str
        @return str (<=1000 симв., '' если пусто)
        """
        if not content:
            return ""

        lines = content.strip().split('\n')
        passport_lines = []

        # Собираем первые непустые строки до пустой строки
        for line in lines:
            stripped = line.strip()
            if stripped:
                passport_lines.append(stripped)
            elif passport_lines:  # первая пустая строка после текста
                break

        # Ограничиваем длину паспорта (обычно первый абзац 100-500 символов)
        passport = " ".join(passport_lines)
        return passport[:1000] if passport else ""
