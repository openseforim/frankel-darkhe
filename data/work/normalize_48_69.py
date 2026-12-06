"""One form for the variant-list items, sigla and headings across units 45-69 (run once, before assembly)."""
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
W = Path(__file__).resolve().parent
n_changes = 0


def fix_start(en):
    s = en
    lead = ""
    m = re.match(r"(— )", s)
    if m:
        lead, s = m.group(1), s[2:]
    s = re.sub(r"^Chapter (\d+), [Mm]ishnah (\d+)", r"\1:\2", s)
    s = re.sub(r"^Ibid\., [Mm]ishnah (\d+), mishnah (\d+)", r"Ibid. \1, \2", s)
    s = re.sub(r"^Ibid\., [Mm]ishnayot (\d+) and (\d+)", r"Ibid. \1 and \2", s)
    s = re.sub(r"^Ibid\., [Mm]ishnah (\d+)", r"Ibid. \1", s)
    s = re.sub(r"^Ibid\. \d+:(\d+)", r"Ibid. \1", s)
    s = re.sub(r"^(\d+):(\d+), mishnah (\d+), mishnah (\d+)", r"\1:\2, \3, \4", s)
    return lead + s


for n in range(45, 70):
    p = W / f"u{n}.json"
    if not p.exists():
        continue
    u = json.loads(p.read_text(encoding="utf-8"))
    before = json.dumps(u, ensure_ascii=False)
    for r in u["rows"]:
        if r["kind"] == "h":
            r["en"] = re.sub(r"\.(\s*⚠\d+)?$", r"\1", r["en"]).replace("Kil'ayim", "Kilayim")
        elif 45 <= n <= 51:
            r["en"] = fix_start(r["en"])
        for k in ("en",):
            r[k] = r[k].replace("Kil'ayim", "Kilayim")
            if 45 <= n <= 51:
                r[k] = r[k].replace("the lemma", "the citation")
    for f in u["footnotes"]:
        f["en"] = f["en"].replace("Kil'ayim", "Kilayim")
    after = json.dumps(u, ensure_ascii=False)
    if before != after:
        n_changes += 1
        p.write_text(json.dumps(u, ensure_ascii=False, indent=1), encoding="utf-8")
        print("changed", p.name)
print(n_changes, "files changed")
