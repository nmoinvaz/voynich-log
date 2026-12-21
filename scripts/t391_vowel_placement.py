"""T391: where vowel-like and consonant-like glyphs sit inside words. Sukhotin's algorithm splits each text's symbols into vowel-like
and consonant-like from adjacency alone (T016 ran it on the Voynich: o a y n e). Here the split is applied to placement.
Features per text (symbols: letters, or Voynich glyph units): A* = share of adjacent in-word pairs that cross classes over the same
share with each word's symbols shuffled (20 copies); share of vowel-like symbols at the first, interior and last positions (words of 3+);
share of words with a run of 3+ same-class symbols; entropy of the words' class templates (bits).
Panel: letter-level texts, i.e. ten Bible languages plus Latin, Italian and German under a random homophonic key onto Voynich glyph
units (substitution keeps placement); and verbose texts, the same three languages with each letter one fixed Voynich glyph group (pair
merges, as in T340), two seeds each. Voynich: ZL and IT2a, A and B.
Rule, fixed before running. Controls: Sukhotin's split matches true vowels (a e i o u y, accents stripped) for >= 85% of tokens in >= 8
of 10 natural languages; leave-one-out nearest-centroid on standardized features assigns >= 90% of panel texts to their own group.
Voynich: "letter-like placement" if all four cells sit nearer the letter-level centroid; "verbose-like" if all four nearer the verbose
centroid; otherwise undecided.
Usage: t391_vowel_placement.py REPO BIBLES WORK DL OUT.md"""
import collections, math, random, statistics, sys, unicodedata
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t227_228 import bible_u  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
from t350_chunk_premise import bpe, segment  # noqa: E402

NATURAL = ["Latin", "Italian", "German", "French", "Spanish", "Czech", "Polish", "Hungarian", "Finnish", "Turkish"]
CODED, NW, NSH, SEED = ["Latin", "Italian", "German"], 40000, 20, 391
FILES = {"ZL": "voynich_20261028/data/ZL3b-n.txt", "IT": "voynich_20261028/data/IT2a-n.txt"}
TRUEV = set("aeiouy")
FEATS = ["A*", "V first", "V interior", "V last", "3-runs", "template H"]


def sukhotin(words):
    m = collections.defaultdict(collections.Counter)
    for w in words:
        for a, b in zip(w, w[1:]):
            if a != b: m[a][b] += 1; m[b][a] += 1
    tot = collections.Counter(s for w in words for s in w); n = sum(tot.values())
    syms = [s for s, v in tot.items() if v / n >= .002]; rows = {s: sum(m[s][t] for t in syms) for s in syms}; V = []
    while True:
        cand = [s for s in syms if s not in V and rows[s] > 0]
        if not cand: return set(V)
        v = max(cand, key=lambda s: rows[s]); V.append(v)
        for s in syms:
            if s not in V: rows[s] -= 2 * m[s][v]


def letters(lang, bib):
    out = []
    for w in bible_u(bib, lang)[:NW]:
        s = "".join(c for c in unicodedata.normalize("NFD", w.lower()) if "a" <= c <= "z")
        if s: out.append(tuple(s))
    return out


def features(words, V, rnd):
    cls = [[s in V for s in w] for w in words]
    cross = sum(a != b for c in cls for a, b in zip(c, c[1:])); pairs = sum(len(c) - 1 for c in cls if len(c) > 1)
    sh = []
    for _ in range(NSH):
        x = sum(a != b for c in cls for d in [rnd.sample(c, len(c))] for a, b in zip(d, d[1:])); sh.append(x)
    f, i, l, n3, ni = 0, 0, 0, 0, 0
    for c in cls:
        if len(c) >= 3: f += c[0]; l += c[-1]; i += sum(c[1:-1]); ni += len(c) - 2; n3 += 1
    runs = sum(any(c[k] == c[k + 1] == c[k + 2] for k in range(len(c) - 2)) for c in cls) / len(cls)
    tp = collections.Counter("".join("V" if x else "C" for x in c) for c in cls); n = sum(tp.values())
    H = -sum(v / n * math.log2(v / n) for v in tp.values())
    return [cross / statistics.mean(sh), f / n3, i / ni, l / n3, runs, H]


def homophonic(words, units, rnd):
    lc = collections.Counter(c for w in words for c in w); al = [c for c, _ in lc.most_common()]; u = units[:]; rnd.shuffle(u)
    g = {c: [u[k % len(u)]] for k, c in enumerate(al)}
    for k, x in enumerate(u[len(al):]): g[al[k]].append(x)
    return [tuple(rnd.choice(g[c]) for c in w) for w in words]


