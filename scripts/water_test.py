"""Do chants matched on the bathing pages (quire 13, f75-f84) mention water more than chants
matched on other Currier B pages? Rule fixed before running: per page, decode with the saved
chant key, take the 50 Cantus chants sharing the most distinct 10-note runs with the page, water
share = fraction whose text has a water word (fixed list). Link only if quire 13's mean share is
higher with one-sided permutation p < 0.05 (10,000 relabelings of pages).
Usage: water_test.py REPO BIBLES WORK DL"""
import json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import chant_match as cm, datatypes_screen as ds  # noqa: E401,E402

N, TOP = 10, 50
WATER = re.compile(r"\b(aqu(a|ae|am|as|is|arum)|fon(s|tis|te|tem|tes|tium|tibus)|flum\w*|fluui\w*|fluvi\w*|"
                   r"lauacr\w*|lavacr\w*|la[uv](it|are|abis|abit|abo|ate|i)|baptism\w*|baptiz\w*|[ij]ordan\w*|"
                   r"mare|maris|mari|und(a|ae|am|is|as)|imbr\w*|plu[uv]i\w*|ros|ror(e|em|is)|pute(us|um|i)|piscin\w*|"
                   r"ri[uv](us|um|os|i)|torrent\w*|dilu[uv]i\w*|asperg\w*)\b")

if __name__ == "__main__":
    repo = Path(sys.argv[1]); ds.DL = Path(sys.argv[4])
    key = json.load(open(Path(sys.argv[3]) / "chant_key_best.json"))
    lang = {}
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h: lang[h[1]] = h[2]
    pages = defaultdict(list)
    for loc, ws in cm.voynich_lines(repo / "voynich_20261028/data/ZL3b-n.txt"):
        f = loc.split(".")[0]
        if lang.get(f) == "B":
            pages[f].append("".join(key[g] for w in ws for g in w if g in key))
    grams = {f: {l[i:i + N] for l in ls for i in range(len(l) - N + 1)} for f, ls in pages.items()}
    union = set().union(*grams.values())
    chants = cm.chant_melodies(ds.chants())
    holders = defaultdict(set)
    for k, (m, _) in enumerate(chants):
        for i in range(len(m) - N + 1):
            g = m[i:i + N]
            if g in union: holders[g].add(k)
    wet = [bool(WATER.search(r["full_text"].lower().replace("j", "i"))) for _, r in chants]
    print(f"Cantus chants with melodies: {len(chants):,}; with a water word: {sum(wet) / len(wet):.1%}")
    share, q13 = {}, {}
    for f, gs_ in grams.items():
        c = Counter(k for g in gs_ for k in holders.get(g, ()))
        top = [k for k, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:TOP]]
        if len(top) < 10: continue
        share[f] = sum(wet[k] for k in top) / len(top)
        q13[f] = 75 <= int(re.match(r"f(\d+)", f)[1]) <= 84
    a = [share[f] for f in share if q13[f]]; b = [share[f] for f in share if not q13[f]]
    diff = sum(a) / len(a) - sum(b) / len(b)
    labels = list(q13.values()); vals = [share[f] for f in share]; r = random.Random(0); ge = 0
    for _ in range(10000):
        r.shuffle(labels)
        x = [v for v, l in zip(vals, labels) if l]; y = [v for v, l in zip(vals, labels) if not l]
        ge += (sum(x) / len(x) - sum(y) / len(y)) >= diff
    p = (ge + 1) / 10001
    print("| Pages | Count | Mean water share of matched chants |\n|---|---:|---:|")
    print(f"| Bathing pages (quire 13, f75-f84) | {len(a)} | {sum(a) / len(a):.1%} |")
    print(f"| Other Currier B pages | {len(b)} | {sum(b) / len(b):.1%} |")
    print(f"difference {diff:+.1%}, one-sided permutation p = {p:.3f} -> {'link' if diff > 0 and p < 0.05 else 'no link'}")
    if "--placebo" in sys.argv:  # exploratory, added after the first run; topic lists fixed before looking
        topics = {"water": WATER,
            "light": r"\b(lux|lucis|lucem|luce|lumen|luminis|lumine|splendor\w*|sol|solis|clarit\w*)\b",
            "king": r"\b(rex|regis|regem|rege|regnum|regni|regno|regna\w*)\b",
            "death": r"\b(mors|mortis|mortem|morte|mortu\w*|sepulcr\w*|sepulchr\w*)\b",
            "joy": r"\b(gaudi\w*|laetiti\w*|letiti\w*|exsult\w*|exult\w*|iubil\w*)\b",
            "virgin": r"\b(virg[oi]\w*|uirg[oi]\w*)\b",
            "sin": r"\b(peccat\w*|delict\w*|iniquit\w*)\b",
            "heaven": r"\b(cael\w*|coel\w*|celi|celum|celorum)\b",
            "fire": r"\b(ignis|ignem|igne|flamm\w*|ardor\w*)\b",
            "mountain": r"\b(mons|montis|montem|monte|montes|montium)\b",
            "wood": r"\b(lign\w*|arbor\w*)\b",
            "blood": r"\b(sangui\w*)\b",
            "lamb": r"\b(agn(us|i|um|o)|ou(is|es|ibus)|ov(is|es|ibus)|pastor\w*)\b"}
        tops = {}
        for f, gs_ in grams.items():
            c = Counter(k for g in gs_ for k in holders.get(g, ()))
            top = [k for k, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:TOP]]
            if len(top) >= 10: tops[f] = top
        print("| Topic | Share in all Cantus | Bathing pages | Other B pages | Difference | Two-sided p |\n|---|---:|---:|---:|---:|---:|")
        for name, rx in topics.items():
            rx = re.compile(rx) if isinstance(rx, str) else rx
            hit = [bool(rx.search(r["full_text"].lower().replace("j", "i"))) for _, r in chants]
            sh = {f: sum(hit[k] for k in t) / len(t) for f, t in tops.items()}
            a2 = [sh[f] for f in sh if q13[f]]; b2 = [sh[f] for f in sh if not q13[f]]
            d2 = sum(a2) / len(a2) - sum(b2) / len(b2)
            lab = [q13[f] for f in sh]; vv = [sh[f] for f in sh]; rr = random.Random(0); ge2 = 0
            for _ in range(5000):
                rr.shuffle(lab)
                x = [v for v, l in zip(vv, lab) if l]; y = [v for v, l in zip(vv, lab) if not l]
                ge2 += abs(sum(x) / len(x) - sum(y) / len(y)) >= abs(d2)
            print(f"| {name} | {sum(hit) / len(hit):.1%} | {sum(a2) / len(a2):.1%} | {sum(b2) / len(b2):.1%} | {d2:+.1%} | {(ge2 + 1) / 5001:.3f} |")
        allk = Counter(k for t in tops.values() for k in t)
        print("\nchants in the most pages' top 50:")
        for k, n in allk.most_common(8):
            r_ = chants[k][1]
            print(f"  {n} of {len(tops)} pages: {' '.join(r_['full_text'].split()[:8])} ({r_['genre_id']}, {len(chants[k][0])} notes, water={wet[k]})")
