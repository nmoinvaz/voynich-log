"""T471, exploratory, after the control failed: why does the planted text miss its own rule? No language is scored.
Usage: t471_diag.py REPO BIBLES SCRIPTS DL OUTDIR"""
import json, statistics, sys
from collections import Counter
from pathlib import Path
here = Path(sys.argv[3]); sys.argv += ["diag"]; sys.path.insert(0, str(here))
import t471_repeat_habit as t  # noqa: E402

c = json.load(open(t.out / "control.json")); vy = t.rs.voynich_by_language()
A, B = c["voynich"]["A"][0], c["voynich"]["B"][0]
model = t.profile(t.respell(t.rs.schemes(t.rs.bible_words(t.bib / "Latin.xml"))["chunk 2"], *t.PLANT))[0]
reps = c["bible"]
mean = [statistics.mean(r["b"][0][i] for r in reps) for i in range(10)]
sd = [statistics.pstdev(r["b"][0][i] for r in reps) for i in range(10)]


def expected(words):
    """Mean same-word pairs expected per lag under the page shuffle."""
    e = 0
    for i in range(0, len(words) - 299, 300):
        n = Counter(words[i:i + 300]).values()
        e += sum(v * (v - 1) for v in n) / (300 * 299) * 295
    return e


print("| lag | Voynich A | Voynich B | A/B - 1 | planted model | planted B mean | planted B sd / mean |\n|---:|---:|---:|---:|---:|---:|---:|")
for i in range(10):
    print(f"| {i + 1} | {A[i]:.2f} | {B[i]:.2f} | {A[i] / B[i] - 1:+.2f} | {model[i]:.2f} | {mean[i]:.2f} | {sd[i] / mean[i]:.2f} |")
w = t.rs.bible_words(t.bib / "Latin.xml")[100000:]
g = [x for word in w for x in t.rs.graphemes(word)]
p = t.respell(["".join(g[j:j + 2]) for j in range(0, len(g) - 1, 2)][:len(vy["B"])], *t.PLANT, seed=100)
print(f"\nExpected same-word pairs per lag: Voynich A {expected(vy['A']):.0f}, Voynich B {expected(vy['B']):.0f}, planted B {expected(p):.0f}")
print(f"Voynich A within 15% of Voynich B: {sum(abs(a / b - 1) <= .15 for a, b in zip(A, B))} of 10 lags; "
      f"types per 10k differ {c['voynich']['A'][1] / c['voynich']['B'][1] - 1:+.0%}")
