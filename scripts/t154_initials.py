"""T154: are paragraph-initial tall glyphs decorated initials on ordinary words?
Usage: t154_initials.py REPO BIBLES WORK DL"""
import random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t127_129_092 import fisher_greater  # noqa: E402
from t153_odd import dioscorides  # noqa: E402
from anomaly_map import headers  # noqa: E402

GAL = ("p", "f", "t", "k")
T = {"drop it": lambda w: w[1:],
     "p,f to t,k": lambda w: ({"p": "t", "f": "k"}.get(w[0], w[0]),) + w[1:],
     "p,f to k,t": lambda w: ({"p": "k", "f": "t"}.get(w[0], w[0]),) + w[1:]}

def attested(units, rest):
    return sum(u in rest for u in units), len(units)

def show(name, units, rest, base):
    a, n = attested(units, rest)
    print(f"| {name} | {n:,} | {a / n:.1%} | {base:.1%} |")
    return a, n

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); H = headers(repo)
    rows = [r for r in zl_lines(repo) if r[0] in ("A", "B")]
    print("## 1. Control: Latin with a decorated initial\n")
    ws = [tuple(w) for w in vx.bible("Latin")[:60000]]
    paras = [ws[i:i + 40] for i in range(0, len(ws), 40)]
    other = Counter(w for p in paras for w in p[1:]); base = sum(other[w] > 1 for p in paras for w in p[1:]) / sum(len(p) - 1 for p in paras)
    dec = [("#",) + p[0] for p in paras]  # an added flourish glyph
    print("| Case | Words | Underlying word found elsewhere | Ordinary words found elsewhere |\n|---|---:|---:|---:|")
    ca, cn = show("Latin title words, flourish dropped", [w[1:] for w in dec], other, base)
    ma, mn = show("Latin mid-text words, first letter dropped", [w[1:] for p in paras for w in p[1:] if len(w) > 1], other, base)
    pc = fisher_greater(ca, cn - ca, ma, mn - ma)
    print(f"\nControl {'passes' if pc < .01 and ca / cn > base - .10 else 'FAILS'} (p {pc:.2g}).\n")

    for L in ("A", "B"):
        R = [r for r in rows if r[0] == L]
        title, mid, pages = [], [], defaultdict(list)
        for _, pg, words, st, _ in R:
            g = [tuple(w) for w in words]; pages[pg] += g
            if st: title.append((pg, g[0]))
            mid += g[1:]
        rest = Counter(mid); base = sum(rest[w] > 1 for w in mid) / len(mid)
        print(f"## 2{'ab'[L == 'B']}. Voynich {L}: {len(title)} paragraphs\n")
        print("| Case | Words | Underlying word found elsewhere | Ordinary words found elsewhere |\n|---|---:|---:|---:|")
        for gl in (("p", "f"), ("t", "k")):
            tw = [w for _, w in title if w[0] in gl and len(w) > 1]
            mw = [w for w in mid if w[0] in gl and len(w) > 1]
            for tn, fn in T.items():
                if gl == ("t", "k") and tn != "drop it": continue
                a, n = show(f"title words opening {'/'.join(gl)}, {tn}", [fn(w) for w in tw], rest, base)
                b, m = show(f"mid-line words opening {'/'.join(gl)}, {tn}", [fn(w) for w in mw], rest, base)
                if n and m: print(f"| (title vs mid-line, one-sided p) | | {fisher_greater(a, n - a, b, m - b):.2g} | |")
        print()
        if L == "A":
            herb = [(pg, w) for pg, w in title if H.get(pg, {}).get("I") == "H"]
            firsts = {}
            for pg, w in herb: firsts.setdefault(pg, w)
            print("## 3. Does the herbal page's first word come back on its page, like a plant's name?\n")
            print("| Text | Pages | Title word recurs on its page | after dropping the tall glyph | after p,f to t,k |\n|---|---:|---:|---:|---:|")
            def rec(fn):
                k = 0
                for pg, w in firsts.items():
                    u = fn(w); body = pages[pg][1:]
                    k += any(fn(x) == u for x in body if x[0] in GAL) or u in body
                return k / len(firsts)
            print(f"| Voynich herbal A | {len(firsts)} | {rec(lambda w: w):.1%} | {rec(T['drop it']):.1%} | {rec(T['p,f to t,k']):.1%} |")
            ch = dioscorides(Path(sys.argv[4]))
            print(f"| Dioscorides (control) | {len(ch)} | {sum(c[0] in c[1:] for c in ch) / len(ch):.1%} | | |\n")

    print("## 4. Tall p and f across a paragraph (share of words containing p or f)\n")
    print("| Language | First word | Rest of first line | Later lines |\n|---|---:|---:|---:|")
    for L in ("A", "B"):
        fw, fl, lt = [], [], []
        for lang, _, words, st, _ in rows:
            if lang != L: continue
            has = [any(x in ("p", "f") for x in w) for w in words]
            if st: fw.append(has[0]); fl += has[1:]
            else: lt += has
        print(f"| {L} | {sum(fw) / len(fw):.1%} | {sum(fl) / len(fl):.1%} | {sum(lt) / len(lt):.1%} |")
