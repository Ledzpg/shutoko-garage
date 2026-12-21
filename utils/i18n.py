"""Interface language (English / Portuguese-Brazil).

The program's own texts are written in English and used as the lookup key: ``tr("Open")`` returns
the Portuguese text when that language is active and the English text otherwise (also when a
translation is missing, so nothing ever breaks). Texts with values use ``t("... {x} ...", x=1)``.
The catalogue of each language lives in ``utils/lang/<code>.py`` (``STRINGS`` and ``HELP``).

``install(ctk)`` makes the labels, buttons, switches and check boxes translate their ``text`` when
they are created, remember the English source, and ``retranslate(root)`` refreshes them all when
the language is changed while the program is running.
"""

from __future__ import annotations

import importlib
import json
import os
import sys
from tkinter import messagebox as _messagebox

LANGUAGES = {"en": "English", "pt_BR": "Português (Brasil)"}
DEFAULT_LANGUAGE = "en"

_lang = DEFAULT_LANGUAGE
_strings: dict = {}
_help: dict = {}


# ---------- preference file ----------
def prefs_path() -> str:
    override = os.environ.get("TXR_USE_PREFS")
    if override:
        return override
    if getattr(sys, "frozen", False):
        base = os.path.dirname(sys.executable)
    else:
        base = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, "preferencias.json")


def load_preference() -> str:
    try:
        with open(prefs_path(), encoding="utf-8") as f:
            code = json.load(f).get("language", DEFAULT_LANGUAGE)
    except (OSError, ValueError, AttributeError):
        return DEFAULT_LANGUAGE
    return code if code in LANGUAGES else DEFAULT_LANGUAGE


def save_preference(code: str) -> None:
    try:
        data = {}
        try:
            with open(prefs_path(), encoding="utf-8") as f:
                data = json.load(f)
        except (OSError, ValueError):
            pass
        data["language"] = code
        with open(prefs_path(), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    except OSError:
        pass  # the language still works for this session


# ---------- language state ----------
def language() -> str:
    return _lang


def set_language(code: str, remember: bool = False) -> None:
    global _lang, _strings, _help
    if code not in LANGUAGES:
        code = DEFAULT_LANGUAGE
    _lang, _strings, _help = code, {}, {}
    if code != DEFAULT_LANGUAGE:
        mod = importlib.import_module(f"utils.lang.{code}")
        _strings, _help = dict(mod.STRINGS), dict(mod.HELP)
    if remember:
        save_preference(code)


def _bundled_languages():
    """Never called: only lets PyInstaller see the language modules that are loaded by name."""
    import utils.lang.pt_BR  # noqa: F401


def next_language(code: str | None = None) -> str:
    codes = list(LANGUAGES)
    return codes[(codes.index(code or _lang) + 1) % len(codes)]


# ---------- translation ----------
def tr(text):
    """Translated text (or the same text when there is no translation)."""
    if _lang == DEFAULT_LANGUAGE or not isinstance(text, str) or not text:
        return text
    found = _strings.get(text)
    if found is None:
        found = _strings.get(text.strip())
        if found is not None:  # keep the surrounding blank space of the original
            lead = text[: len(text) - len(text.lstrip())]
            tail = text[len(text.rstrip()):]
            found = lead + found + tail
    return text if found is None else found


def t(template: str, **kw) -> str:
    """Translate a template and fill in its {values}."""
    text = tr(template)
    try:
        return text.format(**kw)
    except (KeyError, IndexError, ValueError):
        return template.format(**kw)


def help_text(base_key: str, english: str) -> str:
    """Translated body of a setting explanation (keyed by setting, not by the English text)."""
    return _help.get(base_key, english)


class T(str):
    """A translated text that remembers its template, so it can be translated again later."""

    def __new__(cls, template: str, **kw):
        obj = super().__new__(cls, t(template, **kw))
        obj.template, obj.kw = template, kw
        return obj


def _render(src) -> str:
    if isinstance(src, T):
        return t(src.template, **src.kw)
    return tr(src)


# ---------- widgets ----------
class _Messagebox:
    """tkinter.messagebox with translated titles and messages."""

    def __getattr__(self, name):
        func = getattr(_messagebox, name)

        def call(title=None, message=None, *a, **k):
            return func(tr(title) if title else title, tr(message) if message else message, *a, **k)
        return call


messagebox = _Messagebox()


def _wrap(cls):
    class Translated(cls):
        def __init__(self, *args, **kwargs):
            src = kwargs.get("text")
            tracked = isinstance(src, str) and src.strip() != ""
            if tracked:
                kwargs["text"] = _render(src)
            super().__init__(*args, **kwargs)
            self._i18n_src = src if tracked else None

        def configure(self, require_redraw=False, **kwargs):
            src = kwargs.get("text")
            if isinstance(src, str):
                self._i18n_src = src if src.strip() else None
                kwargs["text"] = _render(src)
            super().configure(require_redraw=require_redraw, **kwargs)

    Translated.__name__ = cls.__name__
    Translated.__qualname__ = cls.__qualname__
    return Translated


_installed = False


def install(ctk) -> None:
    """Make the text widgets of customtkinter translatable (call once, before building the UI)."""
    global _installed
    if _installed:
        return
    for name in ("CTkLabel", "CTkButton", "CTkSwitch", "CTkCheckBox"):
        setattr(ctk, name, _wrap(getattr(ctk, name)))
    _installed = True


def retranslate(root) -> None:
    """Refresh every widget under ``root`` that has an English source text."""
    src = getattr(root, "_i18n_src", None)
    if src:
        try:
            root.configure(text=src)
        except Exception:
            pass
    for child in root.winfo_children():
        retranslate(child)
