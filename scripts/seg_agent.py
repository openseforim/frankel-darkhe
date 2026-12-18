"""The commands check, refjobs and refapply of the sentence alignment; they are in scripts/seg_align.py now (the
build kit, oskit.seg). This file keeps the old command line: py -3.13 -I scripts/seg_agent.py check NN"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from seg_align import A  # noqa: E402

if __name__ == "__main__":
    A.cli()
