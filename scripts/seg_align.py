"""Frankel reader, ported from weiss-dor-dor/scripts/seg_align.py on 04-Dec-2026; the pieces are also cut at an
em dash (Frankel strings clauses with " — "). Sentence alignment of a part (GitHub openseforim/openseforim.github.io#18): the reader can show each paragraph
row as sentence pairs, Hebrew beside the English that translates it.

  py -3.13 -I scripts/seg_align.py dump 25     -> data/seg/part-25.dump.txt: each paragraph row, its Hebrew
                                                  sentences H1.. and its English sentences E1.., numbered
  py -3.13 -I scripts/seg_align.py apply 25    -> reads data/seg/part-25.align.txt, checks it, writes
                                                  data/seg/part-25.seg.json (used by scripts/build_site.py)

Both sides are cut into small pieces by punctuation (more cuts than needed is harmless). A person or an agent then
writes data/seg/part-NN.align.txt, one line per row that has more than one piece on a side:

  u3: H1-2=E1 | H3=E2-3 | H4-6=E4

The groups must cover all H and all E pieces of the row, in order (the alignment is monotone; where Weiss and the
translation change the order, make one larger group). A row that is not listed stays one paragraph.
seg.json keeps the cut positions (characters) in the Hebrew unit text and in the English block, with a hash of
each. When a text fix changes a row later, its hash no longer matches and the build shows that row as one paragraph
(and says so), until the row is aligned again."""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
SEG = ROOT / "data" / "seg"
sys.path.insert(0, str(Path(__file__).parent))
import build_site as B  # noqa: E402
import config as C  # noqa: E402

PARTS = {n: {"title": v[0], "stems": v[2]} for n, v in C.PARTS.items()}
OPEN, CLOSE = "([{⟦", ")]}⟧"
CLOSERS = set(")]”’\"'»")
# English words that end with a period but do not end a sentence
ABBR = {"p", "pp", "cf", "ch", "chs", "vol", "vols", "ed", "eds", "n", "nn", "v", "vv", "e.g", "i.e", "viz", "etc",
        "ibid", "col", "cols", "fol", "fols", "no", "nos", "lit", "mr", "st", "b", "m", "t", "y", "r", "rav", "sec",
        "ff", "al", "approx", "repr", "trans", "comp", "art"}


def h(s):
    return hashlib.sha1(s.encode("utf-8")).hexdigest()[:12]


def cuts(text, lang):
    """Character offsets where a new piece starts (after a sentence end and its space), outside brackets/italics."""
    out, depth, ital, i, n = [], 0, False, 0, len(text)
    while i < n:
        c = text[i]
        if c in OPEN:
            depth += 1
        elif c in CLOSE:
            depth = max(0, depth - 1)
        elif c == "*" and lang == "en" and text[i - 1:i] != ":":
            # not the star of a footnote token {STEM:*} (2-Dec-2026: it was read as italics and the rest of the row
            # got no cuts; part 133 u4)
            ital = not ital
        elif c in ".?!" and depth == 0 and not ital:
            j = i + 1
            while j < n and text[j] in CLOSERS:
                j += 1
            if lang == "en":
                # a footnote token or a ⚠ mark right after the stop ("rules.{v3_02_12:12} They") belongs to the
                # sentence before; without this the cut was lost (1-Dec-2026: 155 / 202 / 274 in vols. 1 / 2 / 3)
                while True:
                    m = re.match(r"\{[^}]+\}|⚠\d+", text[j:])
                    if not m:
                        break
                    j += m.end()
                    while j < n and text[j] in CLOSERS:
                        j += 1
            if j < n and text[j] == " ":
                k = j
                while k < n and text[k] == " ":
                    k += 1
                ok = k < n
                if ok and lang == "en":
                    word = re.search(r"([A-Za-z.]+)$", text[:i])
                    w = word.group(1).lower() if word else ""
                    nxt = text[k]
                    if c == "." and (w in ABBR or len(w) == 1 or re.search(r"\d$", text[:i]) and nxt.islower()):
                        ok = False
                    elif not (nxt.isupper() or nxt in "\"“‘'[(*" or nxt.isdigit()):
                        ok = False
                if ok and lang == "he" and text[k] in "⟦{":
                    ok = False  # a footnote call or page mark right after the stop stays with the sentence before
                if ok:
                    out.append(k)
                i = j
                continue
        i += 1
    # Frankel: a spaced em dash also ends a piece; the dash begins the next piece (04-Dec-2026)
    depth = 0
    for i, c in enumerate(text):
        if c in OPEN:
            depth += 1
        elif c in CLOSE:
            depth = max(0, depth - 1)
        elif c == "—" and depth == 0 and text[i - 1:i] == " " and text[i + 1:i + 2] == " ":
            out.append(i)
    # a cut after ". " that falls on the dash of ". —" is the same cut
    return sorted(set(out))


def merge_short(text, cs, minw):
    """Drop cuts that would leave a piece of fewer than minw words."""
    keep, start = [], 0
    for c in cs:
        if len(text[start:c].split()) >= minw:
            keep.append(c)
            start = c
    if keep and len(text[keep[-1]:].split()) < minw:
        keep.pop()
    return keep


def pieces(text, cs):
    b = [0] + cs + [len(text)]
    return [text[b[i]:b[i + 1]].strip() for i in range(len(b) - 1)]


