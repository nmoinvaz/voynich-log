"""T226: which language's word sequence fits the Voynich stems best? Solver log-likelihood gain over shuffled ciphers.
Usage: t226_langs.py REPO BIBLES WORK DL"""
import random, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from scorecard import structure  # noqa: E402
from t215_217_218 import Model4  # noqa: E402
from t221_solver2 import full_bible  # noqa: E402
from t223_solver3 import KN, anneal, pliny, lm_lines  # noqa: E402
from t153_odd import dioscorides  # noqa: E402

def norm(ws): return [w.replace("j", "i").replace("v", "u") for w in ws]

def page_lines(T, f):
    return [[[f(w) for w in ln] for para in pg for ln in para] for pg in T]

def shuffled(pages, seed):
    rnd = random.Random(seed); out = []
    for pg in pages:
        flat = [w for ln in pg for w in ln]; rnd.shuffle(flat); it = iter(flat); out += [[next(it) for _ in ln] for ln in pg]
    return out

def flat(pages): return [ln for pg in pages for ln in pg]

def score(lines, lm, seed=1):
    _, _, ll = anneal(lines, lm, proposals=200000, seed=seed); nb = sum(max(0, len(l) - 1) for l in lines)
    return ll / nb

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); bib, dl = Path(sys.argv[2]), Path(sys.argv[4]); V = {L: structure(L) for L in "AB"}
    n = sum(len(ln) for pg in V["B"] for para in pg for ln in para)
    lat = norm(full_bible(bib)); ita = norm(full_bible(bib, "Italian")); ger = full_bible(bib, "German")
    pl_test = pliny(dl, set(range(20, 28)))[:n]; pl_lm = pliny(dl, set(range(1, 20)) | set(range(28, 38)))
    dio = [w for c in dioscorides(dl) for w in c]
    LMS = {"Latin Bible": KN(lm_lines(lat)), "Latin Pliny": KN(lm_lines(pl_lm)), "Italian Bible": KN(lm_lines(ita[:195000] + ita[200000 + n + 5000:])),
           "German Bible": KN(lm_lines(ger)), "Greek Dioscorides": KN(lm_lines(dio))}
    stem = lambda w: w[1:] if len(w) > 1 else w; core = lambda w: (w[1:-1] if len(w) > 2 else ("-",))
    M = Model4(V["B"], pl_test, 1); r = random.Random(11); c = Counter(M.pt); ks = list(c)
    ciphers = {"Control: model 4 coding Pliny 20-27": page_lines(M.generate(3, 27), stem),
               "Control: model 4 coding Italian Bible": page_lines(Model4(V["B"], ita[200000:200000 + n], 1).generate(3, 27), stem),
               "Control: no-plaintext twin": page_lines(M.generate(3, 27, seq=r.choices(ks, [c[k] for k in ks], k=M.n)), stem),
               "Voynich B stems": page_lines(V["B"], stem), "Voynich B cores": page_lines(V["B"], core), "Voynich A stems": page_lines(V["A"], stem)}
    names = list(LMS)
    print("## T226: solver fit gain (log likelihood per bigram, real minus shuffled) by language model\n")
    print("| Cipher | " + " | ".join(names) + " | Best | Null spread (max) |\n|---|" + "---:|" * (len(names) + 2))
    for cname, pages in ciphers.items():
        real = flat(pages); gains, spread = {}, 0
        for ln, lm in LMS.items():
            s = score(real, lm); nulls = [score(shuffled(pages, k), lm) for k in (1, 2)]
            gains[ln] = s - sum(nulls) / 2; spread = max(spread, abs(nulls[0] - nulls[1]))
        best = max(gains, key=gains.get)
        print(f"| {cname} | " + " | ".join(f"{gains[k]:+.3f}" for k in names) + f" | {best} | {spread:.3f} |", flush=True)
    print()
