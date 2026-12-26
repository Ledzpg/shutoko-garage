"""PDF with the opponents not beaten yet: what each one asks for, the Speed Metric, where and when they show up."""

from __future__ import annotations

import io
import os
import time
import unicodedata

from . import car_names, opponents as O, paths
from .i18n import language, t, tr

LINK = "github.com/Ledzpg/shutoko-garage"
KINDS = ("rule", "wanderer", "all")
ORDERS = ("place", "name", "metric")
#          ink       softer    lines     accent    paper
COLORS = {False: ("17171a", "6b6e75", "d9d9db", "d94521", None), True: ("f2f1ee", "a3a6ac", "33363b", "ff5c35", "141517")}
MANY = 8                                    # more names than this are only counted
STEP = 9.6                                  # between lines, in points


def left(save, kind: str, order: str = "place") -> list[str]:
    """The opponents of a group (see KINDS) not beaten in this save, in one of the ORDERS."""
    wins = O.record(save)

    def wanted(rival: str, r: dict) -> bool:
        return {"rule": "rule" in r, "wanderer": O.kind(rival) == "wanderer", "all": True}[kind]

    found = [k for k, r in O.everyone().items() if wins.get(k, (0,))[0] <= 0 and wanted(k, r)]
    found.sort(key=O.name)
    if order == "name":
        return found
    if order == "metric":
        return sorted(found, key=lambda k: O.metric(k, save)[0])
    return sorted(found, key=lambda k: (O.get(k)["area"] not in O.PLACES, O.get(k)["area"], O.get(k).get("pa", -1)))


def conditions(rival: str, save, wins) -> tuple[str, str]:
    """(on which days the opponent shows up, what is still to do before that)."""
    lines, told = O.get(rival).get("when", []), O.when(rival, save, wins)
    if O.get(rival).get("some"):
        head, rest = told[0][0], told[1:]
        if sum(done is True for _, done in rest) >= lines[0]:
            return "", ""
        return "", head[0].lower() + head[1:] + " " + "; ".join(text for text, done in rest if done is not True)
    days, again, to_do = [], {}, []                    # again: wins still needed -> names
    for line, (text, done) in zip(lines, told):
        first = line[0]
        if first[0] in ("weekday", "every"):
            days.append(text)
        elif done is True:
            continue
        elif len(line) == 1 and first[0] in ("beat", "beat_n"):
            already = wins.get(first[1], (0,))[0]
            again.setdefault((already > 0, (first[2] if first[0] == "beat_n" else 1) - already), []).append(O.name(first[1]))
        else:
            to_do.append(text[0].lower() + text[1:])
    beat = []
    for (some, n), names in sorted(again.items()):
        names = list(dict.fromkeys(names))             # some have two entries in the game
        if len(names) > MANY:
            beat.append(t("beat {n} opponents (names in the program)", n=len(names)))
            continue
        who = O._join(names, tr("and"))
        each = len(names) > 1
        if not some and n == 1:
            beat.append(t("beat {names}", names=who))
        elif some and n == 1:
            beat.append(t("beat {names} 1 more time each" if each else "beat {names} 1 more time", names=who))
        elif some:
            beat.append(t("beat {names} {n} more times each" if each else "beat {names} {n} more times", names=who, n=n))
        else:
            beat.append(t("beat {names} {n} times each" if each else "beat {names} {n} times", names=who, n=n))
    return "; ".join(days), "; ".join(beat + to_do)


def _row(rival: str, save, wins) -> dict:
    r, car = O.get(rival), car_names.describe(O.get(rival)["car"])
    model = car["base"] or "" if car["name"].lower() == O.name(rival).lower() else car["name"]     # a rival's car often has the name of its owner
    place = O.PARKING[r["pa"]].replace("Parking Area", "PA") if "pa" in r else O.PLACES.get(r["area"], "–")
    metric = f"{O.metric(rival, save)[0]:.2f}"
    return {"name": O.name(rival), "car": model, "ask": O.short(rival), "metric": metric.replace(".", ",") if language() == "pt_BR" else metric,
            "place": place, "parked": "pa" in r, "when": conditions(rival, save, wins)}


_fonts: dict = {}


def _load_fonts() -> dict:
    """Name of the regular, bold and title fonts. Bahnschrift is one file with every weight, and a PDF needs each one apart."""
    if _fonts:
        return _fonts
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    folder = os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts")
    try:
        from fontTools.ttLib import TTFont as Source
        from fontTools.varLib import instancer
        for name, weight, width in (("SGBody", 400, 100), ("SGBold", 600, 100), ("SGTitle", 600, 87)):
            font = instancer.instantiateVariableFont(Source(os.path.join(folder, "bahnschrift.ttf")), {"wght": weight, "wdth": width}, inplace=True)
            for n in list(font["name"].names):
                if n.nameID in (1, 4, 6):              # equal names would be taken for the same font
                    font["name"].setName(name, n.nameID, n.platformID, n.platEncID, n.langID)
            out = io.BytesIO()
            font.save(out)
            out.seek(0)
            pdfmetrics.registerFont(TTFont(name, out))
        _fonts.update(body="SGBody", bold="SGBold", title="SGTitle")
    except (OSError, KeyError, ValueError):            # an older Windows
        for name, file in (("SGBody", "segoeui.ttf"), ("SGBold", "segoeuib.ttf")):
            pdfmetrics.registerFont(TTFont(name, os.path.join(folder, file)))
        _fonts.update(body="SGBody", bold="SGBold", title="SGBold")
    return _fonts


