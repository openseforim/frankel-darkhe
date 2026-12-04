"""List checked Hebrew pages whose footnote calls (as build_site reads them) do not match their numbered notes."""
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(__file__).resolve().parents[1]
src = (ROOT / "scripts" / "build_site.py").read_text(encoding="utf-8")
call = re.compile(re.search(r'call = re.compile\(r"(.*)"\)', src).group(1))
bad = 0
for f in sorted((ROOT / "data" / "he").glob("p*.txt")):
    L = [l.strip() for l in f.read_text(encoding="utf-8").splitlines()]
    k = L.index("---") if "---" in L else len(L)
    calls = [m.group(1) for l in L[:k] for m in call.finditer(l)]
    notes = [m.group(1) for l in L[k + 1:] for m in [re.match(r"^(\d+)\)", l)] if m]
    if sorted(calls) != sorted(notes) or len(set(calls)) != len(calls):
        bad += 1
        print(f.stem, "calls", calls, "notes", notes)
print(f"{bad} pages with a mismatch")
