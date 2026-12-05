# Brief: proofread and translate one unit of Frankel, *Darkhe ha-Mishnah*

You work on the Open Seforim reader of Zacharias Frankel, *Darkhe ha-Mishnah* (Leipzig 1859; Latin title *Hodegetica
in Mischnam*), the first critical history of the Mishnah and its sages, in Hebrew. The repository is
`C:\Users\ezrab\Ezra Brandt\Claude\judaica\frankel-darkhe` (below: REPO). The author's preface is done (the pilot). Your unit is
five page images of the HathiTrust scan. Many agents work in parallel on other units, so stay inside your own pages
and files.

Use `py -3.13` for Python (never `python`), and put `sys.stdout.reconfigure(encoding="utf-8")` at the top of every
script. Write scripts and crops only inside your unit folder `REPO\data\work\uNN\`. Write no other files than the
ones named under "Output". Do not run git and do not use the network.

## Inputs

- `REPO\data\work\uNN\input.txt`: Kraken OCR of your pages, one line per printed line, as `[stem:line] text`, body
  and footnotes together, not corrected. Each page block starts with `=== page STEM (image PATH)`. The last block is
  the next unit's page: read it only to finish your last paragraph or footnote.
- The page images `REPO\data\pages\STEM.png` (grayscale, about 2676×4622). To read them, crop each page into
  horizontal strips with a small overlap (PIL): the body (large type) in about 5 strips of 8–9 lines at full width,
  the footnotes (small type) in strips of about 6 lines, enlarged 1.5× (LANCZOS). Save the crops in your unit folder
  and Read them, at most about 8 images per Read batch. Enlarge a single word further when you are in doubt. Make
  only the crops you need (one set per page, no loops that write thousands of files). Earlier agents' crop
  scripts ran in endless `while` loops and wrote 26,000–76,000 files: use `for` loops over fixed ranges only, and
  count the files after the first page.
- Style model: read `REPO\data\he\p019.txt`, the first two paragraphs of `REPO\data\en\part-01.en.txt`, and
  `C:\Users\ezrab\Ezra Brandt\Claude\judaica\weiss-dor-dor\data\work\u402.json` (a unit of a sister work, same format,
  same period of scholarship) before you start.

## 1. Proofread the Hebrew and write one file per page

Compare every OCR line with the image and correct it. Typical OCR errors in this type: ג read as נ, ר as ד, ח as ת or
ה, ז as ו, ט as מ, ס as ם, ב as כ, ן for ] at the end of the running head; quotation marks ,,…" come out as ,„ or
garbage. Frankel himself warns in the preface that the print confuses ה and ח: decide by the image first, then by
sense; never correct from memory of the source quoted. Keep spelling, abbreviations and punctuation as printed (do not
expand ר"ע, פ"א מ"ב, עיי' etc.).

Write `REPO\data\he\STEM.txt` for each page of your unit (not for the next unit's page), in this format:

```
@ 98
first line of the body as printed
...
last line of the body
---
1) first line of footnote 1 as printed
second line of footnote 1
2) footnote 2 ...
```

- Line 1 is `@ N`, the printed page number (in this book the printed number is the file number minus 21: p050 is
  page 29; check it against the page). Drop the running head (the top line, e.g. `שמעון הצדיק] — 29 — [אנטיגנוס
  איש סוכו`, or `— 10 —`) and any catchword or signature mark at the foot of the page.
- One line per printed line.
- If the first body line of the page **begins a new paragraph** (it is indented, or it is a heading) put one empty
  line right after `@ N`. If it continues the paragraph of the page before, start with that line directly.
- An empty line marks a paragraph break (an indented line) inside the page.
- A heading is a line of its own starting with `# `: chapter titles (`# פרק ראשון.`, `# קורות המשנה.`), section titles,
  and the name of a sage that opens his entry, printed centered on its own line (`# ר' יוחנן בן ברוקא.`). A heading
  printed over two lines gives one row: write its second line with `#+ ` instead of `# `.
- A footnote call in the body stays as printed, a number and a parenthesis after the word: `שערים 9)`. (Write the
  call even when the OCR lost the parenthesis.) A star note is `*)`.
- `---` on its own line, then the footnotes, each starting `N)` as printed. If the page's footnote block begins with
  the end of a note from the page before (no number), put those lines first, right after `---`, without a number.
  If the page has no footnotes, leave out `---`.

## 2. Translate

You write English **rows**: one row for every heading and every paragraph that **begins** on your pages, in order.
Skip the lines at the top of your first page that finish a paragraph from the page before (the previous unit
translates them). Finish the paragraph that is still open at the end of your last page, reading on into the next
unit's page (its OCR block and its image) as far as needed; if it runs on further, read `REPO\data\he_raw\STEM.txt`
and `REPO\data\pages\STEM.png` of the following pages. Do the same for footnotes: translate every footnote that begins
on your pages, finish one that continues onto the next page, and skip a footnote continuation at the top of your first
page's footnote block.

- English close to the Hebrew, plain and readable, in Frankel's voice (first person plural where he uses it). No
  hedging words, no summaries, nothing left out. Long lists of Mishnah places are translated in full.
- **Footnote calls:** where the Hebrew has a call `9)`, put the token `{STEM:9}` in the English at the same place
  (STEM is the page where the call stands, e.g. `{p152:9}`; a star note is `{p152:*}`). A call that stands on the
  next unit's page, inside the paragraph you finish, also gets its token; that footnote is translated by the unit
  that owns the page. A number in parentheses that is a page or chapter reference is not a call.
- **References:** keep Frankel's references as he gives them, in English form, with tractate names as Sefaria spells
  them: `שביעית פ"י מ"ג` → `Shevi'it 10:3`; `פסחים קט"ו.` → `Pesachim 115a`, with `:` → b; a folio with no a/b mark
  stays a bare number (`חגיגה ג'` → `Chagigah 3`); `ירושלמי פאה פ"א ה"א` → `Yerushalmi Pe'ah 1:1`; `תוספתא תרומות פ"ז` →
  `Tosefta Terumot 7`; `אבות דר"נ פ"א` → `Avot de-Rabbi Natan 1`; `ת"כ` → Sifra; `מכילתא פ' בשלח` → `Mekhilta,
  Beshallaḥ`; `ב"ק` → Bava Kamma, `ב"ב` → Bava Batra (in a reference; ר' יוחנן ב"ב is R. Yoḥanan ben Beroka). Do not
  correct his references; if one looks wrong, keep it and add a ⚠ note. You need not look references up; when you do,
  the Sefaria texts are on disk in `C:\Users\ezrab\Ezra Brandt\Claude\judaica\corpora\sefaria\` (Mishnah, Tosefta,
  Bavli, Yerushalmi, Midrash Halakhah ...; strip vowels and HTML before you search).
- **Mishnah and baraita quoted:** translate the quotation in full, in quotation marks, as Frankel gives it.
- **Bible verses quoted without a reference:** add the reference in square brackets after the quotation:
  `"he weighed, and sought out ..." [Eccl 12:9]`. Square brackets are only for the translator's additions.
- **Book titles in italics** with asterisks: *Sefer Yuḥasin*, *Seder ha-Dorot*, *Tosafot Yom Tov*, *Antiquities*,
  *Mishneh Torah*. Names of Talmud tractates and of biblical books are not in italics. Transliterated Hebrew,
  Aramaic or Greek words that Frankel discusses are in italics: `the word *mishnah*`.
- Names: Ezra; the Men of the Great Assembly; the Scribes (סופרים); Simeon the Just; Antigonus of Sokho; Yose ben
  Yo'ezer and Yose ben Yoḥanan; Joshua ben Peraḥiah; Nittai the Arbelite; Judah ben Tabbai; Simeon ben Shetaḥ;
  Shemaiah and Avtalyon; Hillel; Shammai; Beit Shammai and Beit Hillel; Akavia ben Mahalalel; Rabban Gamaliel the
  Elder; R. Ḥanina the deputy high priest; Rabban Yoḥanan ben Zakkai; Rabban Gamaliel (of Yavneh); R. Eliezer ben
  Hyrcanus (R. Eliezer); R. Joshua ben Ḥananiah (R. Joshua); R. Eleazar ben Azariah; R. Akiva; R. Ishmael; R. Tarfon;
  R. Yose the Galilean; Ben Azzai; Ben Zoma; R. Meir; R. Judah (bar Ilai); R. Yose (ben Ḥalafta); R. Simeon (bar
  Yoḥai); R. Eleazar (ben Shammua); R. Nehemiah; Rabban Simeon ben Gamaliel; R. Nathan; Rabbi = R. Judah the Prince;
  Rav; Samuel; R. Yoḥanan; Resh Lakish. Use "R." for ר' and רבי before a name, "Rabban" for רבן. Josephus (יוסף בן
  מתתיהו, יוסיפון as Frankel uses it), Philo; Pharisees, Sadducees, Boethusians, Essenes; Hasmoneans; Maimonides
  (רמב"ם, הרמב"ם); Rashi; R. Samson of Sens (הר"ש); R. Obadiah of Bertinoro (הרע"ב); Tosafot Yom Tov (תוי"ט); the
  author of *Sefer Yuḥasin*; R. Sherira Gaon and his Epistle (אגרת רב שרירא גאון); Geonim; Tannaim; Amoraim.
  Hebrew terms in plain roman letters: halakhah, aggadah, midrash, Mishnah, Tosefta, baraita, Sanhedrin, beit din
  (or "the court"), Nasi, Av Beit Din, takkanah (pl. takkanot). `הלכה למשה מסיני` / `הלממ"ס` → "a halakhah [given]
  to Moses at Sinai". `משנה ראשונה` "the first Mishnah"; `כרם ביבנה` "the Vineyard at Yavneh". Expand
  abbreviations in the English (ר"ע → R. Akiva, וכו' → etc., עיי' → see, צ"ל → read). Spelling of צ: tz in tractate
  names and common words (Bava Metzia, Beitzah, mitzvah), ẓ in names of people and places (Ẓadok, Ẓippori). One name,
  one spelling everywhere.
- Years: Frankel's dates by the creation era stay as printed with the common-era year added in square brackets:
  `שנת ג' אלפים תתכ"ח` → `the year 3828 [68 CE]` (CE = year − 3760, or − 3761 for dates in the autumn months). Years
  of the Second Temple period that he counts from another era: keep his figure and add no bracket unless sure.
- Mark an uncertain rendering, an unreadable word, or a reference that looks wrong, with ⚠1, ⚠2 … (numbered from 1 in
  **each row or footnote**) and give a note for each: `{"he": "<the Hebrew words>", "note": "<why; your best
  reading>"}`. Keep notes short and factual; no notes on things you are sure of.
- Headings: translate as headings (`Chapter One`, `The History of the Mishnah`, `R. Yoḥanan ben Beroka`).
- **Variant lists** (from printed p. 223 on): Frankel compares three versions (p. 219: the Mishnah in the Babylonian
  Talmud, in the Jerusalem Talmud, and in the books of Mishnayot). Render the sigla always the same way:
  משבמ"ש / משב"מ / משב"ם / משב"ש → "the Mishnah editions"; משב"ג → "the Mishnah in the Gemara"; משנה בבלית → "the
  Babylonian Mishnah"; ציון (the Mishnah quoted at the head of a Yerushalmi discussion) → "the citation"; keep
  ד"ר (דפוס ראשון) → "the first printed edition" ("the Mishnah of the first printed edition"). Keep the list items
  `שם מ"ב` as "Ibid. 2:" etc. Lists lettered א) ב) ג) in the body → a) b) c).

