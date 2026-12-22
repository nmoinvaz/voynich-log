"""T458: Parisel's four signatures (arXiv 2604.19762 v2) rewritten from his published code. Plan: results/t458/plan.md.
Usage: t458_signatures.py REPO BIBLES WORK DL OUTDIR"""
import ast, json, math, random, re, sys
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t458_selfcite as SELF  # noqa: E402

BRIDGE = ["o", "a"]
GRAPHEMES = BRIDGE + "q d s t k p f c ch sh ck cth cph ok ot ol or k2 t2 p2 f2 d2 s2 ch2 sh2 ckh cth2 cfh".split() + (
    "dy dl dm ds dar dal iin in ir iir iiir al am an ar ain aiin ey ed es edy eey eedy ly ry ny my ldy").split()
ORDER = sorted(set(GRAPHEMES), key=lambda g: (-len(g), g))
TOKEN = re.compile("|".join(map(re.escape, ORDER)) + "|.")
B_LEAVES = {26, 31, 33, 34, 39, 40, 41, 43, 46, 48, 50, 55, 66, 94, 95} | set(range(75, 85)) | set(range(103, 109)) | set(range(111, 117))
B_ONE_SIDE = {"57r", "85r", "86v"}
A_LEAVES = set(range(1, 12)) | set(range(13, 26)) | {27, 28, 29, 30, 32, 35, 36, 37, 38, 42, 44, 45, 47, 49, 51, 52, 53, 54, 56, 58} | {
    87, 88, 89, 90, 93, 96, 99, 100, 101, 102}
PUBLISHED = {"A": dict(es=71.0, mi=.5856, se=3, ee=3, r2=.863, cv=1.45, words=9892, shape="Zipfian"),
             "B": dict(es=64.3, mi=.4980, se=3, ee=7, r2=.805, cv=1.53, words=19640, shape="Intermediate")}
SIZES, SEED = (200, 1000), 458


def manuscript(path):
    """{dialect: [(leaf, words)]} in his folio order (sorted by folio name)."""
    page, by = None, {}
    for raw in open(path, encoding="utf-8"):
        raw = raw.rstrip("\n")
        h = re.match(r"^<(f\d+[rv]\d?)[\.\w]*>", raw)
        if h: page = re.sub(r"(\d+[rv])\d*$", r"\1", h[1]); continue
        if raw.startswith("#") or not raw.strip(): continue
        m = re.match(r"^<([^>]+)>\s+(.*)", raw)
        if m:
            body = m[2].replace("<->", ".")
            if t := re.match(r"(f\d+[rv])", m[1]): page = t[1]
        elif page: body = raw
        else: continue
        words = [re.sub(r"[{}$!?*%=,]", "", x.strip()) for x in re.split(r"[.\s]+", body)]
        words = [w for w in words if len(w) > 1 and w.isalpha()]
        if words: by.setdefault(page, []).append(words)
    out = {"A": [], "B": []}
    for page in sorted(by):
        n = int(page[1:-1]); L = "A" if n in A_LEAVES else "B" if n in B_LEAVES or page[1:] in B_ONE_SIDE else None
        if L: out[L] += [(n, s) for s in by[page] if len(s) >= 2]
    return out


CACHE = {}


def ends(w, tok=None):
    if tok: t = tok(w); return t[0], t[-1]
    if w not in CACHE: t = TOKEN.findall(w); CACHE[w] = (t[0], t[-1])
    return CACHE[w]


def info(E):
    pairs = Counter((a[1], b[0]) for s in E for a, b in zip(s, s[1:])); n = sum(pairs.values())
    if not n: return 0.0
    c, t = Counter(), Counter()
    for (a, b), k in pairs.items(): c[a] += k; t[b] += k
    h = -sum(v / n * math.log2(v / n + 1e-15) for v in t.values())
    return max(h + sum(k / n * math.log2(k / c[a] + 1e-15) for (a, _), k in pairs.items()), 0.0)


def measure(sents, tok=None, shuffles=3):
    E = [[ends(w, tok) for w in s] for s in sents]
    first, last = Counter(a for s in E for a, _ in s), Counter(b for s in E for _, b in s)
    kind = {g: "s" if first[g] > 2 * last[g] else "e" if last[g] > 2 * first[g] else "" for g in set(first) | set(last)}
    bounds = [(a[1], b[0]) for s in E for a, b in zip(s, s[1:])]
    f = np.array(sorted(first.values(), reverse=True), float); x, y = np.log(np.arange(1, len(f) + 1)), np.log(f + 1e-10)
    res = y - np.polyval(np.polyfit(x, y, 1), x); r2 = 1 - (res ** 2).sum() / ((y - y.mean()) ** 2).sum(); cv = f.std() / f.mean()
    rnd = random.Random(0)
    return dict(words=sum(map(len, sents)), es=100 * sum(kind[a] == "e" and kind[b] == "s" for a, b in bounds) / len(bounds),
                se=sum((first[g] + 1) / (last[g] + 1) > 100 for g in kind), ee=sum((last[g] + 1) / (first[g] + 1) > 100 for g in kind),
                mi=info(E), null=float(np.mean([info([rnd.sample(s, len(s)) for s in E]) for _ in range(shuffles)])), r2=float(r2), cv=float(cv),
                shape="Zipfian" if r2 > .85 and cv > .8 else "Plateau" if cv < .5 else "Intermediate")


