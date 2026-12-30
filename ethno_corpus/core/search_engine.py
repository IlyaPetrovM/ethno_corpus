from typing import List, Optional
import re
from html import escape
from .index_builder import IndexBuilder
from .morphology import Morphology
from ..utils.logger import get_logger
from ..utils.config import INDEX_DIR
from ..data import SearchResult, DatabaseManager
from ..utils.config import DB_PATH

logger = get_logger(__name__)


class SearchEngine:
    """!
    @brief Поиск по текстам из БД с контекстом
    """

    def __init__(self, index_dir=INDEX_DIR, db_path=DB_PATH):
        """!
        @brief Открывает индекс и БД
        @param index_dir
        @param db_path
        """
        self.index_builder = IndexBuilder(index_dir)
        self.db = DatabaseManager(db_path)
        self.morphology = Morphology()

    def search(self, query: str, limit: int = 100, context_words: int = 20, strict: bool = False) -> List[dict]:
        """!
        @brief Поиск с контекстом и подсветкой; поддерживает * и ?
        @param query str
        @param limit int=100
        @param context_words int=20
        @param strict bool: целые слова подряд
        @return List[dict{file_name,file_path,location,year,passport,context,snippet_start,snippet_end,word_position,score}]
        """
        if not query.strip():
            return []

        logger.info(f"Search query: {query}")

        # Поиск выполняется по фрагментам в заданном порядке. Пунктуация
        # заменяется пробелами, поэтому запрос не зависит от знаков препинания.
        normalized_words = re.findall(r"[\w*?]+", query.lower(), flags=re.UNICODE)
        if not normalized_words:
            return []

        fragments = [re.escape(word).replace(r"\*", r"\w*").replace(r"\?", r"\w")
                     for word in normalized_words]
        if strict:
            fragments = [r"(?<!\w)" + fragment + r"(?!\w)" for fragment in fragments]
        pattern = re.compile((r"\s+" if strict else r".*?").join(fragments), re.IGNORECASE | re.DOTALL)
        documents = self.db.get_all_documents()
        search_results = []
        for doc in documents:
            searchable = re.sub(r"[^\w]+", " ", doc.content or "", flags=re.UNICODE)
            match = pattern.search(searchable)
            if not match:
                continue
            words = searchable.split()
            start_word = len(searchable[:match.start()].split())
            end_word = min(len(words), start_word + max(context_words * 2 + 1, 20))
            context = " ".join(words[max(0, start_word - context_words):end_word])
            # Подсветка каждого фрагмента запроса в отображаемом контексте.
            highlight = re.compile("|".join(fragments), re.IGNORECASE)
            parts = []
            offset = 0
            for hit in highlight.finditer(context):
                parts.append(escape(context[offset:hit.start()]))
                parts.append(f'<span style="color: red;"><b>{escape(hit.group(0))}</b></span>')
                offset = hit.end()
            parts.append(escape(context[offset:]))
            context = "".join(parts)
            search_results.append({
                "document_id": doc.id,
                "file_name": doc.file_name,
                "file_path": doc.file_path,
                "location": doc.location,
                "year": doc.year,
                "passport": doc.passport or "",
                "context": context,
                "snippet_start": match.start(),
                "snippet_end": match.end(),
                "word_position": start_word,
                "score": 1.0,
            })

        logger.info(f"Found {len(search_results)} results")
        return search_results[:limit]

    def get_search_suggestions(self, query: str, limit: int = 10) -> List[str]:
        """!
        @brief Подсказки (сейчас слова запроса)
        @param query str
        @param limit int=10
        @return List[str]
        """
        words = self.morphology.normalize_query(query)
        if not words:
            return []

        # Для каждого слова ищем похожие в индексе
        # (Упрощенная версия)
        return words


__all__ = ["SearchEngine"]