## 3. Output

Write `REPO\data\work\uNN.json` (UTF-8, `ensure_ascii=False`, indent 1):

```json
{"unit": 7, "pages": ["p052", "p053", "p054", "p055", "p056"],
 "rows": [
  {"start": "p052:12", "kind": "p",
   "en": "Rabban Yoḥanan ben Zakkai ...{p052:1} ...⚠1 ...",
   "notes": {"1": {"he": "...", "note": "..."}}},
  {"start": "p053:3", "kind": "h", "en": "R. Yoḥanan ben Beroka", "notes": {}}
 ],
 "footnotes": [
  {"page": "p052", "n": "1", "en": "See ...", "notes": {}}
 ],
 "report": "two or three sentences: pages done, kinds of OCR errors fixed, anything the editor should check"}
```

`start` is the page and the line number in input.txt where the row begins; `kind` is `h` for a heading, `p` for a
paragraph.

Then check your work with a short script: every row's ⚠n has a note n and the reverse; every `{STEM:N}` token in the
English has a call `N)` on that page in your Hebrew files (or on the next unit's page, for a paragraph you finish
there), and each call on your pages (outside a continued paragraph at the top of your first page) has a token; every
footnote `N)` of your pages appears once in `footnotes`; the number of rows equals the number of `# ` headings plus
paragraphs that begin on your pages (a paragraph begins after an empty line, or at the top of the first page when
that page starts with an empty line after `@ N`); no OCR line is lost or doubled (compare word counts per page with
the OCR). Also run `py -3.13 -I REPO\scripts\f_check_calls.py`: it reads the calls as the site builder does and
lists pages whose calls and notes differ; fix any of your pages it lists. (The builder reads `N)` as a call when it
follows a word, a quotation mark, a comma or `)` directly or after one space. Frankel's numbered lists in the body,
`— 2) לפעמים`, after a dash or a full stop, and page references `(ד' 21)`, are not read as calls; keep them as
printed.) Fix what fails. Reply with the report and the row and footnote counts only.
