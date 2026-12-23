"""T1023: count the languages T394 part 2 uses (F413 says 78; t394.md does not print it).
Usage: t1023_count_langs.py REPO BIBLES WORK DL OUT.txt"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t394_vowels_fixed as t  # noqa: E402

bib = Path(sys.argv[2])
n = 0
for f in sorted(bib.glob("*.xml")):
    if f.stem.endswith("-tok") or f.stem in t.SKIP: continue
    ws = [w for w in (t.norm(x) for x in t.bible_u(bib, f.stem)) if w]
    n += len(ws) >= 2 * t.HALF and bool(t.alphabetic(ws))
Path(sys.argv[5]).write_text(f"{n}\n"); print(n)
