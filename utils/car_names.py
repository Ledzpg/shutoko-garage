"""Official car names (the game's own string table) and the maker of each car.

``car_names.json`` maps a chassis code to the text of the game's ``ST_carname`` table. Production cars
come as ``NAME (CODE) 'YY``; rival cars only have a nickname, so they also show the car they are based on.
"""

from __future__ import annotations

import json
import os
import re

_PATH = os.path.join(os.path.dirname(__file__), "car_names.json")
_FULL = re.compile(r"^(.*?)\s*\(([^()]*)\)\s*['’](\d\d)\s*$")
_VARIANT = re.compile(r"(?:Cu|De|Ep)(?=[A-Z])")
_names: dict | None = None

MAKERS = {
    "Toyota": "AE86L AE86T DB06 GGH35W GRS184 GRX133 GSJ15W GXPA16 JZA70 JZA80 JZX100 KR52V NCP31 UCF31 "
              "XZU402 ZN6 ZN8 OtBOX OtJHPC OtTAXI OtTRUCK",
    "Nissan": "BCNR33 BNR32 BNR34 GB121 GCZ32 KPGC10 KRPS13 PS13 R35 R35M R35M2 RZ34 S14 S15 S30 Z33 Z34",
    "Honda": "AP1 CL7 DC2 DC5 EK9 FK2 FL5 GD3 JB7 JW5 NA2 NA2M NC1 NC1M PP1",
    "Mazda": "BK3P BPFJ3R DK5AW FC3S FD3S GG3S NA8C NB8C ND5RC SE3P",
    "Subaru": "GC8 GDBA GDBC GDBF VAB VBH VMG VNH ZC6 ZD8",
    "Mitsubishi": "CP9A CZ4A DK4A Z16A",
    "Suzuki": "EA21R HA36S MH21S ZC33S",
    "Daihatsu": "L152S LA400K",
    "Lexus": "LFA10 URZ100 USC10",
}
_MAKER_OF = {code: maker for maker, codes in MAKERS.items() for code in codes.split()}


def _table() -> dict:
    global _names
    if _names is None:
        try:
            with open(_PATH, encoding="utf-8") as f:
                _names = json.load(f)
        except (OSError, ValueError):
            _names = {}
    return _names


def _plain(text: str) -> str:
    return "".join(c for c in text.lower() if c.isalnum())


def matches(query: str, text: str) -> bool:
    """Every word of the search is in the text; "gtr" also finds "GT-R"."""
    text = _plain(text)
    return all(_plain(w) in text for w in query.split())


def base_of(code: str) -> str:
    """Chassis a rival car is built on (``VMGCuKH`` -> ``VMG``); the code itself for production cars."""
    m = _VARIANT.search(code or "")
    return code[:m.start()] if m and m.start() else code


def maker(code: str) -> str | None:
    return _MAKER_OF.get(base_of(code))


def _split(text: str) -> tuple[str, int | None]:
    m = _FULL.match(text)
    if not m:
        return re.sub(r"\s*\([^()]*\)\s*$", "", text).strip(), None
    yy = int(m.group(3))
    return m.group(1).strip(), (1900 if yy > 30 else 2000) + yy


def describe(code: str) -> dict:
    """{'name', 'year' (or None), 'base' (name of the car it is based on, or None), 'maker'}."""
    names = _table()
    text = names.get(code)
    base = base_of(code)
    base_name = _split(names[base])[0] if base != code and base in names else None
    if not text:
        return {"name": base_name or code, "year": None, "base": None, "maker": maker(code)}
    name, year = _split(text)
    if name == "UNKNOWN":                  # the game really calls this rival's Fairlady "UNKNOWN"
        name = "UNKNOWN (240Z)"
    return {"name": name, "year": year, "base": base_name if not year else None, "maker": maker(code)}


def name(code: str) -> str:
    return describe(code)["name"]
