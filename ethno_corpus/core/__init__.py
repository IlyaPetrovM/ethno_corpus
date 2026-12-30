"""Core services.

The original package imported every service from here.  That made a simple
``from ethno_corpus.core import Morphology`` import Whoosh and python-docx as
well.  Keep the public API, but resolve each service only when requested.
"""

from importlib import import_module

_EXPORTS = {
    "DocumentAnalyzer": (".document_analyzer", "DocumentAnalyzer"),
    "PassportExtractor": (".passport_extractor", "PassportExtractor"),
    "IndexBuilder": (".index_builder", "IndexBuilder"),
    "Morphology": (".morphology", "Morphology"),
    "SearchEngine": (".search_engine", "SearchEngine"),
}

__all__ = list(_EXPORTS)


def __getattr__(name):
    try:
        module_name, attribute = _EXPORTS[name]
    except KeyError as exc:
        raise AttributeError(name) from exc
    value = getattr(import_module(module_name, __name__), attribute)
    globals()[name] = value
    return value
