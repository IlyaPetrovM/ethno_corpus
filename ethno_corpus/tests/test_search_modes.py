import unittest
from types import SimpleNamespace

from ethno_corpus.core.search_engine import SearchEngine


class SearchModesTest(unittest.TestCase):
    def setUp(self):
        self.engine = SearchEngine.__new__(SearchEngine)
        document = SimpleNamespace(id=1, file_name="test.docx", file_path="test.docx",
                                   location=None, year=None, passport="", content="Лесной старый дом у реки")
        self.engine.db = SimpleNamespace(get_all_documents=lambda: [document])

    def test_strict_requires_whole_adjacent_words(self):
        self.assertTrue(self.engine.search("старый дом", strict=True))
        self.assertFalse(self.engine.search("стар дом", strict=True))
        self.assertTrue(self.engine.search("стар дом", strict=False))

    def test_wildcards(self):
        self.assertTrue(self.engine.search("лес*", strict=True))
        self.assertTrue(self.engine.search("до?", strict=True))
        self.assertFalse(self.engine.search("д?", strict=True))


if __name__ == "__main__":
    unittest.main()