def rows_of(num):
    """[(row id, Hebrew unit text, English block)] for the paragraph rows of a part (headings are left out)."""
    units, _ = B.parse_pages(PARTS[num]["stems"])
    en = B.read_blocks(ROOT / "data" / "en" / f"part-{num:02d}.en.txt")
    if len(en) != len(units):
        sys.exit(f"part {num}: {len(units)} Hebrew units, {len(en)} English blocks")
    return [(f"u{i}", he, x) for i, ((kind, he), x) in enumerate(zip(units, en), 1) if kind == "p"]


def split_row(he, en):
    hc = merge_short(he, cuts(he, "he"), 4)
    ec = merge_short(en, cuts(en, "en"), 3)
    return hc, ec


def readable(s):
    s = re.sub(r"\{page:[^}]+\}\s*", "", s)
    return re.sub(r"⟦[^:⟧]+:(\d+)⟧", r"⟦\1⟧", s)


def dump(num):
    SEG.mkdir(parents=True, exist_ok=True)
    out = [f"# Part {num}: {PARTS[num]['title']}", "# Write the alignment to part-%02d.align.txt (see scripts/seg_align.py)" % num, ""]
    nh = ne = 0
    for rid, he, en in rows_of(num):
        hc, ec = split_row(he, en)
        hp, ep = pieces(he, hc), pieces(en, ec)
        nh += len(hp); ne += len(ep)
        out.append(f"======== {rid}  ({len(hp)} H, {len(ep)} E)")
        out += [f"H{i}: {readable(p)}" for i, p in enumerate(hp, 1)]
        out.append("")
        out += [f"E{i}: {p}" for i, p in enumerate(ep, 1)]
        out.append("")
    f = SEG / f"part-{num:02d}.dump.txt"
    f.write_text("\n".join(out), encoding="utf-8")
    print(f"{f}: {nh} Hebrew pieces, {ne} English pieces")


def parse_range(s, n, side, rid):
    m = re.fullmatch(rf"{side}(\d+)(?:-{side}?(\d+))?", s.strip())
    if not m:
        sys.exit(f"{rid}: cannot read '{s}'")
    a, b = int(m.group(1)), int(m.group(2) or m.group(1))
    if not 1 <= a <= b <= n:
        sys.exit(f"{rid}: {s} is outside 1..{n}")
    return a, b


def apply(num):
    f = SEG / f"part-{num:02d}.align.txt"
    lines = {}
    for line in f.read_text(encoding="utf-8").splitlines():
        line = line.split("#")[0].strip()
        if line:
            rid, rest = line.split(":", 1)
            lines[rid.strip()] = rest
    rows, single, done = {}, 0, 0
    for rid, he, en in rows_of(num):
        hc, ec = split_row(he, en)
        if rid not in lines:
            if hc or ec:
                print(f"{rid}: not aligned ({len(hc) + 1} H, {len(ec) + 1} E), stays one paragraph")
            single += 1
            continue
        hb, eb = [0] + hc + [len(he)], [0] + ec + [len(en)]
        nh, ne = len(hb) - 1, len(eb) - 1
        nexth = nexte = 1
        hcut, ecut = [], []
        groups = [g for g in lines.pop(rid).split("|") if g.strip()]
        for g in groups:
            if "=" not in g:
                sys.exit(f"{rid}: group '{g}' has no '='")
            l, r = g.split("=", 1)
            ha, hz = parse_range(l, nh, "H", rid)
            ea, ez = parse_range(r, ne, "E", rid)
            if ha != nexth or ea != nexte:
                sys.exit(f"{rid}: group '{g.strip()}' does not follow on (expected H{nexth} and E{nexte})")
            nexth, nexte = hz + 1, ez + 1
            if hz < nh or ez < ne:
                hcut.append(hb[hz]); ecut.append(eb[ez])
        if nexth != nh + 1 or nexte != ne + 1:
            sys.exit(f"{rid}: the groups end at H{nexth - 1}/E{nexte - 1}, the row has H{nh}/E{ne}")
        if hcut:
            rows[rid] = {"he": h(he), "en": h(en), "he_cuts": hcut, "en_cuts": ecut}
            done += 1
    if lines:
        sys.exit(f"rows in the alignment file that are not paragraph rows of part {num}: {', '.join(lines)}")
    # extra cuts inside oversized pairs (scripts/seg_refine.py), used only while the row's text is unchanged
    rf = SEG / f"part-{num:02d}.refine.json"
    if rf.exists():
        texts = {rid: (he, en) for rid, he, en in rows_of(num)}
        for rid, x in json.loads(rf.read_text(encoding="utf-8")).items():
            he, en = texts.get(rid, ("", ""))
            if x["he"] != h(he) or x["en"] != h(en):
                print(f"{rid}: text changed since seg_refine.py; its extra cuts are not used")
                continue
            r = rows.setdefault(rid, {"he": h(he), "en": h(en), "he_cuts": [], "en_cuts": []})
            pairs = sorted(set(zip(r["he_cuts"], r["en_cuts"])) | {tuple(p) for p in x["extra"]})
            if any(b[1] <= a[1] for a, b in zip(pairs, pairs[1:])):
                print(f"{rid}: extra cuts out of order with the alignment; not used")
                continue
            r["he_cuts"], r["en_cuts"] = [p[0] for p in pairs], [p[1] for p in pairs]
    out = SEG / f"part-{num:02d}.seg.json"
    out.write_text(json.dumps({"part": num, "rows": rows}, ensure_ascii=False, indent=1), encoding="utf-8")
    pairs = sum(len(r["he_cuts"]) + 1 for r in rows.values())
    print(f"{out}: {done} rows split into {pairs} sentence pairs; {single} rows left as one paragraph")


if __name__ == "__main__":
    cmd, num = sys.argv[1], int(sys.argv[2])
    {"dump": dump, "apply": apply}[cmd](num)
