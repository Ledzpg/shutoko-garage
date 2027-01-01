"""Interface language (English / Portuguese-Brazil).

The program's own texts are written in English and used as the lookup key: ``tr("Open")`` returns
the Portuguese text when that language is active and the English text otherwise (also when a
translation is missing, so nothing ever breaks). Texts with values use ``t("... {x} ...", x=1)``.
The catalogue of each language lives in ``utils/lang/<code>.py`` (``STRINGS`` and ``HELP``).
"""

from __future__ import annotations

import importlib
import json
import os

from . import paths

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
    return paths.user_file("preferencias.json")


def _read_prefs() -> dict:
    try:
        with open(prefs_path(), encoding="utf-8") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def get_pref(key: str, default=None):
    return _read_prefs().get(key, default)


def set_pref(key: str, value) -> None:
    data = _read_prefs()
    data[key] = value
    try:
        path = prefs_path()
        with open(path + ".tmp", "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        os.replace(path + ".tmp", path)          # never half a file
    except OSError:
        pass  # the choice still works for this session


def system_language() -> str:
    """Language of Windows, for the first time the program runs."""
    try:
        import ctypes
        primary = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
    except (AttributeError, OSError):
        return DEFAULT_LANGUAGE
    return "pt_BR" if primary == 0x16 else DEFAULT_LANGUAGE


def load_preference() -> str:
    code = get_pref("language")
    return code if code in LANGUAGES else system_language()


def save_preference(code: str) -> None:
    set_pref("language", code)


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
