import collections, math, sys
from pathlib import Path
sys.path.insert(0, sys.argv[3])
import t327_oddity_screen2 as S
T = S.T
T.mx.setup(sys.argv[1], sys.argv[4]); rows = T.zl_lines(Path(sys.argv[1]).resolve()); hdr = T.headers(Path(sys.argv[1]).resolve())
H = lambda c: -sum(v / sum(c.values()) * math.log2(v / sum(c.values())) for v in c.values())
def cond(seq):
    by = collections.defaultdict(collections.Counter)
    for a, b in zip(seq, seq[1:]): by[a][b] += 1
    return sum(sum(c.values()) / (len(seq) - 1) * H(c) for c in by.values())
def report(name, units):
    c = collections.Counter(units); n = len(units); top = [g for g, _ in c.most_common()]
    cov = lambda k: sum(c[g] for g in top[:k]) / n
    print(f"| {name} | {n} | {len(c)} | {cov(25):.2f} | {cov(50):.2f} | {cov(100):.2f} | {H(c):.2f} | {cond(units):.2f} |")
print("| Units | Tokens | Types | Top 25 cover | Top 50 | Top 100 | H (bits) | H next given prev |\n|---|---:|---:|---:|---:|---:|---:|---:|")
for lang in "AB":
    P = T.build(rows, lang, hdr); ws = [w for p in P for l in p["lines"] for w in l]
    report(f"Voynich {lang} words", ws)
    report(f"Voynich {lang} cores (first and last glyph stripped)", [w[1:-1] for w in ws])
    report(f"Voynich {lang} cores, 3+ glyph words only", [w[1:-1] for w in ws if len(w) >= 3])
L = T.pliny(Path(sys.argv[4]), range(20, 28))[:30000]
report("Pliny letters", list("".join(L))); report("Pliny letter pairs", [s[i:i + 2] for s in L for i in range(0, len(s), 2)]); report("Pliny words", L)
