"""Asks what goes in the PDF of the opponents left to beat, and makes it."""

from __future__ import annotations

import os
from tkinter import filedialog

from utils import report
from utils.i18n import t, tr

from . import kit
from .kit import BOLD, Overlay, Tabs, Text

NAMES = {"rule": "Demanding", "wanderer": "Wanderers", "all": "Everyone"}


class ExportPDF(Overlay):
    def __init__(self, app, kind, version) -> None:
        super().__init__(app, tr("Opponents left to beat, in PDF"), 560)
        self.version = version
        self.paragraph(tr("A table with the requirement, the Speed Metric, where and when each one shows up."), size=15)
        self.counts = {k: len(report.left(app.save, k)) for k in report.KINDS}
        Text(self.body, tr("Which opponents"), 16, family=BOLD, bg="pn").pack(fill="x", pady=(4, 6))
        self.kind = Tabs(self.body, [(k, f"{tr(NAMES[k])} ({self.counts[k]})") for k in report.KINDS], lambda k: self.write(), True, "pn", 15, 40, column=True)
        self.kind.choose(kind, False)
        self.kind.pack(fill="x")
        Text(self.body, tr("Order of the table"), 16, family=BOLD, bg="pn").pack(fill="x", pady=(16, 6))
        self.order = Tabs(self.body, (("place", tr("Place")), ("name", tr("Name, A to Z")), ("metric", tr("Lowest Speed Metric"))), lambda k: None, True, "pn", 15, 42)
        self.order.choose("place", False)
        self.order.pack(fill="x")
        Text(self.body, tr("Look of the page"), 16, family=BOLD, bg="pn").pack(fill="x", pady=(16, 6))
        self.look = Tabs(self.body, (("light", tr("Light, to print")), ("dark", tr("Dark, for the screen"))), lambda k: None, True, "pn", 15, 42)
        self.look.choose("dark" if kit.dark() else "light", False)
        self.look.pack(fill="x")
        self.go = self.button(tr("Choose where to save"), self.use, "primary")
        self.button(tr("Cancel"), self.close)
        self.write()

    def write(self) -> None:
        self.go.set(enabled=self.counts[self.kind.value] > 0)

    def use(self) -> None:
        app, kind, order, dark = self.app, self.kind.value, self.order.value, self.look.value == "dark"
        folder = os.path.join(os.path.expanduser("~"), "Documents")
        path = filedialog.asksaveasfilename(parent=app, title=tr("Opponents left to beat, in PDF"), defaultextension=".pdf", initialfile=tr("Opponents left to beat") + ".pdf",
                                            initialdir=folder if os.path.isdir(folder) else None, filetypes=[("PDF", "*.pdf")])
        if not path:
            return
        self.close()

        def done(result) -> None:
            if isinstance(result, ImportError):
                app.error(tr("The PDF was not made"), t("A library is missing. Run this and open the program again: {command}", command="pip install reportlab fonttools"))
            elif isinstance(result, PermissionError):
                app.error(tr("The PDF was not made"), tr("The file could not be written. If it is open in another program, close it and try again."))
            elif isinstance(result, Exception):
                app.error(tr("The PDF was not made"), str(result))
            else:
                app.say(t("PDF saved, with {n} opponents.", n=result))
                try:
                    os.startfile(path)
                except (OSError, AttributeError):      # nothing on this computer opens PDF files
                    pass
        app._work(tr("Making the PDF…"), lambda: report.write(app.save, kind, path, dark, self.version, order), done)
