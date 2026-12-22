"""T926 mutation check: make T705's strata follow set order and confirm the probe digests change across hash seeds.
Usage: PYTHONHASHSEED=N python3 -B t926_mutant.py REPO BIBLES SCRIPTS DL OUT
"""
import hashlib
import sys
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(sys.argv[3]).resolve()))
DL = Path(sys.argv[4]).resolve()
args = sys.argv[:]
sys.argv = args[:6]
import t705_break as b  # noqa: E402

real = b.strata


def set_order(rows):
    by = real(rows)
    return {k: by[k] for k in set(by)}


b.strata = set_order
paras = b.paragraphs(DL / "ivtff/ZL3b-n.txt")
by = b.strata(b.breaks(paras))
rng = Random(b.SEED)
print("mutant null", hashlib.sha256(repr(b.null_of(by, rng)).encode()).hexdigest()[:16])
