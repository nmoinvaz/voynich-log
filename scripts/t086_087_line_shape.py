"""T086: gallows-initial share at paragraph start vs other line starts vs mid-line.
T087: line-final vs mid-line word length, and the gap by words per line. Usage: t086_087_line_shape.py REPO BIBLES WORK DL"""
import re, statistics as stt, sys
from collections import defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import vx  # noqa: E402
from t063_two_processes import spearman  # noqa: E402

GALLOWS = {"k", "t", "p", "f", "ckh", "cth", "cph", "cfh"}

def rows():
    lang = {}
    for raw in open(vx.REPO / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]; continue
        m = re.match(r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m or lang.get(m[1]) not in ("A", "B"): continue
        start = m[2].lstrip().startswith("<%>")
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[2]).replace("<->", ".")
        t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")
        w = [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]
        if w: yield lang[m[1]], start, w

if __name__ == "__main__":
    vx.setup(sys.argv[1], sys.argv[4])
    print("| Group | Paragraph-start words with gallows | Other line starts | Mid-line |\n|---|---:|---:|---:|")
    data = defaultdict(list)
    for L, s, w in rows(): data[L].append((s, w))
    for L in "AB":
        c = {"p": [0, 0], "l": [0, 0], "m": [0, 0]}
        for s, w in data[L]:
            k = "p" if s else "l"; c[k][0] += vx.glyphs(w[0])[0] in GALLOWS; c[k][1] += 1
            for x in w[1:]: c["m"][0] += vx.glyphs(x)[0] in GALLOWS; c["m"][1] += 1
        print(f"| Voynich {L} | {c['p'][0] / c['p'][1]:.0%} of {c['p'][1]} | {c['l'][0] / c['l'][1]:.0%} of {c['l'][1]:,} | {c['m'][0] / c['m'][1]:.0%} |")
    print("\n| Group | Words per line | Lines | Mid-line mean length | Line-final mean length | Gap |\n|---|---|---:|---:|---:|---:|")
    for L in "AB":
        by = defaultdict(lambda: ([], [])); allm, allf = [], []
        for _, w in data[L]:
            if len(w) < 3: continue
            b = "3-6" if len(w) <= 6 else "7-9" if len(w) <= 9 else "10-12" if len(w) <= 12 else "13+"
            mids = [len(vx.glyphs(x)) for x in w[1:-1]]; fin = len(vx.glyphs(w[-1]))
            by[b][0].extend(mids); by[b][1].append(fin); allm += mids; allf.append(fin)
        gaps = []
        for b in ("3-6", "7-9", "10-12", "13+"):
            m, f = by[b]
            if f: g = stt.mean(m) - stt.mean(f); gaps.append(g); print(f"| Voynich {L} | {b} | {len(f)} | {stt.mean(m):.2f} | {stt.mean(f):.2f} | {g:+.2f} |")
        print(f"| Voynich {L} | all | {len(allf)} | {stt.mean(allm):.2f} | {stt.mean(allf):.2f} | {stt.mean(allm) - stt.mean(allf):+.2f} (rho gap vs bin {spearman(list(range(len(gaps))), gaps):+.2f}) |")