def verbose(words, vw, seed):
    r = random.Random(seed); mg = bpe(vw, 100); segs = [segment(w, mg) for w in vw]
    gc = collections.Counter(c for s in segs for c in s); lc = collections.Counter(c for w in words for c in w)
    groups = [x for x, _ in gc.most_common()]; al = [c for c, _ in lc.most_common()]
    for k in range(0, len(groups), 3): band = groups[k:k + 3]; r.shuffle(band); groups[k:k + 3] = band
    key = {c: groups[k] for k, c in enumerate(al)}
    return [tuple(x for c in w for x in (key[c] if isinstance(key[c], tuple) else (key[c],))) for w in words]


def z(rows):
    cols = list(zip(*rows)); mu = [statistics.mean(c) for c in cols]; sd = [statistics.pstdev(c) or 1 for c in cols]
    return lambda v: [(a - m) / s for a, m, s in zip(v, mu, sd)]


def nearest(v, groups, zf):
    d = {}
    for g, rows in groups.items():
        cen = [statistics.mean(c) for c in zip(*[zf(r) for r in rows])]; d[g] = math.dist(zf(v), cen)
    return min(d, key=d.get), d


if __name__ == "__main__":
    repo, bib, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[5]); rnd = random.Random(SEED)
    vy = {(k, lg): [tuple(w) for l in lines(repo / f) if l[0] == lg for w in l[2]] for k, f in FILES.items() for lg in "AB"}
    vw = [w for (k, _), ws in vy.items() if k == "ZL" for w in ws]; units = [g for g, _ in collections.Counter(g for w in vw for g in w).most_common(28)]
    nat = {lg: letters(lg, bib) for lg in NATURAL}; panel, acc = {}, {}
    for lg, ws in nat.items():
        V = sukhotin(ws); n = sum(map(len, ws)); acc[lg] = (sum((s in V) == (s in TRUEV) for w in ws for s in w) / n, "".join(sorted(V)))
        panel[f"{lg}"] = ("letter", features(ws, V, rnd))
    for lg in CODED:
        hw = homophonic(nat[lg], units, rnd); panel[f"{lg} homophonic"] = ("letter", features(hw, sukhotin(hw), rnd))
        for s in (1, 2):
            bw = verbose(nat[lg], vw, s); panel[f"{lg} verbose {s}"] = ("verbose", features(bw, sukhotin(bw), rnd))
    zf = z([v for _, v in panel.values()]); groups = collections.defaultdict(list)
    for g, v in panel.values(): groups[g].append(v)
    loo = 0
    for name, (g, v) in panel.items():
        rest = collections.defaultdict(list)
        for n2, (g2, v2) in panel.items():
            if n2 != name: rest[g2].append(v2)
        loo += nearest(v, rest, zf)[0] == g
    suk_ok = sum(a >= .85 for a, _ in acc.values()) >= 8; loo_ok = loo / len(panel) >= .9; ok = suk_ok and loo_ok
    md = ["## T391: vowel-like and consonant-like placement inside words\n", "### Sukhotin calibration on natural languages\n",
          "| Language | Vowels found | Token agreement with a e i o u y |", "|---|---|---:|"]
    md += [f"| {lg} | {v} | {a:.0%} |" for lg, (a, v) in acc.items()]
    md += [f"\nSukhotin control: {'pass' if suk_ok else 'FAIL'}; leave-one-out panel classification {loo}/{len(panel)}: {'pass' if loo_ok else 'FAIL'}.\n",
           "### Features\n", "| Text | Group | Vowel-like symbols | " + " | ".join(FEATS) + " | Nearest |", "|---|---|---|" + "---:|" * len(FEATS) + "---|"]
    for name, (g, v) in panel.items(): md.append(f"| {name} | {g} | | " + " | ".join(f"{x:.3f}" for x in v) + " | |")
    calls = {}
    for (k, lg), ws in vy.items():
        V = sukhotin(ws); v = features(ws, V, rnd); near, d = nearest(v, groups, zf); calls[(k, lg)] = near
        md.append(f"| Voynich {k} {lg} | ? | {' '.join(sorted(V))} | " + " | ".join(f"{x:.3f}" for x in v) + f" | {near} ({d['letter']:.2f} vs {d['verbose']:.2f}) |")
    if not ok: verdict = "control-failed"
    else: verdict = "letter-like placement" if all(c == "letter" for c in calls.values()) else "verbose-like" if all(c == "verbose" for c in calls.values()) else "undecided"
    md.append(f"\nVerdict: {verdict}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
