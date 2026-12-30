import subprocess
import unittest
from unittest.mock import patch

from ethno_corpus.core.document_analyzer import DocumentAnalyzer


class DocImportTest(unittest.TestCase):
    @patch("ethno_corpus.core.document_analyzer.subprocess.run")
    @patch("ethno_corpus.core.document_analyzer.shutil.which", return_value="antiword")
    @patch("ethno_corpus.core.document_analyzer.Path.is_file", return_value=False)
    def test_antiword_utf8(self, is_file, which, run):
        run.return_value = subprocess.CompletedProcess([], 0, stdout="Русский текст".encode("utf-8"))
        self.assertEqual(DocumentAnalyzer._parse_doc("sample.doc"), "Русский текст")
        self.assertEqual(run.call_args.args[0][1:3], ["-m", "UTF-8.txt"])

    @patch("ethno_corpus.core.document_analyzer.shutil.which", return_value=None)
    @patch("doc2docx.convert", side_effect=RuntimeError("Word unavailable"))
    @patch("ethno_corpus.core.document_analyzer.Path.is_file", return_value=False)
    def test_failed_conversion_does_not_return_binary_garbage(self, is_file, convert, which):
        self.assertEqual(DocumentAnalyzer._parse_doc("sample.doc"), "")


if __name__ == "__main__":
    unittest.main()
