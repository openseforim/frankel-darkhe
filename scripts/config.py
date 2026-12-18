"""Settings of the Darkhe ha-Mishnah reader, used by build_site.py and make_scans.py."""

SHORT = "Frankel, Darkhe ha-Mishnah"
TITLE_HE = "דרכי המשנה"
TITLE_HTML = "Zacharias Frankel, <i>Darkhe ha-Mishnah</i>"
SUBTITLE = "The ways of the Mishnah, with an English translation paragraph by paragraph"
EDITION = "Leipzig 1859"
SCAN_NAME = "the HathiTrust scan"
NOTES_HEAD = "Frankel's notes"
REST = ""  # the part of the book not translated yet; empty since the translation is complete (06-Dec-2026)

# page files are the pages of the HathiTrust PDF of hvd.hwmg1g (file pNNN = PDF page NNN). The PDF's first page is
# HathiTrust's notice, so file pNNN is image seq NNN-1 in the HathiTrust viewer (checked by the owner in the viewer, 24-Nov-2026).
PAGES_DIR = "data/pages"


# The HathiTrust viewer has 382 scans, the PDF 375 pages, so the offset between file pNNN and viewer seq changes.
# Checked by the owner in the viewer (04-Dec-2026): seq 25 = p. 5, seq 50 = p. 28, seq 75 = p. 51, seq 100 = p. 76,
# seq 178 = p. 154 (printed page = file number - 21). So up to p. 5 seq = file - 1; from p. 51 to p. 154 seq = file + 3;
# HathiTrust has 2 extra scans between pp. 5 and 28 and 2 between pp. 28 and 51 (places not known). Where the seq is not
# known, the link opens the book, not a wrong page. Add a checked range here to make more links exact.
SEQ_RANGES = [(1, 26, -1), (72, 175, 3)]  # (first file, last file, seq - file)


def scan_url(stem):
    n = int(stem[1:])
    for a, b, off in SEQ_RANGES:
        if a <= n <= b:
            return f"https://babel.hathitrust.org/cgi/pt?id=hvd.hwmg1g&seq={n + off}"
    return "https://babel.hathitrust.org/cgi/pt?id=hvd.hwmg1g"


PARTS = {
    1: ("The author's preface",
        "Why the Mishnah, the gate to the Oral Law, needs an introduction; Maimonides' introduction; the Breslau "
        "seminary and the plan of the book",
        ["p018", "p019", "p020", "p021"]),
}


def _pages(a, b):
    return [f"p{i:03d}" for i in range(a, b + 1)]


