import re
from typing import List, Tuple
from difflib import SequenceMatcher
from ..utils.logger import get_logger

logger = get_logger(__name__)


class Morphology:
    """!
    @brief Поиск по префиксам и похожести слов
    """

    MIN_SIMILARITY = 0.8  # Порог похожести (80%)

    @staticmethod
    def find_prefix_matches(word: str, text: str) -> List[str]:
        """!
        @brief Слова текста с префиксом word
        @param word str
        @param text str
        @return List[str] (уникальные)
        """
        pattern = r'\b' + re.escape(word.lower()) + r'\w*'
        matches = re.findall(pattern, text.lower())
        return list(set(matches))  # Уникальные слова

    @staticmethod
    def similarity(word1: str, word2: str) -> float:
        """!
        @brief Похожесть слов
        @param word1 str
        @param word2 str
        @return float 0..1
        """
        matcher = SequenceMatcher(None, word1.lower(), word2.lower())
        return matcher.ratio()

    @staticmethod
    def find_similar_words(word: str, text: str, min_similarity: float = 0.8) -> List[str]:
        """!
        @brief Слова текста, похожие на word
        @param word str
        @param text str
        @param min_similarity float=0.8
        @return List[str]
        """
        words = re.findall(r'\b\w+\b', text.lower())
        similar = []

        for w in set(words):
            if Morphology.similarity(word.lower(), w) >= min_similarity:
                similar.append(w)

        return similar

    @staticmethod
    def find_in_context(query_words: List[str], text: str, context_words: int = 20) -> List[dict]:
        """!
        @brief Вхождения (точно/префикс) с контекстом ±N слов
        @param query_words List[str]
        @param text str
        @param context_words int=20
        @return List[dict{position,word,context,start_in_context,context_start,context_end}]
        """
        words = text.split()
        results = []
        found_positions = set()

        for i, word in enumerate(words):
            word_lower = word.lower().strip('.,!?;:')

            # Проверяем точное совпадение или префикс
            for query in query_words:
                if word_lower == query.lower() or word_lower.startswith(query.lower()):
                    if i not in found_positions:
                        found_positions.add(i)

                        # Извлекаем контекст
                        start = max(0, i - context_words)
                        end = min(len(words), i + context_words + 1)

                        context_words_list = words[start:end]
                        context = " ".join(context_words_list)

                        results.append({
                            "position": i,
                            "word": words[i],
                            "context": context,
                            "start_in_context": i - start,
                            "context_start": start,
                            "context_end": end
                        })
                    break

        return results

    @staticmethod
    def normalize_query(query: str) -> List[str]:
        """!
        @brief Запрос в слова нижнего регистра (длина>1)
        @param query str
        @return List[str]
        """
        # Удаляем пунктуацию и разбиваем на слова
        words = re.findall(r'\b\w+\b', query)
        return [w.lower() for w in words if len(w) > 1]  # Слова длиной > 1 символа

    @staticmethod
    def highlight_word(context: str, word: str) -> str:
        """!
        @brief Красная HTML-подсветка слова
        @param context str
        @param word str
        @return str (HTML)
        """
        pattern = r'\b' + re.escape(word) + r'\b'
        return re.sub(pattern, f'<span style="color: red;"><b>\\g<0></b></span>', context, flags=re.IGNORECASE)


__all__ = ["Morphology"]
