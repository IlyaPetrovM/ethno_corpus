"""Qt widgets with lazy public imports."""

from importlib import import_module

_EXPORTS = {
    "MainWindow": (".main_window", "MainWindow"),
    "SearchWidget": (".search_widget", "SearchWidget"),
    "TextViewerWindow": (".text_viewer", "TextViewerWindow"),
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
