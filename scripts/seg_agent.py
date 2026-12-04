"""Frankel reader (ported from weiss-dor-dor, 04-Dec-2026). Sentence alignment by Claude Code subagents instead of a model on OpenRouter (no API cost), 1-Dec-2026.
Same files as seg_llm.py / seg_refine.py, so seg_align.py apply and build_site.py work unchanged.

  py -3.13 -I scripts/seg_agent.py check NN      fills single-piece rows into data/seg/part-NN.align.txt and checks
                                                 every line (cover all pieces, in order); lists missing rows and errors
  py -3.13 -I scripts/seg_agent.py refjobs NN    after `seg_align.py apply NN`: writes data/seg/part-NN.refjobs.txt,
                                                 the oversized pairs (> 200 English words, 2+ English sentences)
  py -3.13 -I scripts/seg_agent.py refapply NN   reads data/seg/part-NN.refine.txt (lines `J3: E1 > words | E2-4 > words`),
                                                 finds the Hebrew anchors (seg_refine.resolve) and writes part-NN.refine.json

Brief for the agents: data/seg/AGENT_BRIEF.md."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, str(Path(__file__).parent))
import seg_align as sa  # noqa: E402

WORDS = 200
TOKEN = re.compile(r"⟦[^⟧]*⟧|\{page:[^}]*\}")


def check_line(line, nh, ne):
    """None if the line is a valid alignment of nh x ne pieces, else the error (from weiss seg_llm.check)."""
    groups = [g for g in line.split("|") if g.strip()]
    if not groups:
        return "no groups"
    nexth = nexte = 1
    for g in groups:
        if "=" not in g:
            return f"group '{g.strip()}' has no '='"
        l, r = g.split("=", 1)
        ranges = []
        for s, side, n in ((l, "H", nh), (r, "E", ne)):
            m = re.fullmatch(rf"{side}(\d+)(?:-{side}?(\d+))?", s.strip())
            if not m:
                return f"cannot read '{s.strip()}'"
            a, b = int(m.group(1)), int(m.group(2) or m.group(1))
            if not 1 <= a <= b <= n:
                return f"{s.strip()} is outside {side}1..{side}{n}"
            ranges.append((a, b))
        (ha, hz), (ea, ez) = ranges
        if ha != nexth or ea != nexte:
            return f"group '{g.strip()}' does not follow on (expected H{nexth} and E{nexte})"
        nexth, nexte = hz + 1, ez + 1
    if nexth != nh + 1 or nexte != ne + 1:
        return f"the groups end at H{nexth - 1}/E{nexte - 1}, the row has H{nh}/E{ne}"
    return None


def norm(w):
    return re.sub(r"[^א-ת0-9]", "", TOKEN.sub("", w))


def he_tokens(he):
    out = []
    for m in re.finditer(r"\S+", he):
        w = m.group(0)
        if TOKEN.fullmatch(w):
            continue
        nw = norm(w)
        if nw:
            out.append((m.start(), nw))
    return out


def find_anchor(toks, anchor, after):
    aw = [x for x in (norm(w) for w in anchor.split()) if x][:6]
    if not aw:
        return None
    for i in range(after + 1, len(toks) - len(aw) + 1):
        if all(toks[i + j][1] == aw[j] for j in range(len(aw))):
            return i
    return None


def resolve(line, he, ne):
    """[(he offset, last E of the previous group)] of the inner cuts (from weiss seg_refine.resolve)."""
    toks = he_tokens(he)
    groups = [g for g in line.split("|") if g.strip()]
    nexte, last, cuts, prev_b = 1, -1, [], 0
    for gi, g in enumerate(groups):
        if ">" not in g:
            raise ValueError(f"group '{g.strip()}' has no '>'")
        l, anchor = g.split(">", 1)
        m = re.fullmatch(r"E(\d+)(?:-E?(\d+))?", l.strip())
        if not m:
            raise ValueError(f"cannot read '{l.strip()}'")
        a, b = int(m.group(1)), int(m.group(2) or m.group(1))
        if a != nexte or b < a or b > ne:
            raise ValueError(f"'{l.strip()}' does not follow on (expected E{nexte}, E1..E{ne})")
        i = 0 if gi == 0 else find_anchor(toks, anchor, last)
        if i is None:
            raise ValueError(f"the Hebrew words '{anchor.strip()}' are not found after the previous group")
        if gi:
            cuts.append((toks[i][0], prev_b))
        last, nexte, prev_b = i, b + 1, b
    if nexte != ne + 1:
        raise ValueError(f"the groups end at E{nexte - 1}, the passage has E1..E{ne}")
    return cuts


def read_lines(f):
    out = {}
    if f.exists():
        for line in f.read_text(encoding="utf-8").splitlines():
            line = line.split("#")[0].strip()
            if ":" in line:
                rid, rest = line.split(":", 1)
                out[rid.strip()] = rest.strip()
    return out


def check(num):
    f = sa.SEG / f"part-{num:02d}.align.txt"
    lines = read_lines(f)
    order, bad, missing = [], [], []
    for rid, he, en in sa.rows_of(num):
        hc, ec = sa.split_row(he, en)
        nh, ne = len(hc) + 1, len(ec) + 1
        if nh == 1 and ne == 1:
            continue
        if rid not in lines and (nh == 1 or ne == 1):
            lines[rid] = f"H1{'-' + str(nh) if nh > 1 else ''}=E1{'-' + str(ne) if ne > 1 else ''}"
        if rid not in lines:
            missing.append(f"{rid} ({nh} H, {ne} E)")
            continue
        err = check_line(lines[rid], nh, ne)
        if err:
            bad.append(f"{rid} ({nh} H, {ne} E): {err}")
        order.append(rid)
    f.write_text("".join(f"{r}: {lines[r]}\n" for r in order), encoding="utf-8")
    print(f"part {num}: {len(order)} rows in {f.name}; {len(missing)} missing; {len(bad)} with errors")
    for x in missing:
        print("  missing:", x)
    for x in bad:
        print("  ERROR:", x)
    return not bad and not missing


def jobs_of(num):
    rows = {r: (h, e) for r, h, e in sa.rows_of(num)}
    s = json.loads((sa.SEG / f"part-{num:02d}.seg.json").read_text(encoding="utf-8"))["rows"]
    out = []
    for rid, x in s.items():
        he, en = rows[rid]
        hb, eb = [0] + x["he_cuts"] + [len(he)], [0] + x["en_cuts"] + [len(en)]
        for g in range(len(eb) - 1):
            en_seg = en[eb[g]:eb[g + 1]]
            if len(en_seg.split()) > WORDS:
                ec = sa.merge_short(en_seg, sa.cuts(en_seg, "en"), 3)
                if ec:
                    out.append((rid, hb[g], hb[g + 1], eb[g], eb[g + 1], he, en, ec))
    return out


def refjobs(num):
    out = [f"# Part {num}: oversized pairs. Answer in part-{num:02d}.refine.txt, one line per job:",
           "#   J1: E1 > first 4-6 Hebrew words | E2-3 > first 4-6 Hebrew words of the next group | ...", ""]
    js = jobs_of(num)
    for i, (rid, h0, h1, e0, e1, he, en, ec) in enumerate(js, 1):
        ep = sa.pieces(en[e0:e1], ec)
        out += [f"======== J{i}  ({rid}, {len(ep)} E)", "Hebrew:", sa.readable(he[h0:h1]), ""]
        out += [f"E{k}: {p}" for k, p in enumerate(ep, 1)] + [""]
    f = sa.SEG / f"part-{num:02d}.refjobs.txt"
    f.write_text("\n".join(out), encoding="utf-8")
    print(f"{f}: {len(js)} oversized pairs")


def refapply(num):
    js = jobs_of(num)
    ans = read_lines(sa.SEG / f"part-{num:02d}.refine.txt")
    found, fails = {}, []
    for i, (rid, h0, h1, e0, e1, he, en, ec) in enumerate(js, 1):
        line = ans.get(f"J{i}")
        if not line:
            fails.append(f"J{i}: no answer")
            continue
        en_seg = en[e0:e1]
        b = [0] + ec + [len(en_seg)]
        try:
            cuts = resolve(line, he[h0:h1], len(ec) + 1)
        except ValueError as e:
            fails.append(f"J{i}: {e}")
            continue
        ex = [(h0 + hh, e0 + b[e]) for hh, e in cuts if 0 < hh < h1 - h0 and 0 < b[e] < e1 - e0]
        if ex:
            found.setdefault(rid, []).extend(ex)
    f = sa.SEG / f"part-{num:02d}.refine.json"
    rows = {r: (h, e) for r, h, e in sa.rows_of(num)}
    old = json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}
    for rid, extra in found.items():
        he, en = rows[rid]
        old[rid] = {"he": sa.h(he), "en": sa.h(en), "extra": sorted(set(map(tuple, extra)))}
    if old:
        f.write_text(json.dumps(old, ensure_ascii=False, indent=1), encoding="utf-8")
    n = sum(len(x) for x in found.values())
    print(f"part {num}: {len(js)} jobs, {n} extra cuts in {len(found)} rows; {len(fails)} failed")
    for x in fails:
        print("  ERROR:", x)


if __name__ == "__main__":
    cmd, num = sys.argv[1], int(sys.argv[2])
    ok = {"check": check, "refjobs": refjobs, "refapply": refapply}[cmd](num)
    sys.exit(1 if ok is False else 0)
