"""Cut the text pages of Darkhe ha-Mishnah (files p022-p364, printed pp. 1-343) into units of 5 pages for the
translation agents, and write data/work/units.json and data/work/uNN/input.txt (raw OCR with line numbers).

  py -3.13 -I scripts/f_units.py
"""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "he_raw"
PAGES = ROOT / "data" / "pages"
WORK = ROOT / "data" / "work"
FIRST, LAST, SIZE = 22, 364, 5


def stem(i):
    return f"p{i:03d}"


def block(i, label=""):
    s = stem(i)
    lines = (RAW / f"{s}.txt").read_text(encoding="utf-8").splitlines()
    out = [f"=== page {s} (image {PAGES / (s + '.png')}){label}"]
    out += [f"[{s}:{n}] {l}" for n, l in enumerate(lines, 1)]
    return out


def main():
    units = {}
    k = 0
    for start in range(FIRST, LAST + 1, SIZE):
        k += 1
        pages = list(range(start, min(start + SIZE, LAST + 1)))
        units[k] = {"pages": [stem(i) for i in pages], "printed": f"{pages[0] - 21}-{pages[-1] - 21}"}
        d = WORK / f"u{k:02d}"
        d.mkdir(parents=True, exist_ok=True)
        text = []
        for i in pages:
            text += block(i)
        if pages[-1] < LAST:
            text += block(pages[-1] + 1, "  [next unit's page: read only to finish your last paragraph or footnote]")
        (d / "input.txt").write_text("\n".join(text) + "\n", encoding="utf-8")
    (WORK / "units.json").write_text(json.dumps(units, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{k} units")


if __name__ == "__main__":
    main()