def write(save, kind: str, path: str, dark: bool, version: str, order: str = "place") -> int:
    """Make the PDF. Returns how many opponents are in it."""
    from PIL import Image
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import ImageReader
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.pdfgen import canvas
    font = _load_fonts()
    body, bold, title = font["body"], font["bold"], font["title"]
    ink, soft, rule, accent, paper = (tuple(int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)) if c else None for c in COLORS[dark])
    wins = O.record(save)
    rows = [_row(k, save, wins) for k in left(save, kind, order)]
    wide, high = A4
    m = 34
    x = (m, m + 15, m + 178, m + 326, m + 448, wide - m)                # box, opponent, requirement, where, when
    icon = ImageReader(Image.open(paths.resource("app.ico")).convert("RGBA"))
    out = io.BytesIO()
    c = canvas.Canvas(out, pagesize=A4)
    c.setTitle(tr("Opponents left to beat"))
    c.setCreator("Shutoko Garage")
    c.setAuthor("Shutoko Garage")

    def put(text, where, y, face, size, color, right=False) -> None:
        c.setFont(face, size)
        c.setFillColorRGB(*color)
        (c.drawRightString if right else c.drawString)(where, y, unicodedata.normalize("NFKC", text))

    def cell(parts, width) -> list:
        """Lines of a cell: parts are (text, font, size, color)."""
        lines = []
        for text, face, size, color in parts:
            now = ""
            for word in unicodedata.normalize("NFKC", text).split():
                longer = f"{now} {word}".strip()
                if now and stringWidth(longer, face, size) > width:
                    lines.append((now, face, size, color))
                    longer = word
                now = longer
            if now:
                lines.append((now, face, size, color))
        return lines

    def head(page: int) -> float:
        if paper:
            c.setFillColorRGB(*paper)
            c.rect(0, 0, wide, high, 0, 1)
        y, asking = high - 33, sum(bool(r["ask"] or r["when"][1]) for r in rows)
        c.drawImage(icon, m, y - 34, 34, 34, mask="auto")
        put("Shutoko Garage", m + 43, y - 16, title, 19, ink)
        put(tr("Opponents left to beat"), m + 43, y - 30.5, body, 10.2, soft)
        put(t("{n} opponents, {m} with a requirement", n=len(rows), m=asking), wide - m, y - 16, bold, 10.5, ink, True)
        put(time.strftime("%d/%m/%Y" if language() == "pt_BR" else "%Y-%m-%d"), wide - m, y - 30.5, body, 10.2, soft, True)
        y -= 44
        c.setFillColorRGB(*accent)
        c.rect(m, y, wide - 2 * m, 1.6, 0, 1)
        y -= 15.5
        for i, text in ((1, "Opponent, car and Speed Metric"), (2, "What it takes"), (3, "Where"), (4, "When")):
            put(tr(text), x[i], y, bold, 8, soft)
        y -= 6
        c.setStrokeColorRGB(*rule)
        c.setLineWidth(.6)
        c.line(m, y, wide - m, y)
        put(f"Shutoko Garage {version}, {LINK}", m, 22, body, 7.5, soft)
        note = tr("Speed Metric calculated from the game's data")
        put(note, wide - m - 42, 22, body, 7.5, soft, True)
        put(t("Page {n}", n=page), wide - m, 22, body, 7.5, soft, True)
        return y

    page, y, gap = 1, head(1), 9
    for r in rows:
        days, to_do = r["when"]
        ask = [(r["ask"], bold, 8.2, ink)] if r["ask"] else []
        if to_do:
            ask.append((t("To show up: {what}", what=to_do), body, 7.8, ink))
        cells = {1: cell([(r["name"], bold, 8.6, ink), (r["car"], body, 7.6, soft)], x[2] - x[1] - gap - 36),
                 2: cell(ask or [(tr("None"), body, 8.2, soft)], x[3] - x[2] - gap),
                 3: cell([(r["place"], body, 8.2, ink)] + ([(tr("parked"), body, 7.6, soft)] if r["parked"] else []), x[4] - x[3] - gap + 4),
                 4: cell([(days, bold, 8.2, accent) if days else (tr("Any day"), body, 8.2, soft)], x[5] - x[4])}
        tall = max(len(lines) for lines in cells.values()) * STEP + 7
        if y - tall < 36:
            c.showPage()
            page += 1
            y = head(page)
        base = y - 11.3
        c.setStrokeColorRGB(*soft)
        c.setLineWidth(.7)
        c.roundRect(m + .5, base - 1.4, 8, 8, 1.6, 1, 0)
        for i, lines in cells.items():
            for n, (text, face, size, color) in enumerate(lines):
                put(text, x[i], base - n * STEP, face, size, color)
        text, face, size, _ = cells[1][-1]             # the Speed Metric goes beside the car
        end, low = x[1] + stringWidth(text, face, size), base - (len(cells[1]) - 1) * STEP
        put("-", end + 2.5, low, body, 7.6, soft)
        put(r["metric"], end + 8.5, low, bold, 8.2, ink)
        y -= tall
        c.setStrokeColorRGB(*rule)
        c.setLineWidth(.4)
        c.line(m, y, wide - m, y)
    c.save()
    with open(path, "wb") as f:                        # only now: a failure leaves no broken file behind
        f.write(out.getvalue())
    return len(rows)
