"""Build a Frankel reader: docs/part-NN.html per translated part, docs/index.html, docs/background.html (if any),
docs/work.json. The work-specific settings are in scripts/config.py.

  py -3.13 -I scripts/build_site.py

Hebrew: checked pages data/he/pNNN.txt (page files of the scan PDF), line for line as printed, with marks:
  '@ N'      the printed page number (first line)
  '# text'   a heading, one unit each
  blank line a paragraph break (paragraphs run on across pages)
  '---'      the footnote rule: the lines after it are the page's footnotes, each starting 'N)'
English: data/en/part-NN.en.txt, one block per Hebrew unit, blank lines between; data/en/part-NN.fn.en.txt, one block
per footnote ('N) ...'), in order; ⚠n uncertain, explained in part-NN.notes.json."""
import hashlib
import html
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import config as C  # noqa: E402
import cite  # noqa: E402  (citations -> Sefaria links, as in the Weiss reader)
DOCS = ROOT / "docs"
e = html.escape
TOK = re.compile(r"\{page:(p\d{3})\}")

PARTS = C.PARTS
CALLS = {}  # (page stem, printed call number) -> number through the part; filled by parse_pages
PRINTED = {}  # page file -> printed page number (filled from the checked pages' first line '@ N', if any)

sys.path.insert(0, str(ROOT.parent / "openseforim-site" / "tools"))
import oslib  # noqa: E402  (the shared build library: openseforim-site/tools/oslib.py)
HEAD = oslib.HEAD
read_blocks, split_spec, italics = oslib.read_blocks, oslib.split_spec, oslib.italics
seg_hash, seg_split = oslib.seg_hash, oslib.seg_split


def seg_rows(num):
    return oslib.seg_rows(ROOT, num)


def page_label(stem):
    return oslib.page_label(stem, PRINTED)


def fmt_he(text, stem_for_calls):
    return oslib.fmt_he(text, TOK, page_label, C.scan_url, C.SCAN_NAME)


def toc_html():
    return oslib.toc_parts(PARTS, C.REST)


def index_page(counts):
    oslib.index_page(ROOT, DOCS, C, toc_html())


def background_page():
    oslib.background_page(ROOT, DOCS, C)


def work_json():
    oslib.work_json(DOCS, C.WORK)


def parse_pages(stems):
    """Units (('h'|'p', text)) and footnotes ((page stem, number, text)) of a run of checked pages."""
    units, notes, para = [], [], []
    # a call: a number and ')' right after a word; not a page reference "(ד' 21)", "צד 21)", "דף 21)"
    call = re.compile(r"(?<=[א-ת׳״'\"“”„),?!])(?<!ד')(?<!צד)(?<!דף)\s?(\d{1,2})\)")
    nonlocal_seq = [0]  # the print numbers notes per page; the reader numbers them through the part
    cur = None  # a note may run on into the next page's footnote block
    CALLS.clear()
    for spec in stems:
        stem, mode, kth = split_spec(spec)
        local = {}
        lines = (ROOT / "data" / "he" / f"{stem}.txt").read_text(encoding="utf-8").splitlines()
        if lines and lines[0].startswith("@"):
            PRINTED[stem] = lines[0][1:].strip(); lines = lines[1:]
        body, fn = lines, []
        if "---" in [l.strip() for l in lines]:
            k = [l.strip() for l in lines].index("---")
            body, fn = lines[:k], lines[k + 1:]
        if mode:
            # a part that ends or begins at the kth heading ('# ' line) of the page
            heads = [i for i, l in enumerate(body) if l.strip().startswith("# ")]
            cut = heads[kth - 1]
            body = body[:cut] if mode == "-" else [""] + body[cut:]
        first = True
        for l in body:
            s = l.strip()
            def num(m):
                nonlocal_seq[0] += 1; local[m.group(1)] = nonlocal_seq[0]; CALLS[(stem, m.group(1))] = nonlocal_seq[0]
                return f"⟦{nonlocal_seq[0]}⟧"
            s = call.sub(num, s)
            if first and s:
                s = f"{{page:{stem}}} " + s
                first = False
            if not s:
                if para:
                    units.append(("p", " ".join(para))); para = []
            elif s.startswith("#+") and units and units[-1][0] == "h" and not para:
                # the second printed line of a heading: one row with the line before
                units[-1] = ("h", units[-1][1] + " " + s[2:].strip())
            elif s.lstrip("{}page:v_0123456789 ").startswith("#"):
                if para:
                    units.append(("p", " ".join(para))); para = []
                tok = re.match(r"(\{page:[^}]+\}\s*)?#\s*(.*)", s)
                units.append(("h", (tok.group(1) or "") + tok.group(2)))
            else:
                para.append(s)
        for l in fn:
            s = l.strip()
            m = re.match(r"^(\d+)\)\s*(.*)", s)
            if m:
                if m.group(1) not in local:
                    if mode:  # the call is in the other half of a split page
                        cur = None
                        continue
                    sys.exit(f"{stem}: footnote {m.group(1)} has no call in the text")
                cur = [stem, str(local[m.group(1)]), m.group(2)]; notes.append(cur)
            elif cur and s and mode != "+":
                cur[2] += " " + s
    if para:
        units.append(("p", " ".join(para)))
    return units, notes


