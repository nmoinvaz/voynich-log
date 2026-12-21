"""Exploratory check, chosen after reading T001: can a decodable homophone habit lift a language over T001's repeat bar?
Each plaintext unit has k spellings. If the unit was written within the last W units, the scribe repeats that spelling with
probability p, else picks one at random. p = 0 is the case T001 covers.
Usage: x1_repeat_recency.py REPO BIBLES SCRIPTS"""
import random, sys
from pathlib import Path
repo, bib, scripts = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
sys.argv = [sys.argv[0], repo, str(bib)]
sys.path.insert(0, scripts)
import repeat_screen as rs  # noqa: E402


def respell(units, k, p, W, seed=1):
    r = random.Random(seed); last = {}; out = []
    for t, u in enumerate(units):
        h = last.get(u)
        s = h[1] if h and t - h[0] <= W and r.random() < p else r.randrange(k)
        last[u] = (t, s); out.append((u, s))
    return out


print("Bar: lag1 >= 1.06 and lag2 >= 1.17\n\n| language | scheme | k | p | W | lag1 | lag2 | passes |\n|---|---|---:|---:|---:|---:|---:|---|")
for lang in ("Latin", "Italian", "German"):
    S = rs.schemes(rs.bible_words(bib / f"{lang}.xml"))
    for name in ("word", "letter", "chunk 2"):
        for k, p, W in ((1, 0, 0), (4, 0, 0), (4, .9, 5), (4, .9, 20), (8, .95, 10), (16, .95, 10)):
            a, b = rs.ratios(respell(S[name], k, p, W))
            print(f"| {lang} | {name} | {k} | {p} | {W} | {a:.2f} | {b:.2f} | {'yes' if a >= 1.06 and b >= 1.17 else 'no'} |", flush=True)