# A page given as 'p043-1' is the page up to its first heading; 'p043+1' is the page from its first heading.
PARTS.update({
    2: ("Chapter One: The history of the Mishnah",
        "From Ezra and the Scribes to the redaction of the Mishnah by Rabbi; the name and the sense of the word mishnah",
        _pages(22, 42) + ["p043-1"]),
    3: ("Chapter Two: The order of the Tannaim and the course of their study",
        "The generations of the sages; how their teachings were handed down; errors of the copyists in the names",
        ["p043+1"] + _pages(44, 49) + ["p050-1"]),
    4: ("The early sages: from Simeon the Just to Hillel and Shammai",
        "Simeon the Just, Antigonus of Sokho, the pairs, Yoḥanan the High Priest, Shemaiah and Avtalyon, Hillel and "
        "Shammai, the first pious men and the first elders",
        ["p050+1"] + _pages(51, 61) + ["p062-1"]),
    5: ("The Court of the Hasmoneans and the makers of takkanot",
        "The decrees of the Hasmonean court; the takkanot of the early generations as a whole",
        ["p062+1"] + _pages(63, 65) + ["p066-1"]),
    6: ("The sages of the halakhah, the first generation: Beit Shammai and Beit Hillel",
        "The first generation; the disputes of Beit Shammai and Beit Hillel in three divisions",
        ["p066+1"] + _pages(67, 76)),
    7: ("The first generation: from Akavia ben Mahalalel to Rabban Yoḥanan ben Zakkai",
        "Akavia ben Mahalalel, Rabban Gamaliel the Elder, R. Ḥanina the deputy high priest, the court of the priests, "
        "Admon, Ḥanan and Naḥum the Mede, Rabban Simeon ben Gamaliel, Rabban Yoḥanan ben Zakkai",
        _pages(77, 88) + ["p089-1"]),
    8: ("The second generation: from Rabban Gamaliel to R. Eliezer ben Jacob",
        "The sages of the second generation and the state of study after the destruction; Rabban Gamaliel, R. Ẓadok, "
        "R. Papias, R. Dosa ben Harkinas, R. Eliezer ben Jacob",
        ["p089+1"] + _pages(90, 95) + ["p096-1"]),
    9: ("R. Eliezer ben Hyrcanus",
        "His teachers and his way of study, his halakhot, his disputes, his strength in the a fortiori argument",
        ["p096+1"] + _pages(97, 103) + ["p104-1"]),
    10: ("R. Joshua ben Ḥananiah",
         "His halakhot by order, his character, his opponents, the ban of R. Eliezer and the deposition of Rabban Gamaliel",
         ["p104+1"] + _pages(105, 110) + ["p111-1"]),
    11: ("The second generation: from R. Yose the Priest to R. Eliezer bar Ẓadok",
         "R. Yose the Priest, R. Simeon ben Nethanel, R. Eleazar ben Arakh, R. Eleazar ben Azariah, R. Judah ben "
         "Betera, R. Eliezer bar Ẓadok",
         ["p111+1"] + _pages(112, 121) + ["p122-1"]),
    12: ("The third generation: R. Tarfon and R. Ishmael",
         "The sages of the third generation; R. Tarfon; R. Ishmael and his way of expounding",
         ["p122+1"] + _pages(123, 131) + ["p132-1"]),
    13: ("R. Akiva",
         "His way of expounding Scripture, the order of his study, his halakhot, his life and death",
         ["p132+1"] + _pages(133, 143) + ["p144-1"]),
    14: ("The third generation: from R. Yoḥanan ben Nuri to R. Simeon Shezuri",
         "R. Yoḥanan ben Nuri, R. Yose the Galilean, R. Eleazar ha-Moda'i, R. Ḥanina ben Antigonus, R. Simeon ben "
         "Nanas, R. Judah ben Bava, R. Ḥanina ben Gamaliel, R. Mattia ben Ḥeresh, R. Yoḥanan ben Beroka, R. Simeon "
         "Shezuri, and other sages of the generation",
         ["p144+1"] + _pages(145, 154) + ["p155-1"]),
    15: ("The first disciples of R. Akiva; \"at first\" and \"the first Mishnah\"",
         "Ben Azzai, Ben Zoma, Simeon the Temanite; the halakhot introduced with \"at first\"; the first Mishnah",
         ["p155+1"] + _pages(156, 163) + ["p164-1"]),
    16: ("The fourth generation: the school of R. Ishmael and the later disciples of R. Akiva",
         "The sages of the fourth generation; Tanna de-Vei R. Ishmael; the later disciples of R. Akiva",
         ["p164+1"] + _pages(165, 174) + ["p175-1"]),
    17: ("R. Meir",
         "His teachers, his halakhot, his aggadah and ethics, his colleagues, the sources of his halakhot",
         ["p175+1"] + _pages(176, 178) + ["p179-1"]),
    18: ("R. Judah",
         "His name and title, the Sifra, his ways of reasoning, the traditions he reports, his halakhot",
         ["p179+1"] + _pages(180, 184) + ["p185-1"]),
    19: ("R. Yose",
         "His family and teachers, his way of study, his halakhot and aggadah, the dots over letters, *Seder Olam*",
         ["p185+1"] + _pages(186, 188) + ["p189-1"]),
    20: ("R. Simeon",
         "R. Simeon ben Yoḥai: his life, his ways of reasoning (general rules, measures, decision in doubt, the reason "
         "of the verse), his halakhot and aggadah, his colleagues",
         ["p189+1"] + _pages(190, 193) + ["p194-1"]),
    21: ("R. Eleazar and R. Yoḥanan the Sandal-maker",
         "R. Eleazar ben Shammua and his disciples; R. Yoḥanan the Sandal-maker of Alexandria",
         ["p194+1"] + _pages(195, 196) + ["p197-1"]),
    22: ("From R. Eleazar ben Jacob to R. Eleazar ben Ẓadok",
         "The last disciples of R. Akiva: R. Eleazar ben Jacob, R. Nehemiah; Abba Shaul and his inquiries into "
         "antiquities; R. Joshua ben Korḥa; R. Eleazar ben Ẓadok",
         ["p197+1", "p198", "p199-3"]),
    23: ("Rabban Simeon ben Gamaliel and the end of the fourth generation",
         "His quarrel with R. Meir, his halakhot for the good of the community, his reports of former days; R. Ishmael "
         "the son of R. Yoḥanan ben Beroka; other sages of the generation",
         ["p199+3"] + _pages(200, 207) + ["p208-1"]),
    24: ("The fifth generation: R. Nathan",
         "The sages of the fifth generation; R. Nathan the Babylonian, his halakhot, his geometry, *Avot de-Rabbi Natan*",
         ["p208+1"] + _pages(209, 211) + ["p212-1"]),
    25: ("Rabbi Judah the Prince",
         "His title Rabbi, Antoninus, his redaction of the Mishnah, his halakhot and practical rulings",
         ["p212+1"] + _pages(213, 218) + ["p219-1"]),
    26: ("The fifth generation: from Symmachus to R. Simeon ben Menasya; the end of Chapter Two",
         "Symmachus, R. Yose ben Judah and his brothers, R. Menaḥem, R. Eleazar ben Simeon, R. Simeon ben Eleazar, "
         "R. Yose ben ha-Meshullam, R. Simeon ben Menasya; how the sages of the halakhah disputed",
         ["p219+1"] + _pages(220, 229) + ["p230-1"]),
    27: ("Chapter Three: the redactors of the Mishnah",
         "The redactors of the Mishnah, from R. Akiva and R. Meir to Rabbi; the order of the orders and of the tractates",
         ["p230+1"] + _pages(231, 239) + ["p240-1"]),
    28: ("The versions of the Mishnah; variants in Berakhot",
         "The printed and manuscript versions of the Mishnah in our hands, and their variant readings in Berakhot",
         ["p240+1"] + _pages(241, 249) + ["p250-1"]),
    29: ("Variants in Peah and Demai",
         "Variant readings of the Mishnah in tractates Peah and Demai",
         ["p250+1"] + _pages(251, 255) + ["p256-1"]),
    30: ("Variants in Kilayim and Shevi'it",
         "Variant readings of the Mishnah in tractates Kilayim and Shevi'it",
         ["p256+1"] + _pages(257, 265) + ["p266-1"]),
    31: ("Variants in Terumot, Ma'asrot, Ma'aser Sheni, Challah, Orlah and Bikkurim",
         "Variant readings of the Mishnah in the last six tractates of Seder Zera'im",
         ["p266+1"] + _pages(267, 274)),
    32: ("The order of the Orders and the tractates",
         "The six Orders and their sequence; the order of the tractates inside each Order, from Zera'im to Tahorot; "
         "the end of Chapter Three",
         _pages(275, 286)),
    33: ("Chapter Four: The rules of the Mishnah, Rules 1–13",
         "The purpose of the rules; the anonymous Mishnah, the individual and the many, the Sages, disputes and "
         "their order",
         _pages(287, 297) + ["p298-1"]),
    34: ("The rules of the Mishnah, Rules 14–25",
         "Rules 14 to 25, with their remarks",
         ["p298+1"] + _pages(299, 306)),
    35: ("The rules of the Mishnah, Rules 26–33",
         "Rules 26 to 33, with their remarks",
         _pages(307, 311) + ["p312-1"]),
    36: ("The rules of the Mishnah, Rules 34–45",
         "Rules 34 to 45, with their remarks; the end of Chapter Four",
         ["p312+1"] + _pages(313, 324) + ["p325-1"]),
    37: ("Chapter Five: The books useful for understanding the Mishnah; the Tosefta and the halakhic midrashim",
         "The Tosefta; Mekhilta, Sifra and Sifrei; the baraita",
         ["p325+1"] + _pages(326, 333) + ["p334-1"]),
    38: ("The Aramaic Targums, the Septuagint and Josephus",
         "What the Aramaic Targums, the Septuagint and Josephus give for the understanding of the Mishnah",
         ["p334+1", "p335", "p336", "p337-1"]),
    39: ("The commentaries on the Mishnah: Rav Hai Gaon and Maimonides",
         "The books that explain the Mishnah; the commentary of Rav Hai on Seder Tahorot; the commentary of "
         "Maimonides",
         ["p337+1"] + _pages(338, 349) + ["p350-1"]),
    40: ("The commentaries on the Mishnah: from R. Samson of Sens to R. Obadiah of Bertinoro",
         "R. Samson of Sens, R. Isaac ben Melchizedek, R. Abraham ben David, Rav Shemaiah, R. Meir of Rothenburg, "
         "R. Asher, R. Obadiah of Bertinoro; the later commentaries and the translations",
         ["p350+1"] + _pages(351, 361)),
    41: ("Additions and table of errata",
         "Frankel's additions to the book and his table of errata",
         _pages(362, 364)),
})

