# Zacharias Frankel, *Darkhe ha-Mishnah*: Hebrew and English

Zacharias Frankel (1801–1875), first head of the Jewish Theological Seminary at Breslau, published *Darkhe ha-Mishnah*
(Leipzig 1859; Latin title *Hodegetica in Mischnam*), the first critical history of the Mishnah and its sages. Its
historical account of the Oral Law set off one of the great controversies of nineteenth-century Judaism. It has never
been translated into English. This repository holds a Hebrew text checked against the scan, an English translation
paragraph by paragraph, and the scripts that build the reader.

<!-- top block: made by openseforim-kit/scripts/readme_top_block.py; edit work.json, not these lines -->
**[Read it at openseforim.org/frankel-darkhe](https://openseforim.org/frankel-darkhe/)**

- **Status:** Complete · 41 parts
- **Cite:** Zacharias Frankel, *Darkhe ha-Mishnah*, Hebrew text with English translation, ed. Ezra Brand. Open Seforim, <https://openseforim.org/frankel-darkhe/>. DOI: [10.5281/zenodo.24559624](https://doi.org/10.5281/zenodo.24559624)
- **Found a mistake?** [Open an issue](https://github.com/openseforim/frankel-darkhe/issues) on this repository.
<!-- end of top block -->

## Status

| Part | Pages | Status |
|---|---|---|
| 1. The author's preface | VII–X (files p018–p021) | 24-Nov-2026. Hebrew checked against the scan line by line; 12 rows translated; 1 uncertain rendering. |
| 2–18 | pp. 1–164 (files p022–p185): Chapters One and Two, the early sages, the first to fourth generations to the opening of R. Yose | 04-Dec-2026. Hebrew checked against the scan; translated by 33 subagents in 5-page units (`scripts/BRIEF.md`, `data/work/uNN.json`), assembled by `scripts/f_assemble.py`; uncertain readings and doubtful references marked ⚠ |
| 19–29 | pp. 164–235 (files p185–p256): R. Yose to R. Simeon ben Menasya, Rabbi; Chapter Three (the redactors of the Mishnah); the versions of the Mishnah and the variants in Berakhot, Peah and Demai | 05-Dec-2026. Hebrew checked against the scan; translated by 14 subagents (units 34–47), the same method as parts 2–18; sentence pairs; source citations as Sefaria links |
| 30–36 | pp. 235–303 (files p256–p325): the variants in Kilayim to Bikkurim; the order of the Orders and the tractates; Chapter Four (the rules of the Mishnah, Rules 1–45) | 06-Dec-2026. Translated by 15 subagents (units 48–62), the same method; additions to the brief in `data/work/brief-addendum-48-69.md`; one form for the list items and sigla of the variant lists (`data/work/normalize_48_69.py`); sentence pairs |
| 37–41 | pp. 304–343 (files p325–p364): Chapter Five (the Tosefta, the halakhic midrashim, the Targums, the Septuagint, Josephus, the commentaries on the Mishnah from Rav Hai Gaon to R. Obadiah of Bertinoro); the additions and the table of errata | 06-Dec-2026. Translated by 7 subagents (units 63–69); sentence pairs |

The translation is complete: the preface and all 343 pages, in 41 parts (69 units). Not included: the supplement *Tosafot u-mafteaḥ* (Leipzig 1867).

## Sources

- **Base text:** the first edition, Leipzig 1859, Harvard copy at HathiTrust
  ([hvd.hwmg1g](https://babel.hathitrust.org/cgi/pt?id=hvd.hwmg1g), public domain). Page files `pNNN` are the pages of the HathiTrust PDF (375 pages; printed page = file number − 21). The viewer has 382 scans, so its seq is not a fixed offset: checked 04-Dec-2026, seq = file − 1 up to p. 5 and file + 3 for pp. 51–154; elsewhere the scan link opens the book (`SEQ_RANGES` in `scripts/config.py`). The supplement, *Tosafot u-mafteaḥ* (Leipzig 1867), is not included yet.
- **Translations that exist:** none in English; studies only (for example D. Mackler, *Jewish Studies Quarterly* 28, 2021).

## Method

- **OCR:** [Kraken](https://kraken.re/) with the PP-OCRv6 medium model, line by line, on Kaggle GPUs (24-Nov-2026),
  1-bit pages at half size. Raw output for the whole book: `data/he_raw/` (not checked). The front matter came out
  empty and is still to be done.
- **Checking:** every line compared with the scan by eye; spelling and abbreviations as printed, except where the print
  confuses look-alike letters (ה and ח, ס and מ), which Frankel himself warns of in the preface: there the word is
  given in its intended form.
- **English:** close to the Hebrew; the rhymed prose of the preface is rendered for sense, with biblical phrases
  identified in [gray brackets]. The translation is by Claude (Anthropic), directed and reviewed by Ezra Brand.

## Pipeline for a new part

1. `py -3.13 -I scripts/f_units.py` (once): units of 5 pages in `data/work/`.
2. One subagent per unit with `scripts/BRIEF.md`: `data/he/pNNN.txt` and `data/work/uNN.json`.
3. Add the part to `PARTS` in `scripts/config.py` (a page `pNNN-1` / `pNNN+1` ends or begins the part at the page's
   first heading); `py -3.13 -I scripts/f_assemble.py N`; `py -3.13 -I scripts/f_check_calls.py`.
4. Sentence pairs: `py -3.13 -I scripts/seg_align.py dump N`, then one subagent per part with
   `data/seg/AGENT_BRIEF.md` (align, check, apply, refine). Pieces are cut at full stops and spaced em dashes.
   Any later change to a row's text drops its pairs until the row is aligned again (the build says so).
5. `py -3.13 -I scripts/make_scans.py pNNN ...`, `py -3.13 -I scripts/build_site.py`, commit, push, then
   `py -3.13 build.py --only frankel-darkhe` in `openseforim-site`.

## Files

- `data/he/pNNN.txt`: checked Hebrew, one file per page (`@ N` printed page; `#` heading; blank line = paragraph break;
  `---` then the page's notes).
- `data/en/part-NN.en.txt`, `part-NN.fn.en.txt`, `part-NN.notes.json`: English rows, notes, uncertain renderings.
- `scripts/config.py`: the work's settings; `scripts/build_site.py` builds `docs/`; `scripts/make_scans.py` makes the
  page images for the scan panel.

## Licence

Text and translation: [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/). The Hebrew original is in the
public domain.

## For developers

The pages are built by GitHub Actions on every push and once a day (`.github/workflows/build.yml`, with the shared
build kit [openseforim/kit](https://github.com/openseforim/kit)); `docs/*.html` and `docs/work.json` are not
committed. To preview locally: `py -3.13 scripts/build_site.py` (needs the kit:
`py -3.13 -m pip install -e ../openseforim-kit`).
