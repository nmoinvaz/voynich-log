"""Is the text a coordinate list? Three simple tests, fixed before any result was seen (2026-12-17).
Only word identity and order are used, so no glyph value is assumed.

T1 rhythm   same-word rate at lag k (2..10) divided by the rate expected after shuffling the page.
            Coordinate-like: some lag has ratio >= 2 and >= 1.5x both neighboring lags.
T2 numbers  in 12,000 tokens, how many types occur >= 5 times and what share of tokens they cover.
            Coordinate-like: closer to the gazetteer than to Latin prose on both numbers.
T3 drift    shared-vocabulary (Jaccard) between lines 1 apart vs 6+ apart on the same page.
            Coordinate-like: ratio closer to the gazetteer than to Latin prose.
The gazetteer control must pass all three and Latin prose must fail them, or the test is void.
"""
import random
import sys
from collections import Counter

sys.path.insert(0, sys.argv[2])
import fold

N = 12000
ROMAN = [(100, "c"), (90, "xc"), (50, "l"), (40, "xl"), (10, "x"), (9, "ix"), (5, "u"), (4, "iu"), (1, "i")]


def roman(n):
    s = ""
    for v, r in ROMAN:
        while n >= v:
            s += r; n -= v
    return s or "nulla"


def gazetteer(seed=3, entries=3000, per_line=9, lines_per_page=12):
    rng = random.Random(seed)
    names = sorted({"".join(w) for p in fold.latin() for l in p for w in l if len(w) >= 5})
    lat, lon, toks = 40.0, 20.0, []
    for _ in range(entries):
        lat = min(65, max(10, lat + rng.gauss(0, 1.5))); lon = min(180, max(0, lon + rng.gauss(0, 2.0)))
        toks.append(rng.choice(names))
        for v in (lat, lon):
            twelfths = round(v * 12); d, f = divmod(twelfths, 12)
            toks.append(roman(d))
            if f:
                toks.append(f"f{f}")
    lines = [toks[i:i + per_line] for i in range(0, len(toks), per_line)]
    return [lines[i:i + lines_per_page] for i in range(0, len(lines), lines_per_page)]


def as_words(pages):
    out = []
    for page in pages:
        out.append([[("".join(w) if isinstance(w, list) else w) for w in line if w] for line in page])
    return out


def rhythm(pages, lags=range(1, 11)):
    obs, exp = Counter(), Counter()
    for page in pages:
        s = [w for line in page for w in line]; n = len(s)
        if n < 12:
            continue
        c = Counter(s); p_same = sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
        for k in lags:
            obs[k] += sum(s[i] == s[i + k] for i in range(n - k)); exp[k] += p_same * (n - k)
    return {k: obs[k] / exp[k] for k in lags}


def numbers(pages):
    s = [w for page in pages for line in page for w in line][:N]
    c = Counter(s); freq = [w for w, v in c.items() if v >= 5]
    return len(s), len(freq), sum(c[w] for w in freq) / len(s)


def drift(pages):
    near, far = [], []
    for page in pages:
        sets = [set(line) for line in page if line]
        for i in range(len(sets)):
            for j in range(i + 1, len(sets)):
                u = sets[i] | sets[j]
                if not u:
                    continue
                jac = len(sets[i] & sets[j]) / len(u)
                (near if j - i == 1 else far if j - i >= 6 else []).append(jac)
    return sum(near) / len(near) / (sum(far) / len(far))


if __name__ == "__main__":
    texts = {"Voynich (ZL paragraphs)": as_words(fold.voynich()),
             "Latin prose/verse (Macer)": as_words(fold.latin()),
             "Gazetteer control": gazetteer()}
    print("T1 rhythm: same-word rate at each lag / shuffled-page rate")
    print("| Text | " + " | ".join(f"lag {k}" for k in range(1, 11)) + " | Peak? |")
    print("|---|" + "---:|" * 10 + "---|")
    res = {}
    for name, pages in texts.items():
        r = rhythm(pages)
        peaks = [k for k in range(2, 10) if r[k] >= 2 and r[k] >= 1.5 * r[k - 1] and r[k] >= 1.5 * r[k + 1]]
        res[name] = dict(t1=bool(peaks))
        print(f"| {name} | " + " | ".join(f"{r[k]:.2f}" for k in range(1, 11)) + f" | {'lag ' + ','.join(map(str, peaks)) if peaks else 'no'} |")
    print("\nT2 numbers and T3 drift")
    print("| Text | Tokens | Types seen >= 5 times | Share of tokens they cover | Line overlap, 1 apart vs 6+ apart |")
    print("|---|---:|---:|---:|---:|")
    for name, pages in texts.items():
        n, k, share = numbers(pages); d = drift(pages)
        res[name].update(types=k, share=share, drift=d)
        print(f"| {name} | {n:,} | {k} | {share:.1%} | {d:.2f}x |")
    v, l, g = (res[k] for k in texts)
    closer = lambda key: abs(v[key] - g[key]) < abs(v[key] - l[key])
    print("\nControl check: gazetteer T1", g["t1"], "| Latin T1", l["t1"])
    print("Voynich coordinate-like? T1", v["t1"], "| T2", closer("types") and closer("share"), "| T3", closer("drift"))
