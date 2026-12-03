"""Keeps each finished month fixed (frozen) while update.bat brings in a new month.

The dashboard shows the month in data/ (daily.json, daily-detail.json, stores.json, outlet-cat.json) and every frozen
month in data/archive/<YYYY-MM>/, listed in data/archive/index.json. A frozen month is never changed again.

  python scripts/month_guard.py save      before the extract scripts: keeps a copy of data/ in .month-prev/
  python scripts/month_guard.py finish    after them: checks the new files and, when the month has changed, freezes the
                                          previous month from that copy
  python scripts/month_guard.py restore   when an extract script fails: puts data/ back as it was
  python scripts/month_guard.py freeze    freezes the month now in data/ (it can no longer be updated)
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
ARCHIVE = DATA / "archive"
INDEX = ARCHIVE / "index.json"
PREV = ROOT / ".month-prev"
FILES = ("daily.json", "daily-detail.json", "stores.json", "outlet-cat.json")


def info(folder):
    """The month (YYYY-MM), last day and period label of the four files in a folder; they must all be the same month."""
    months = {}
    for name in FILES:
        j = json.loads((folder / name).read_text(encoding="utf-8"))
        months[name] = (j["asOf"][:7], j["asOf"], j.get("periodLabel", ""))
    if len({m[0] for m in months.values()}) != 1:
        raise SystemExit("The data files are not all the same month: "
                         + ", ".join(f"{n} {m[1]}" for n, m in months.items())
                         + "\nPut all the sources of the same month in place and run update.bat again.")
    daily = months["daily.json"]
    return {"month": daily[0], "asOf": daily[1], "periodLabel": daily[2]}


def index():
    return json.loads(INDEX.read_text(encoding="utf-8")) if INDEX.exists() else []


def freeze(src):
    """Copies the four files of src into data/archive/<month>/ and lists the month; a month already frozen is kept."""
    m = info(src)
    listed = index()
    if any(x["month"] == m["month"] for x in listed):
        print(f"{m['month']} is already frozen ({m['periodLabel']}).")
        return
    dest = ARCHIVE / m["month"]
    dest.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        shutil.copy2(src / name, dest / name)
    listed.append(m)
    INDEX.write_text(json.dumps(sorted(listed, key=lambda x: x["month"], reverse=True), indent=1), encoding="utf-8")
    print(f"Frozen {m['month']} ({m['periodLabel']}) in {dest.relative_to(ROOT)}.")


def main(cmd):
    if cmd == "save":
        if PREV.exists():
            shutil.rmtree(PREV)
        PREV.mkdir()
        for name in FILES:
            shutil.copy2(DATA / name, PREV / name)
    elif cmd == "restore":
        if PREV.exists():
            for name in FILES:
                shutil.copy2(PREV / name, DATA / name)
            print("data/ is back as it was before this update.")
    elif cmd == "finish":
        new = info(DATA)
        frozen = {x["month"] for x in index()}
        prev = info(PREV) if PREV.exists() else None
        if new["month"] in frozen:
            raise SystemExit(f"{new['month']} is frozen and is not changed. Put the sources of the new month in place.")
        if prev and new["month"] < prev["month"]:
            raise SystemExit(f"The new data ({new['month']}) is older than the data on the dashboard ({prev['month']}).")
        if prev and new["month"] != prev["month"]:
            freeze(PREV)
        shutil.rmtree(PREV, ignore_errors=True)
        print(f"Dashboard month: {new['month']} ({new['periodLabel']}).")
    elif cmd == "freeze":
        freeze(DATA)
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
