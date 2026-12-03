"""The value adj (OI) rule for the comparison periods.

Day Wise Val Adj.xlsx (this month) is the main file. From Day Wise Val Adj SPLY.xlsx and SPLM.xlsx only the value adj of
the divisions, heads and CRPs that the main file has is taken; the rest is left out. For example, when the main file has
value adj for COMPANY GOODS only, the SPLY and SPLM files give COMPANY GOODS only; once it also has GENERAL MERCHANDISE and
PACKED COMMODITY, those are taken from the SPLY and SPLM files too. A head or CRP that the main file does not have is left
out the same way.

The Summary Category sheets carry the head and CRP of each line. The Detail sheets carry only the division (Type) and the
article, so there an article is left out when its division is not in the main file, or when its category (from the
Power BI Cat Level 3 map) belongs in the comparison file to a head or CRP the main file does not have.
"""
import datetime as dt
from pathlib import Path

import openpyxl

CAT_MAP = Path("D:/210610 - Previous Laptop Data/Drive E/Shwapno - Analytics - Mahabub/ShwapnoPowerBi/Cat Level 3.xlsx")
TOTAL_ROWS = (None, "Total", "GRAND TOTAL")


def _text(v):
    s = str(v).strip() if v is not None else ""
    return s or None


def _summary_lines(path, head_of):
    """(division, category, head, crp) of each line of a Summary Category sheet."""
    wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        rows = wb["Summary Category"].iter_rows(values_only=True)
        next(rows)
        out = set()
        for r in rows:
            div = _text(r[1])
            if not isinstance(r[0], dt.datetime) or div in TOTAL_ROWS:
                continue
            out.add((div, _text(r[2]), head_of(div, _text(r[3])), _text(r[4])))
        return out
    finally:
        wb.close()


def read_article_map():
    """Article code -> (Division, Category Level 1, Category Level 3), from the Power BI Cat Level 3 sheet."""
    wb = openpyxl.load_workbook(CAT_MAP, read_only=True, data_only=True)
    try:
        out = {}
        for r in wb.worksheets[0].iter_rows(min_row=2, values_only=True):
            if r[0] is None or r[5] is None:
                continue
            out[str(r[0]).strip()] = (str(r[2] or "").strip(), str(r[3] or "").strip(), str(r[5]).strip())
        return out
    finally:
        wb.close()


class Scope:
    """What the main file has: its divisions and its (division, head, CRP) lines."""

    def __init__(self, main_path, head_of=lambda division, head: head):
        self.head_of = head_of
        self.lines = {(d, h, c) for d, _, h, c in _summary_lines(main_path, head_of)}
        self.divisions = {d for d, _, _ in self.lines}
        print("Value adj rule: SPLY and SPLM keep only", ", ".join(sorted(self.divisions)),
              f"and the {len(self.lines)} head / CRP lines of the main file")

    def keeps(self, division, head, crp):
        """A Summary Category line (head already passed through head_of)."""
        return (division, head, crp) in self.lines

    def detail_filter(self, prev_path, article_map):
        """keep(division, article code) for the Detail sheet of a comparison file."""
        prev = _summary_lines(prev_path, self.head_of)
        kept = {(d, cat) for d, cat, h, c in prev if (d, h, c) in self.lines}
        dropped = {(d, cat) for d, cat, h, c in prev if (d, h, c) not in self.lines} - kept
        dropped_upper = {(d, (c or "").upper()) for d, c in dropped}

        def keep(division, article):
            division = _text(division)
            if division not in self.divisions:
                return False
            line = article_map.get(str(article or "").strip())
            return not (line and (division, line[2].upper()) in dropped_upper)
        return keep