def combine(ms, whole=None):
    shapes = [m["shape"] for m in ms]
    both = [whole] if whole else ms
    return dict(es=float(np.mean([m["es"] for m in ms])), mi=float(np.mean([m["mi"] for m in ms])), null=float(np.mean([m["null"] for m in ms])),
                r2=float(np.mean([m["r2"] for m in ms])), cv=float(np.mean([m["cv"] for m in ms])), shape=max(sorted(set(shapes)), key=shapes.count),
                both=float(np.mean([m["se"] > 0 and m["ee"] > 0 for m in both])) >= .5, se=float(np.mean([m["se"] for m in both])),
                ee=float(np.mean([m["ee"] for m in both])), runs=len(ms))


def checks(g, ref):
    return dict(s1=max(ref["es"] - 15, 50) <= g["es"] <= min(ref["es"] + 15, 98), s2=g["both"] == ref["both"],
                s3=max(.1, ref["mi"] * .5) <= g["mi"] <= ref["mi"] * 2,
                s4=g["shape"] != "Plateau" if ref["shape"] != "Plateau" else g["shape"] == "Plateau")


def count(g, ref): return sum(checks(g, ref).values())


def pieces(sents, k=10):
    n = len(sents) // k
    return [sents[i * n:len(sents) if i == k - 1 else (i + 1) * n] for i in range(k)]


def runs(sents, n):
    out, cur, c = [], [], 0
    for s in sents:
        cur.append(s); c += len(s)
        if c >= n: out.append(cur); cur, c = [], 0
    return out


def native(sents): return combine([measure(p) for p in pieces(sents)], measure(sents))
def sized(sents, n, shuffles=3): return combine([measure(r, shuffles=shuffles) for r in runs(sents, n)])
def clean(lines): return [s for l in lines if len(s := [w for w in l if len(w) > 1 and w.isalpha()]) >= 2]


def head(sents, n):
    out, c = [], 0
    for s in sents:
        if c >= n: break
        out.append(s); c += len(s)
    return out


def shuffled(sents):
    rnd = random.Random(SEED)
    return [rnd.sample(s, len(s)) for s in sents]


def main():
    repo, bibles, dl, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])
    his = dl / "t458_currier_signatures/repo"; V = manuscript(his / "RF1b-e.txt"); R = {}

    # S0
    text = {L: [s for _, s in V[L]] for L in "AB"}; ref = {L: native(text[L]) for L in "AB"}; ok = True
    for L in "AB":
        m, p = ref[L], PUBLISHED[L]; n = sum(map(len, text[L]))
        same = abs(m["es"] - p["es"]) <= .1 and abs(m["mi"] - p["mi"]) <= .0001 and (m["se"], m["ee"]) == (p["se"], p["ee"]) and abs(
            m["r2"] - p["r2"]) <= .001 and abs(m["cv"] - p["cv"]) <= .01 and n == p["words"] and m["shape"] == p["shape"]
        ok &= same; print("S0", L, "PASS" if same else "FAIL", n, {k: round(v, 4) if isinstance(v, float) else v for k, v in m.items()})
    src = (his / "signatures_v27.py").read_text(encoding="utf-8")
    fn = next(f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef) and f.name == "make_english_control")
    words, rnd, i, eng = ast.literal_eval(fn.body[0].value).split(), random.Random(999), 0, []
    while i < len(words):
        k = rnd.randint(6, 15); s = words[i:i + k]
        if len(s) >= 3: eng.append(s)
        i += k
    m = measure(eng, tok=lambda w: list(w.lower())); e = combine([m]); n = count(e, ref["A"])
    same = abs(m["es"] - 31.4) <= .1 and abs(m["mi"] - 1.2594) <= .0001 and n - checks(e, ref["A"])["s3"] + (m["mi"] >= .29) == 2
    ok &= same; print("S0 English control", "PASS" if same else "FAIL", {k: round(v, 4) if isinstance(v, float) else v for k, v in m.items()})
    R["S0"] = dict(passed=ok, A=ref["A"], B=ref["B"], english=m)
    if not ok: (out / "signatures.json").write_text(json.dumps(R, indent=1) + "\n"); sys.exit("S0 failed: this half stops")

    # power check: plain languages, before the manuscript and the generator
    langs = {}
    for name in ("Latin", "Italian", "German"):
        verses = ["".join(s.itertext()) for s in ET.parse(bibles / f"{name}.xml").iter("seg")]
        langs[name] = head(clean([re.findall(r"[^\W\d_]+", v.lower()) for v in verses]), 21000)
    refs = {L: {"native": ref[L], **{n: sized(text[L], n) for n in SIZES}} for L in "AB"}
    R["refs"] = refs; R["languages"], R["shuffled"], R["voynich"], R["selfcite"], R["one_piece"] = {}, {}, {}, {}, {}

    def scores(sents, L, tokchar=False):
        global TOKEN
        keep = TOKEN
        if tokchar: TOKEN = re.compile("."); CACHE.clear()
        r = {"native": native(head(sents, PUBLISHED[L]["words"])), **{n: sized(head(sents, PUBLISHED[L]["words"]), n) for n in SIZES}}
        if tokchar: TOKEN = keep; CACHE.clear()
        return {k: dict(v, checks=checks(v, refs[L][k]), count=count(v, refs[L][k])) for k, v in r.items()}

    for name, s in langs.items():
        for L in "AB": R["languages"][f"{name}|{L}"] = scores(s, L, True)
    for L in "AB": R["shuffled"][L] = scores(shuffled(text[L]), L)
    for L in "AB":
        for n in SIZES:
            for side in (0, 1):
                a, b = [s for f, s in V[L] if f % 2 == side], [s for f, s in V[L] if f % 2 != side]
                g, r = sized(a, n), sized(b, n)
                R["voynich"][f"{L}|{n}|{'even' if side == 0 else 'odd'} leaves"] = dict(g, checks=checks(g, r), count=count(g, r))
    for seed in SELF.SEEDS:
        s = clean([["".join(w) for w in json.loads(l)] for l in open(out / f"selfcite_seed{seed}.lines.jsonl")])
        for L in "AB": R["selfcite"][f"{seed}|{L}"] = scores(s, L)
        m = measure(s); R["one_piece"][f"selfcite {seed}"] = m
    for L in "AB": R["one_piece"][f"Voynich {L}"] = measure(text[L])
    R["one_piece"]["Voynich A+B"] = measure(text["A"] + text["B"])
    for name, s in langs.items(): R["one_piece"][name] = measure(s, tok=list)
    (out / "signatures.json").write_text(json.dumps(R, indent=1, default=bool) + "\n")
    report(R, out)


