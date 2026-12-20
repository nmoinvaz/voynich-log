"""T072: R (edge MI excess / within-word MI) at clear (.) vs uncertain (,) spaces in ZL. Usage: t072_uncertain.py REPO BIBLES WORK DL"""
import random, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t045_separators import mi  # noqa: E402

def excess(pairs):
    base = []
    for s in range(5):
        st = [b for _, b in pairs]; random.Random(s).shuffle(st); base.append(mi(list(zip([a for a, _ in pairs], st))))
    return mi(pairs) - sum(base) / 5

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4]); lang = {}
    pairs = {(L, k): [] for L in "AB" for k in ".,"}; inner = {"A": [], "B": []}
    for raw in open(vx.REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or lang.get(m[1]) not in ("A", "B"): continue
        L = lang[m[1]]
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        toks = re.split(r"([.,])", t)
        for i in range(0, len(toks) - 2, 2):
            a, sep, b = toks[i], toks[i + 1], toks[i + 2]
            if re.fullmatch(r"[a-z]+", a) and re.fullmatch(r"[a-z]+", b):
                pairs[(L, sep)].append((vx.glyphs(a)[-1], vx.glyphs(b)[0]))
        for w in re.split(r"[.,]", t):
            if re.fullmatch(r"[a-z]+", w): g = vx.glyphs(w); inner[L] += list(zip(g, g[1:]))
    print("| Group | Space | Pairs | Edge MI excess | R |\n|---|---|---:|---:|---:|")
    for L in "AB":
        wmi = mi(inner[L]); r = {}
        for k, name in ((".", "clear"), (",", "uncertain")):
            p = pairs[(L, k)]
            if k == ".": p = random.Random(2).sample(p, min(len(p), len(pairs[(L, ',')])))  # equal size for equal MI bias
            e = excess(p); r[k] = e / wmi; print(f"| Voynich {L} | {name} | {len(p):,} | {e:+.3f} | {r[k]:.2f} |")
        print(f"| Voynich {L} | uncertain / clear R | | | {r[','] / r['.']:.1f}x |")
