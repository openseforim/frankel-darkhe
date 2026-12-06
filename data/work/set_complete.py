import sys
sys.stdout.reconfigure(encoding="utf-8")
def sub(p, pairs):
    s = open(p, encoding="utf-8").read()
    for a, b in pairs:
        assert a in s, (p, a[:50])
        s = s.replace(a, b)
    open(p, "w", encoding="utf-8", newline="").write(s)

sub("scripts/config.py", [
    ('REST = "The introduction to the Mishnah: the Oral Law, the tannaim, the redaction"',
     'REST = ""  # the part of the book not translated yet; empty since the translation is complete (06-Dec-2026)'),
    ('"status_label": "In progress · preface and pp. 1–303 of 343"', '"status_label": "Complete · 41 parts"'),
])
sub("scripts/build_site.py", [
    ('note=f"{C.REST}: not yet translated.")', 'note=f"{C.REST}: not yet translated." if C.REST else None)'),
])
old = [l for l in open("README.md", encoding="utf-8").read().split("\n") if l.startswith("| 30– |")][0]
new = ("| 30–36 | pp. 235–303 (files p256–p325): the variants in Kilayim to Bikkurim; the order of the Orders and the "
       "tractates; Chapter Four (the rules of the Mishnah, Rules 1–45) | 06-Dec-2026. Translated by 15 subagents "
       "(units 48–62), the same method; additions to the brief in `data/work/brief-addendum-48-69.md`; one form for "
       "the list items and sigla of the variant lists (`data/work/normalize_48_69.py`); sentence pairs |\n"
       "| 37–41 | pp. 304–343 (files p325–p364): Chapter Five (the Tosefta, the halakhic midrashim, the Targums, the "
       "Septuagint, Josephus, the commentaries on the Mishnah from Rav Hai Gaon to R. Obadiah of Bertinoro); the "
       "additions and the table of errata | 06-Dec-2026. Translated by 7 subagents (units 63–69); sentence pairs |\n\n"
       "The translation is complete: the preface and all 343 pages, in 41 parts (69 units). Not included: the "
       "supplement *Tosafot u-mafteaḥ* (Leipzig 1867).")
sub("README.md", [(old, new)])