def report(R, out):
    f = lambda m: f"{m['es']:.1f} | {'yes' if m['both'] else 'no'} | {m['mi']:.3f} ({m['null']:.3f}) | {m['shape']}"
    marks = lambda c: "".join("+" if c[k] else "-" for k in ("s1", "s2", "s3", "s4"))
    P = ["| Text | Dialect | Size | End to start % | Both extremes | Information (shuffled) | Shape | Checks 1-4 | Count |", "|---|---|---|---:|---|---:|---|---|---:|"]
    for sz in ("native", *SIZES):
        for L in "AB":
            P.append(f"| Voynich, reference | {L} | {sz} | {f(R['refs'][L][sz])} | reference | |")
            if sz != "native":
                for k, m in R["voynich"].items():
                    if k.startswith(f"{L}|{sz}|"): P.append(f"| Voynich, {k.split('|')[2]} against the rest | {L} | {sz} | {f(m)} | {marks(m['checks'])} | {m['count']} |")
            m = R["shuffled"][L][sz]; P.append(f"| Voynich, words shuffled in lines | {L} | {sz} | {f(m)} | {marks(m['checks'])} | {m['count']} |")
            for k, v in R["languages"].items():
                if k.endswith("|" + L): P.append(f"| {k.split('|')[0]} Bible | {L} | {sz} | {f(v[sz])} | {marks(v[sz]['checks'])} | {v[sz]['count']} |")
            g = [v[sz] for k, v in R["selfcite"].items() if k.endswith("|" + L)]
            rng = lambda k: f"{np.median([m[k] for m in g]):.3f} [{min(m[k] for m in g):.3f}, {max(m[k] for m in g):.3f}]"
            sh = Counter(m["shape"] for m in g); passes = " ".join(f"{sum(m['checks'][k] for m in g)}" for k in ("s1", "s2", "s3", "s4"))
            c = [m["count"] for m in g]
            P.append(f"| Self-citation, 10 seeds, median [range] | {L} | {sz} | {rng('es')} | {sum(m['both'] for m in g)}/10 | {rng('mi')} ({np.median([m['null'] for m in g]):.3f}) | "
                     f"{', '.join(f'{a} {b}' for a, b in sh.most_common())} | seeds passing: {passes} | {np.median(c):g} [{min(c)}-{max(c)}] |")
    P += ["", "One piece, exploratory:", "", "| Text | Words | End to start % | Extremes | Information | Shuffled | Net |", "|---|---:|---:|---|---:|---:|---:|"]
    for k, m in R["one_piece"].items(): P.append(f"| {k} | {m['words']:,} | {m['es']:.1f} | {m['se']}, {m['ee']} | {m['mi']:.3f} | {m['null']:.3f} | {m['mi'] - m['null']:.3f} |")
    (out / "signatures.md").write_text("\n".join(P) + "\n"); print("\n".join(P))


if __name__ == "__main__": main()
