"""Isorhythm / cantus firmus: do long glyph runs repeat at one fixed distance on a page?
Per page: every 8-symbol run that recurs on the page at distance >= 24; spike = share of those
repeat distances falling on the page's single commonest distance (pages with >= 10 repeats).
Rule fixed before running: positive control (31-note color repeated, 10% note changes) must show a
clear spike; the Voynich shows cycles only if its mean spike is > 2x that of Latin, Timm, real chant
and its own glyph-shuffled pages. Usage: cycles.py REPO BIBLES WORK DL"""
import random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chant_match as cm, datatypes_screen as ds  # noqa: E401,E402

K, MIN_D = 8, 24

def spike(seq):
    pos = defaultdict(list)
    for i in range(len(seq) - K + 1):
        pos[tuple(seq[i:i + K])].append(i)
    d = Counter(b - a for p in pos.values() for a, b in zip(p, p[1:]) if b - a >= MIN_D)
    n = sum(d.values())
    return (max(d.values()) / n, n) if n >= 10 else (None, n)

def summarize(pages):
    vals = [s for s, _ in map(spike, pages) if s is not None]
    return (sum(vals) / len(vals) if vals else 0.0), len(vals), len(pages)

if __name__ == "__main__":
    repo = Path(sys.argv[1]); ds.DL = Path(sys.argv[4])
    by_page = defaultdict(list)
    for loc, ws in cm.voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt"):
        by_page[loc.split(".")[0]] += [g for w in ws for g in w]
    vp = [p for p in by_page.values() if len(p) >= 400]
    size = sorted(len(p) for p in vp)[len(vp) // 2]
    mel = [m for m, _ in cm.chant_melodies(ds.chants())]
    chant = "".join(random.Random(0).sample(mel, 3000))
    lat = re.sub(r"[^a-z]", "", " ".join(r.split("\t")[-1].lower() for r in
                 open(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv", encoding="utf-8").read().splitlines()[1:]))
    timm = [g for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") for g in l.replace(" ", "")]
    cut = lambda s: [list(s[i:i + size]) for i in range(0, len(s) - size + 1, size)][:len(vp)]
    r = random.Random(1); iso = []
    for _ in range(40):
        color = [r.choice("defghjkl") for _ in range(31)]
        iso.append([c if r.random() > 0.1 else r.choice("defghjkl") for c in (color * (size // 31 + 1))[:size]])
    rows = [("Isorhythmic melody, 31-note color (control)", iso), ("Real chant", cut(chant)), ("Latin (Macer)", cut(lat)),
            ("Timm generator", cut(timm)), ("Voynich pages, glyphs shuffled", [random.Random(i).sample(p, len(p)) for i, p in enumerate(vp)]),
            ("Voynich pages", vp)]
    print(f"page size ~{size} symbols (median Voynich page with >= 400 glyphs)")
    print("| Text | Pages with >= 10 long repeats | Mean spike (share at one distance) |\n|---|---:|---:|")
    res = {}
    for name, pages in rows:
        m, k, n = summarize(pages); res[name] = m
        print(f"| {name} | {k} of {n} | {m:.0%} |", flush=True)
    nulls = max(res[n] for n in ("Real chant", "Latin (Macer)", "Timm generator", "Voynich pages, glyphs shuffled"))
    print(f"control spike {res[rows[0][0]]:.0%}; Voynich {res['Voynich pages']:.0%} vs 2x best null {2 * nulls:.0%} -> "
          f"{'cycles' if res['Voynich pages'] > 2 * nulls else 'no cycles'}")
