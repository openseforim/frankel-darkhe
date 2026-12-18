"""Sentence alignment of a part: the reader can show each paragraph row as sentence pairs, the Hebrew beside the
English that translates it. The code is in the build kit (openseforim/kit, module oskit.seg: its first lines
describe the commands, the file data/seg/part-NN.align.txt and the settings).

  py -3.13 -I scripts/seg_align.py dump NN | check NN | apply NN | refjobs NN | refapply NN

This reader: a spaced em dash also ends a piece (Frankel strings clauses with " — ").
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).parent))
import build_site as B  # noqa: E402
from oskit import seg  # noqa: E402


class Align(seg.Aligner):
    DASH = "all"


A = Align(ROOT, B)

if __name__ == "__main__":
    A.cli()
