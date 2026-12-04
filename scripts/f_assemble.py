"""Assemble the agents' unit files (data/work/uNN.json) into the English files of the parts in config.PARTS.

  py -3.13 -I scripts/f_assemble.py [part numbers ...]     (default: every part from 2 on whose units all exist)

For each part: rows of all units whose start page is in the part's pages, in unit order; tokens {STEM:N} become the
part's note numbers (build_site.parse_pages order); footnotes in parse order; ⚠ marks renumbered through the part.
Writes data/en/part-NN.en.txt, part-NN.fn.en.txt, part-NN.notes.json, and checks the counts against the Hebrew.
"""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import build_site as B  # noqa: E402
import config as C  # noqa: E402

WORK = ROOT / "data" / "work"
EN = ROOT / "data" / "en"


def load_units():
    out = []
    for p in sorted(WORK.glob("u[0-9][0-9].json")):
        out.append(json.loads(p.read_text(encoding="utf-8")))
    return out


def assemble(num, units):
    stems = C.PARTS[num][2]
    hu, hn = B.parse_pages(stems)
    calls = dict(B.CALLS)
    allrows = [r for u in units for r in u["rows"]]

    def line(r):
        return int(r["start"].split(":")[1])

    def takes(r):
        page = r["start"].split(":")[0]
        for spec in stems:
            stem, mode, k = B.split_spec(spec)
            if stem != page:
                continue
            if not mode:
                return True
            heads = sorted(line(x) for x in allrows if x["kind"] == "h" and x["start"].split(":")[0] == stem)
            cut = heads[k - 1]
            return line(r) < cut if mode == "-" else line(r) >= cut
        return False

    rows = [r for r in allrows if takes(r)]
    sset = {B.split_spec(s)[0] for s in stems}
    fns = {(f["page"], str(f["n"])): f for u in units for f in u["footnotes"]
           if f["page"] in sset and (f["page"], str(f["n"])) in calls}
    problems = []
    warn = {}

    def renum(text, notes, where):
        def w(m):
            k = m.group(1)
            if k not in notes:
                problems.append(f"{where}: ⚠{k} without a note")
                return m.group(0)
            warn[str(len(warn) + 1)] = notes[k]
            return f"⚠{len(warn)}"
        def t(m):
            key = (m.group(1), m.group(2))
            if key not in calls:
                problems.append(f"{where}: token {{{m.group(1)}:{m.group(2)}}} has no call in the part's Hebrew")
                return ""
            return f"{{{calls[key]}}}"
        text = re.sub(r"⚠(\d+)", w, text)
        return re.sub(r"\{(p\d{3}):([0-9*]+)\}", t, text)

    en = [renum(r["en"], r.get("notes", {}), r["start"]) for r in rows]
    seq_to_key = {v: k for k, v in calls.items()}
    fn_en = []
    for stem, n, _ in hn:
        key = seq_to_key[int(n)]
        f = fns.pop(key, None)
        if f is None:
            problems.append(f"footnote {key} has no English")
            fn_en.append(f"{n}) [missing]")
        else:
            fn_en.append(f"{n}) " + renum(f["en"], f.get("notes", {}), f"fn {key}"))
    for key in fns:
        problems.append(f"English footnote {key} has no Hebrew note")
    if len(en) != len(hu):
        problems.append(f"Hebrew {len(hu)} units, English {len(en)} rows")
        for i, ((kind, text), r) in enumerate(zip(hu, rows)):
            if kind != r["kind"]:
                problems.append(f"  first kind mismatch at row {i}: Hebrew {kind} {text[:40]!r}, English start {r['start']}")
                break
    (EN / f"part-{num:02d}.en.txt").write_text("\n\n".join(en) + "\n", encoding="utf-8")
    (EN / f"part-{num:02d}.fn.en.txt").write_text("\n\n".join(fn_en) + "\n", encoding="utf-8")
    (EN / f"part-{num:02d}.notes.json").write_text(json.dumps(warn, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"part {num}: {len(en)} rows, {len(fn_en)} notes, {len(warn)} ⚠" + ("" if not problems else "  PROBLEMS:"))
    for p in problems:
        print("   ", p)
    return not problems


def main():
    units = load_units()
    have = {s for u in units for s in u["pages"]}
    nums = [int(a) for a in sys.argv[1:]] or [n for n in C.PARTS if n > 1 and set(C.PARTS[n][2]) <= have]
    ok = all([assemble(n, units) for n in nums])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