ABOUT = """Zacharias Frankel (1801–1875), chief rabbi of Dresden and from 1854 the first head of the Jewish Theological
Seminary at Breslau, published <i>Darkhe ha-Mishnah</i> (Leipzig 1859; Latin title <i>Hodegetica in Mischnam</i>) as the
first critical history of the Mishnah and its sages. Its historical account of the Oral Law set off one of the great
controversies of nineteenth-century Judaism. It has never been translated into English."""

# A page spec 'p049-1' cuts at the 1st heading of the page. The print numbers the notes from 1 on each page; the
# reader numbers them through the part. A call: a number and ')' right after a word; not a page reference
# "(ד' 21)", "צד 21)", "דף 21)".
SPLIT_AT = "heading"
FN_SEQ = "all"
CALL_RE = r"""(?<=[א-ת׳״'"“”„),?!])(?<!ד')(?<!צד)(?<!דף)\s?(\d{1,2})\)"""
# The paragraph "About this text" at the top of each part page ({pages}, {edition}, {scan_name} are filled in).
PART_ABOUT = """Pp. {pages} ({edition}). One row is one heading or one paragraph of the print; the author's own
footnotes, if any, follow the text. Boxes marked "p. N" in the Hebrew show where a printed page begins; they link to
{scan_name}, and the <b>Scan</b> button at the top shows the page beside the text. References in
<span class="ref">[gray brackets]</span> are the translator's. <a class="warn" href="#notes">⚠</a> marks an uncertain
rendering. The Hebrew was checked against the scan line by line; spelling and abbreviations are as printed."""

