"""T316: is there an acrostic (first glyph of each line) or telestich (last glyph) carrying ordered letters? A and B.
Usage: t316_acrostic.py REPO BIBLES WORK DL"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t311_fresh_message as T311  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

NSHUF, THRESH, NOISE = 500, 3.0, 0.2
NEG = range(101, 121)
ENDS = {"acrostic": 0, "telestich": -1}


def paragraphs(rows, lang):
    """Runs of lines inside one paragraph, first line dropped; each line a glyph-word list."""
    out = []; cur = None
    for lg, page, words, start, _ in rows:
        if lg != lang: continue
        if start or cur is None or cur[0] != page:
            if cur and len(cur[1]) >= 2: out.append(cur[1])
            cur = (page, []) if not start else (page, [])
            if start: continue
        cur[1].append(words)
    if cur and len(cur[1]) >= 2: out.append(cur[1])
    return out


def sym(line, end):
    w = line[0] if end == 0 else line[-1]
    return w[0] if end == 0 else w[-1]


def mi_off(paras, end):
    c = collections.Counter(); a = collections.Counter(); b = collections.Counter()
    for p in paras:
        s = [sym(l, end) for l in p]
        for x, y in zip(s, s[1:]):
            if x != y: c[(x, y)] += 1; a[x] += 1; b[y] += 1
    n = sum(c.values())
    return sum(v / n * math.log2(v * n / (a[x] * b[y])) for (x, y), v in c.items()) if n else 0.0, n


def score(paras, end, seed):
    obs, n = mi_off(paras, end); r = random.Random(seed); null = []
    for _ in range(NSHUF):
        sh = []
        for p in paras:
            q = p[:]; r.shuffle(q); sh.append(q)
        null.append(mi_off(sh, end)[0])
    return dict(z=(obs - statistics.mean(null)) / (statistics.stdev(null) or 1e-9), mi=obs, null=statistics.mean(null), pairs=n)


def plant(paras, end, letters, seed, noise):
    """Replace the first (or last) glyph of each line with the glyph whose rank matches the next plaintext letter's rank (many-to-one)."""
    r = random.Random(seed); glyphs = [g for g, _ in collections.Counter(sym(l, end) for p in paras for l in p).most_common()]
    lrank = {c: i for i, (c, _) in enumerate(collections.Counter(letters).most_common())}; i = r.randrange(len(letters)); out = []
    for p in paras:
        q = []
        for l in p:
            g = glyphs[lrank[letters[i % len(letters)]] % len(glyphs)]; i += 1
            if r.random() < noise: q.append(l); continue
            w = list(l[0] if end == 0 else l[-1])
            if end == 0: w[0] = g
            else: w[-1] = g
            q.append([tuple(w)] + l[1:] if end == 0 else l[:-1] + [tuple(w)])
        out.append(q)
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv
    import vx  # noqa: E402
    T311.SETTINGS = json.loads(next(l for l in (Path(__file__).parent.parent / "results/t310.md").read_text().splitlines() if l.startswith("Best settings: "))[15:])
    rows = zl_lines(repo); letters = [c for c in "".join(pliny(dl, range(20, 28)))]
    mep, res, _ = F2.section("B", T311.SETTINGS["reserve"])
    negs = [[[[tuple(vx.glyphs(w)) for w in l if w] for l in pg[1:]] for pg in T311.write(F1, mep, res, s)] for s in NEG]
    negs = [[[l for l in p if l] for p in n] for n in negs]
    print("## T316: acrostic or telestich carrying ordered letters?\n")
    print(f"Lines inside a paragraph, the paragraph's first line dropped. Symbol: first glyph of the line's first word (acrostic) or last glyph of its last word (telestich). "
          f"Statistic: mutual information of consecutive lines' symbols over pairs whose symbols differ (so copying from the line above cannot make it). "
          f"Null: lines shuffled within paragraph, {NSHUF} times. Planted: Pliny NH 20-27 letters mapped by frequency rank onto the language's symbols (many-to-one), clean and with {NOISE:.0%} of lines left unchanged. "
          f"Negatives: T310 scribe B pages (first line dropped), seeds 101-120.\n")
    print("| Text | End | Pairs | MI (bits) | Null MI | z |\n|---|---|---:|---:|---:|---:|")
    ok = True; hits = []
    for end_name, end in ENDS.items():
        nz = [score(n, end, s)["z"] for n, s in zip(negs, NEG)]; fa = sum(z >= THRESH for z in nz)
        print(f"| T310 scribe, 20 seeds | {end_name} | - | - | - | {min(nz):.2f} to {max(nz):.2f} ({fa}/20 >= {THRESH}) |"); ok &= fa <= 2
        for lang in ("A", "B"):
            paras = paragraphs(rows, lang)
            for name, p, s in ((f"Voynich {lang} planted", plant(paras, end, letters, 7, 0.0), 7), (f"Voynich {lang} planted, {NOISE:.0%} lines unchanged", plant(paras, end, letters, 8, NOISE), 8),
                               (f"Voynich {lang}", paras, 9)):
                sc = score(p, end, s); print(f"| {name} | {end_name} | {sc['pairs']} | {sc['mi']:.4f} | {sc['null']:.4f} | {sc['z']:.2f} |", flush=True)
                if "planted" in name: ok &= sc["z"] >= THRESH
                else: hits.append((lang, end_name, sc["z"]))
    print(f"\n- Controls: {'pass' if ok else 'FAIL'}")
    print("- Voynich: " + ", ".join(f"{l} {e} z {z:.2f}" for l, e, z in hits))
    print(f"- Verdict: {'control-failed' if not ok else 'supported' if any(z >= THRESH for *_, z in hits) else 'refuted'}")
