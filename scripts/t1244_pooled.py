"""T1244: pooled match count over T830's units, with no split by kind. Usage: t1244_pooled.py REPO"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t830_turnkind as t830

for reading, corpus in t830.load(sys.argv[1]).items():
    matches = t830.unit_arrays(corpus)[1]
    print(f"{reading}: units {len(matches)} matches {sum(matches)}")