BACKGROUND_BLURB = "Frankel, the Breslau seminary, and the controversy over the book."

INDEX_BODY = """<h2>The Hebrew text</h2>
<ul>
<li><b>Base text:</b> the first edition, Leipzig 1859. Scan: Harvard copy at HathiTrust,
<a href="https://babel.hathitrust.org/cgi/pt?id=hvd.hwmg1g">hvd.hwmg1g</a> (public domain). The supplement
(<i>Tosafot u-mafteaḥ</i>, 1867) is not included yet.</li>
<li><b>OCR:</b> Kraken with the PP-OCRv6 model, line by line, then checked against the scan by eye. The print confuses
similar letters (Frankel himself warns of ה and ח), so some words are read by sense; these are noted.</li>
</ul>

<h2>Method</h2>
<ul>
<li><b>Rows.</b> One row is one heading or one paragraph of the print.</li>
<li><b>English.</b> Close to the Hebrew; Frankel's rhymed prose in the preface is translated for sense, with biblical
phrases identified in gray brackets.</li>
<li><b>Uncertain renderings</b> have the mark ⚠ and a note at the end of the page.</li>
<li><b>Translator.</b> The translation is by Claude (Anthropic), directed and reviewed by Ezra Brand.</li>
</ul>

<h2>Translations that exist</h2>
<ul><li>None in English is known.</li></ul>"""

WORK = {"schema": 1, "slug": "frankel-darkhe", "order": 37, "kind": "translation",
        "title": "Zacharias Frankel, *Darkhe ha-Mishnah*", "short_title": "*Darkhe ha-Mishnah*", "title_he": TITLE_HE,
        "author": "Zacharias Frankel (1801–1875)",
        "status_label": "Complete · 41 parts",
        "start": "part-01.html", "start_label": "The author's preface",
        "summary": "The first critical history of the Mishnah and its sages, with an English translation paragraph by paragraph.",
        "base_edition": {"label": "Leipzig 1859; HathiTrust scan", "scan_url": "https://babel.hathitrust.org/cgi/pt?id=hvd.hwmg1g"},
        "method": "Paragraph-aligned Hebrew and English; Hebrew from Kraken OCR checked against the scan.",
        "cite": "Zacharias Frankel, *Darkhe ha-Mishnah*, Hebrew text with English translation, ed. Ezra Brand. Open Seforim",
        "url": "https://openseforim.org/frankel-darkhe/", "repo": "https://github.com/openseforim/frankel-darkhe", "doi": "10.5281/zenodo.24559624",
        "licence": {"name": "CC BY-SA 4.0", "url": "https://creativecommons.org/licenses/by-sa/4.0/"}}
