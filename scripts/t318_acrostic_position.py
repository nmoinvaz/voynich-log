"""T318: does the line-start link survive a null that keeps each line's place in its paragraph and its section? A and B.
Usage: t318_acrostic_position.py REPO BIBLES WORK DL"""
import collections, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t316_acrostic import plant  # noqa: E402
from t317_acrostic_order import mi  # noqa: E402

NSHUF, THRESH, NPOS = 500, 3.0, 5


def paras_pages(rows, lang):
    out = []; cur = None
    for lg, page, words, start, _ in rows:
        if lg != lang: continue
        if start or cur is None or cur[0] != page:
            if cur and len(cur[1]) >= 2: out.append(cur)
            cur = (page, [])
            if start: continue
        cur[1].append(words)
    if cur and len(cur[1]) >= 2: out.append(cur)
    return out


def strata(pp, hdr):
    """(paragraph index, line index) grouped by section, place from the paragraph start (capped at 4) and last-line flag."""
    g = collections.defaultdict(list)
    for k, (page, p) in enumerate(pp):
        for i in range(len(p)): g[(hdr.get(page, {}).get("I"), min(i, 4), i == len(p) - 1)].append((k, i))
    return list(g.values())


def permute(paras, groups, r, resample=False):
    out = [[l[:] for l in p] for p in paras]
    for grp in groups:
        firsts = [paras[k][i][0] for k, i in grp]
        new = [r.choice(firsts) for _ in grp] if resample else r.sample(firsts, len(firsts))
        for (k, i), w in zip(grp, new): out[k][i][0] = w
    return out


def score(paras, groups, seed):
    m1, n1 = mi(paras, 1); m2, _ = mi(paras, 2); r = random.Random(seed); d1 = []; dd = []
    for _ in range(NSHUF):
        sh = permute(paras, groups, r); x1, x2 = mi(sh, 1)[0], mi(sh, 2)[0]; d1.append(x1); dd.append(x1 - x2)
    z = lambda o, ns: (o - statistics.mean(ns)) / (statistics.stdev(ns) or 1e-9)
    return dict(m1=m1, n1=n1, z1=z(m1, d1), zd=z(m1 - m2, dd))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    rows = zl_lines(repo); hdr = headers(repo); letters = list("".join(pliny(dl, range(20, 28))))
    print("## T318: line-start link against a null that keeps each line's place and section\n")
    print(f"T317 pairs (lag 1 and 2, first glyphs differ, first words > 2 edits apart). Null: first words permuted among lines of the same section, "
          f"same place from the paragraph start (2nd, 3rd, 4th, 5th, later) and same last-line flag, across paragraphs, {NSHUF} times. "
          f"Position-only control: each first word redrawn from its stratum, {NPOS} seeds.\n")
    print("| Text | Pairs lag 1 | MI lag 1 | z1 | zd |\n|---|---:|---:|---:|---:|")
    ok = True; v = {}
    for lang in ("A", "B"):
        pp = paras_pages(rows, lang); paras = [p for _, p in pp]; groups = strata(pp, hdr)
        runs = [(f"{lang} planted", plant(paras, 0, letters, 7, 0.0), 7, "pos"), (f"{lang} planted, 20% lines unchanged", plant(paras, 0, letters, 8, 0.2), 8, "pos")]
        runs += [(f"{lang} position only, seed {g}", permute(paras, groups, random.Random(g), resample=True), g, "neg") for g in range(1, NPOS + 1)]
        runs += [(f"Voynich {lang}", paras, 9, "v")]
        for name, p, s, kind in runs:
            sc = score(p, groups, s); print(f"| {name} | {sc['n1']} | {sc['m1']:.4f} | {sc['z1']:.2f} | {sc['zd']:.2f} |", flush=True)
            if kind == "pos": ok &= sc["z1"] >= THRESH
            elif kind == "neg": ok &= sc["z1"] < THRESH
            else: v[lang] = sc
    print(f"\n- Controls (planted z1 >= {THRESH}; every position-only seed z1 < {THRESH}): {'pass' if ok else 'FAIL'}")
    print("- Voynich: " + ", ".join(f"{l} z1 {s['z1']:.2f}, zd {s['zd']:.2f}" for l, s in v.items()))
    print(f"- Verdict: {'control-failed' if not ok else 'supported' if any(s['z1'] >= THRESH for s in v.values()) else 'explained-by-control'}")
