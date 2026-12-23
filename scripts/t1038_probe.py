"""T1038: time one natural-language step and one verbose step of T391 without printing any result.
Usage: t1038_probe.py REPO BIBLES WORK DL OUT.md"""
import random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))

t0 = time.time()
import t391_vowel_placement as T  # noqa: E402

t1 = time.time(); ws = T.letters("Latin", Path(sys.argv[2])); T.features(ws, T.sukhotin(ws), random.Random(T.SEED))
t2 = time.time()
vw = [w for l in T.lines(Path(sys.argv[1]) / T.FILES["ZL"]) for w in l[2]]
bw = T.verbose(ws, vw, 1); T.features(bw, T.sukhotin(bw), random.Random(T.SEED))
t3 = time.time()
print(f"import {t1 - t0:.1f}s, one natural language {t2 - t1:.1f}s, one verbose text {t3 - t2:.1f}s")
