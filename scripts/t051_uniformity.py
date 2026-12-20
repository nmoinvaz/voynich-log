"""T051: word-network spectral distances between Voynich sections vs between Bible books (2,500 words each).
Usage: t051_uniformity.py REPO BIBLES WORK DL"""
import html, itertools, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chant_match as cm, repeat_screen as rs  # noqa: E401,E402
import t044_ab_spectra as sp  # noqa: E402

N = 2500
BOOKS = ["GEN", "EXO", "PSA", "PRO", "ISA", "MAT", "ACT", "ROM", "REV"]

def books(lang):
    raw = (rs.BIBLES / f"{lang}.xml").read_text(encoding="utf-8")
    out = {}
    parts = re.split(r"<div id=['\"]b\.(\w+)['\"] type=['\"]book['\"]>", raw)
    for name, body in zip(parts[1::2], parts[2::2]):
        if name not in BOOKS: continue
        words = []
        for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", body, flags=re.S):
            cur = []
            for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
                if unicodedata.category(ch)[0] in "LM": cur.append(ch)
                elif cur: words.append("".join(cur)); cur = []
            if cur: words.append("".join(cur))
        if len(words) >= N: out[name] = words[:N] if N > 1 else words
    return out

if __name__ == "__main__":
    repo = Path(sys.argv[1]); lang = {}
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]
    sec = defaultdict(list)
    for loc, ws in cm.voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt"):
        f = loc.split(".")[0]; n = int(re.match(r"f(\d+)", f)[1]); L = lang.get(f)
        name = ("Herbal A" if n <= 25 and L == "A" else "Herbal B" if 26 <= n <= 57 and L == "B" else
                "Bathing B" if 75 <= n <= 84 else "Stars B" if n >= 103 else "Pharma A" if 87 <= n <= 102 and L == "A" else None)
        if name: sec[name] += ["".join(w) for w in ws]
    vs = {k: sp.spectrum(v[:N]) for k, v in sec.items() if len(v) >= N}
    print("Voynich sections with >= 2,500 words:", ", ".join(f"{k} ({len(sec[k]):,})" for k in vs))
    vd = {f"{a} / {b}": sp.dist(vs[a], vs[b]) for a, b in itertools.combinations(vs, 2)}
    print("| Pair | Distance |\n|---|---:|")
    for k, v in sorted(vd.items(), key=lambda x: x[1]): print(f"| Voynich {k} | {v:.4f} |")
    allb = []
    for L in ("Latin", "Italian", "Vietnamese"):
        bs = {k: sp.spectrum(v) for k, v in books(L).items()}
        d = [sp.dist(bs[a], bs[b]) for a, b in itertools.combinations(bs, 2)]; allb += d
        print(f"| {L}: {len(bs)} books, {len(d)} pairs | min {min(d):.4f}, median {sorted(d)[len(d) // 2]:.4f}, max {max(d):.4f} |")
    vmax, bmin = max(vd.values()), min(allb)
    print(f"verdict: Voynich max {vmax:.4f} vs Bible-book min {bmin:.4f} -> {'Voynich more uniform' if vmax < bmin else 'not more uniform'}")