def fmt_en(text, before=""):
    """English: italics, citations as Sefaria links (a.ref; /assets/os-verses.js shows the text in a popup),
    [translator's references], footnote calls, ⚠ marks. `before`: the earlier sentences of the same paragraph."""
    text = cite.link_outside_osv(italics(e(text, quote=False)), before)
    text = re.sub(r"\[([^\]]+)\]", r'<span class="ref">[\1]</span>', text)
    text = re.sub(r"\{(\d{1,2})\}", r'<sup class="fn" id="fnref-\1"><a href="#fn-\1">\1</a></sup>', text)
    return re.sub(r"\s*⚠(\d+)", r' <a class="warn" href="#n\1" id="r\1" title="uncertain rendering">⚠\1</a>', text)


def part_page(num):
    title, subtitle, stems = PARTS[num]
    units, notes = parse_pages(stems)
    en = read_blocks(ROOT / "data" / "en" / f"part-{num:02d}.en.txt")
    fn_en = read_blocks(ROOT / "data" / "en" / f"part-{num:02d}.fn.en.txt")
    warn = json.loads((ROOT / "data" / "en" / f"part-{num:02d}.notes.json").read_text(encoding="utf-8"))
    if len(units) != len(en) or len(notes) != len(fn_en):
        sys.exit(f"part {num}: Hebrew {len(units)} units / {len(notes)} footnotes, English {len(en)} / {len(fn_en)}")
    for stem in dict.fromkeys(split_spec(s)[0] for s in stems):
        if not (DOCS / "scans" / f"{stem}.jpg").exists():
            sys.exit(f"part {num}: no page image docs/scans/{stem}.jpg; run scripts/make_scans.py")
    rows, cur = [], None
    segs = seg_rows(num)
    for i, ((kind, h), x) in enumerate(zip(units, en), 1):
        cls = "row head" if kind == "h" else "row"
        starts = [m.group(1) for m in TOK.finditer(h)]
        pg = ([cur] if cur and not h.startswith("{page:") else []) + starts
        cur = starts[-1] if starts else cur
        nums = [page_label(x) for x in pg]
        lab = f"row {i}, " + (f"p. {nums[0]}" if len(nums) == 1 else f"pp. {nums[0]}–{nums[-1]}")
        sg = segs.get(f"u{i}")
        if sg and (sg["he"] != seg_hash(h) or sg["en"] != seg_hash(x)):
            print(f"part {num}: row u{i} changed since it was aligned; shown as one paragraph (run scripts/seg_align.py)")
            sg = None
        if sg:
            hp, ep = seg_split(h, sg["he_cuts"]), seg_split(x, sg["en_cuts"])
            he_html = " ".join(f'<span class="s" data-s="{k}">{fmt_he(s, None)}</span>' for k, s in enumerate(hp, 1))
            en_html = " ".join(f'<span class="s" data-s="{k}">{fmt_en(s, " ".join(ep[:k - 1]))}</span>'
                               for k, s in enumerate(ep, 1))
            cls += " segd"
        else:
            he_html, en_html = fmt_he(h, None), fmt_en(x)
        rows.append(f'<div class="{cls}" id="u{i}" data-label="{lab}"><a class="ln" href="#u{i}">{i}</a>'
                    f'<p class="en">{en_html}</p><p class="he" lang="he" dir="rtl">{he_html}</p></div>')
    fnrows = []
    for (stem, n, h), x in zip(notes, fn_en):
        x = re.sub(r"^\d+\)\s*", "", x)
        fnrows.append(f'<div class="row fnrow" id="fn-{n}" data-label="note {n} (p. {page_label(stem)})"><a class="ln back" href="#fnref-{n}" title="Back to the text">{n}<span aria-hidden="true"> ↩</span></a>'
                      f'<p class="en">{fmt_en(x)} <a class="fnback" href="#fnref-{n}">↩ back to the text</a></p><p class="he" lang="he" dir="rtl">{e(h, quote=False)}'
                      f' <span class="fnpage">(p. {page_label(stem)})</span></p></div>')
    marks = set(re.findall(r"⚠(\d+)", " ".join(en + fn_en)))
    if marks - set(warn):
        sys.exit(f"part {num}: notes missing for ⚠{sorted(marks - set(warn))}")
    warn_rows = "\n".join(f'<li id="n{k}"><a href="#r{k}">⚠{k}</a> <span lang="he" dir="rtl" class="he-inline">{e(v["he"])}</span>'
                          f' — {cite.link(italics(e(v["note"], quote=False)))}</li>' for k, v in warn.items())
    pages = ", ".join(page_label(s) for s in dict.fromkeys(split_spec(x)[0] for x in stems))
    page = HEAD.format(title=f"{e(title)} — {C.SHORT}") + f"""<header class="chapter">
<nav class="crumb" aria-label="Parts"><span><a href="index.html">All parts</a> · Part {num}</span></nav>
<p class="title-he" lang="he" dir="rtl">{C.TITLE_HE}</p>
<h1>{e(title)}</h1>
<p class="sub">{e(subtitle)}</p>
<details class="about"><summary>About this text</summary>
<p class="meta">Pp. {pages} ({C.EDITION}). One row is one heading or one paragraph of the print; the author's own
footnotes, if any, follow the text. Boxes marked "p. N" in the Hebrew show where a printed page begins; they link to
{C.SCAN_NAME}, and the <b>Scan</b> button at the top shows the page beside the text. References in
<span class="ref">[gray brackets]</span> are the translator's. <a class="warn" href="#notes">⚠</a> marks an uncertain
rendering. The Hebrew was checked against the scan line by line; spelling and abbreviations are as printed.</p>
</details>
</header>
<main class="prose">
{chr(10).join(rows)}
{(chr(10) + '<h2 class="fnhead">' + C.NOTES_HEAD + '</h2>' + chr(10) + chr(10).join(fnrows)) if fnrows else ""}
</main>
<footer id="notes">
{('<h2>Uncertain renderings</h2>' + chr(10) + '<ul class="notes">' + chr(10) + warn_rows + chr(10) + '</ul>') if warn_rows else ''}
<nav class="crumb foot" aria-label="Parts"><span><a href="index.html">All parts</a></span></nav>
</footer>
</body>
</html>
"""
    (DOCS / f"part-{num:02d}.html").write_text(page, encoding="utf-8")
    print(f"wrote docs/part-{num:02d}.html: {len(units)} units, {len(notes)} footnotes")
    return len(units)


def main():
    DOCS.mkdir(exist_ok=True)
    counts = {k: part_page(k) for k in sorted(PARTS)}
    index_page(counts)
    background_page()
    work_json()


if __name__ == "__main__":
    main()
    oslib.postbuild(C.WORK["slug"], DOCS)
