"""Picks a source file by the dates inside it, not by its name: the month in a name can be this month ("SPLY Dec") or the
month the file holds ("SPLM NOV" holds Oct 29 - Nov 30 for December's same-period-last-month)."""
import csv
import re

COVER = 0.8  # share of the needed days a file must hold


def dates_in(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f)
        i = next(rd).index("Date")
        return {r[i][:10] for r in rd if len(r) > i and r[i][:4].isdigit()}


def pick(folder, kind, name_re, needed, label):
    """The file of one kind (This, SPLY or SPLM) whose dates hold the needed days; the newest if two do. The dates are read
    from its small "<kind> <mon> DATE.csv" companion when there is one."""
    needed = set(needed)
    files = [p for p in folder.glob("*.csv") if not p.name.startswith("~$")]
    found = []
    for p in files:
        words = p.name.split()
        if len(words) < 2 or words[0].lower() != kind.lower() or not re.match(name_re, p.name, re.IGNORECASE):
            continue
        stem = f"{words[0]} {words[1].split('.')[0]} date.csv".lower()
        date_file = next((q for q in files if q.name.lower() == stem), p)
        cover = len(needed & dates_in(date_file)) / len(needed)
        found.append((cover, p.stat().st_mtime, p))
    if not found or max(found)[0] < COVER:
        seen = ", ".join(f"{p.name} ({c:.0%})" for c, _, p in sorted(found, reverse=True)) or "none"
        raise SystemExit(f"No {label} file for {min(needed)} - {max(needed)} in {folder}. Files of that kind and the "
                         f"share of those days they hold: {seen}")
    return max(found)[2]
