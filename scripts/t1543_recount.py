"""T1543: independent recount of T286, the near-the-pen copying scribe.
Usage: t1543_recount.py RESEARCH OUT [--time]        grid, recovery and test; writes OUT/counts.json
       t1543_recount.py RESEARCH OUT --measures      test-seed S79 measures under this PYTHONHASHSEED
       --t286 draws the distance back as T286's script does, int(expovariate(1/L)), not geometric with mean L"""
import json, math, os, random, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
argv = sys.argv; repo = Path(argv[1]).resolve(); out = Path(argv[2])
sys.argv = [argv[0]] + [str(repo)] * 4  # datatypes_screen reads four paths at import; mx.setup replaces them
import mx  # noqa: E402
from t280_s79_pages import row  # noqa: E402
sys.argv = argv

mx.setup(str(repo), str(Path.home() / "Source/voynich-log/dl"))
fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); sys.argv = [argv[0]]
import batterie as B  # noqa: E402
import fabriquer as F1  # noqa: E402
sys.argv = argv

GRID = [(L, v) for L in (20, 60, 180, None) for v in (0.7, 0.8, 0.9)]
ORDER_L, ORDER_V = [20, 60, 180, None], [0.7, 0.8, 0.9]
TEST = (12, 13, 14)
T286_DRAW = "--t286" in sys.argv


def scribe(mep, res, R, seed, L=None, v=0.0):
    """fabriquer.fabriquer with recency-weighted page copying (mean L words back) and previous-page fallback v."""
    r = random.Random(seed); words = [w for w, _ in res]; weights = [n for _, n in res]; pages = []
    for lines in mep:
        page = []; written = []; thread = None
        for n in lines:
            line = []
            while len(line) < n:
                j = len(line); u = r.random(); src = None; variant = False
                if thread is not None and thread + 1 < len(written) - 1 and r.random() < R.get("suite", 0.0):
                    thread += 1; src = written[thread]
                elif page and u < R["haut"]:
                    h = page[-1]; src = h[min(len(h) - 1, max(0, j + r.choice((-1, 0, 0, 1))))]
                elif line and u < R["haut"] + R["gauche"]:
                    src = line[-r.choice((1, 1, 2, 3)) if len(line) >= 3 else -1]; variant = True
                elif written and u < R["haut"] + R["gauche"] + R["page"]:
                    if L is None: thread = r.randrange(len(written))
                    else:
                        back = r.expovariate(1 / L) if T286_DRAW else math.log(1 - r.random()) / math.log(1 - 1 / L)
                        thread = max(0, len(written) - 1 - int(back))
                    src = written[thread]
                if src is None:
                    if pages and v and r.random() < v: src = r.choice([w for l in pages[-1] for w in l])
                    else: src = r.choices(words, weights)[0]
                w = src
                if variant or r.random() > R["tel_quel"]:
                    w = F1.retoucher(w, r)
                    if r.random() < R["deux_retouches"]: w = F1.retoucher(w, r)
                if line and r.random() < R.get("accord", 0.0):
                    p = line[-1]
                    if p.endswith("y") and w.startswith("o"): w = "q" + w
                    elif p[-1] in "rlns" and w.startswith("qo"): w = w[1:]
                    elif p[-1] in "rl" and w.startswith("d") and len(w) > 2: w = w[1:]
                if j == 0 and r.random() < R["marque_debut"]:
                    w = r.choice(F1.INITIALES) + (w[1:] if r.random() < 0.5 and len(w) > 2 else w)
                if j == n - 1 and n > 1 and r.random() < R["marque_fin"]:
                    for a, b in r.sample(F1.FINALES, len(F1.FINALES)):
                        if w.endswith(a) and len(w) > len(a): w = w[:len(w) - len(a)] + b; break
                if j < n - 1 and len(w) >= 4 and r.random() < R.get("coupure", 0.0):
                    for g in r.sample(F1.COUPES, len(F1.COUPES)):
                        k = w.rfind(g)
                        if k >= 2 and k + len(g) == len(w):
                            line.append(w[:k]); written.append(w[:k]); w = g; break
                line.append(w); written.append(w)
            page.append(line)
        pages.append(page)
    return pages


def measures(pages, vocab, intervals):
    m = B.mesurer(pages); made = [w for p in pages for l in p for w in l]
    m["mots_existants"] = round(sum(w in vocab for w in made) / len(made), 4)
    m["formes_existantes"] = round(sum(w in vocab for w in set(made)) / len(set(made)), 4)
    return {"values": {k: m[k] for k in intervals}, "misses": sorted(k for k in intervals if not intervals[k][0] <= m[k] <= intervals[k][1])}


def score(cell, target, mean=False, scale=None):
    lengths = sorted(target["cv"])
    sq = sum((cell["cv"][s] - target["cv"][s]) ** 2 for s in lengths)
    return (sq / len(lengths) if mean else sq) + ((cell["style"] - target["style"]) / (scale or target["style"])) ** 2


def best(cells, target, **kw):
    return min(cells, key=lambda k: score(cells[k], target, **kw))


def name(k):
    return f"L {k[0] or 'uniform'}, v {k[1]}"


def within_one(a, b):
    return abs(ORDER_L.index(a[0]) - ORDER_L.index(b[0])) <= 1 and abs(ORDER_V.index(a[1]) - ORDER_V.index(b[1])) <= 1


def main():
    R = json.loads((fab / "REGLAGES.json").read_text()); intervals = json.loads((fab / "INTERVALLES2.json").read_text())["B"]
    V = B.voynich("ZL", "B"); vocab = {w for p in V for l in p for w in l if w}
    mep, res = F1.section("B", R["reserve"])
    text = lambda seed, k: scribe(mep, res, R, seed, *k)

    if "--measures" in sys.argv:
        fit = json.loads((out / "counts.json").read_text())["fit_key"]
        got = {str(g): measures(text(g, fit), vocab, intervals) for g in TEST}
        (out / f"measures_hash{os.environ['PYTHONHASHSEED']}.json").write_text(json.dumps(got, indent=1) + "\n")
        return

    t0 = time.time()
    same = scribe(mep, res, R, 11) == F1.fabriquer(mep, res, R, 11)
    if not same: sys.exit("copy check failed: scribe(L uniform, v 0) differs from fabriquer.fabriquer")
    if "--time" in sys.argv:
        p = text(11, (60, 0.8)); row("time", p); t1 = time.time(); measures(p, vocab, intervals)
        print(f"check {0:.0f}; row {t1 - t0:.1f}s; measures {time.time() - t1:.1f}s", file=sys.stderr); return

    print("## T1543: recount of T286\n")
    print("| Text | Page style | Share > 2 | Median glyph / start / end / word | 24 | 48 | 96 | 192 | 384 | 768 | 1536 | 3072 | 6144 | Rise 384 -> 6144 |\n"
          "|---|---:|---:|---|" + "---:|" * 10)
    voy = row("Voynich B (ZL, S79 loader)", V); shuffled = list(V); random.Random(3).shuffle(shuffled)
    shuf = row("Voynich B, page order shuffled", shuffled)
    planted = row("planted target L 60, v 0.8, seed 99", text(99, (60, 0.8)))
    cells = {k: row(f"seed 11, {name(k)}", text(11, k)) for k in GRID}
    fit = best(cells, voy); recovered = best(cells, planted)
    test = {}
    for g in TEST:
        p = text(g, fit); test[g] = row(f"test seed {g}, {name(fit)}", p); test[g].update(measures(p, vocab, intervals))
        print(f"seed {g} done at {time.time() - t0:.0f}s", file=sys.stderr)

    drift_ok = voy["rise"] >= 0.15 and abs(shuf["rise"]) < 0.07
    passes = {"style": [abs(t["style"] - voy["style"]) <= 0.25 * voy["style"] for t in test.values()],
              "rise": [abs(t["rise"] - voy["rise"]) <= 0.10 for t in test.values()],
              "curve": [all(abs(t["cv"][s] - voy["cv"][s]) <= 0.10 for s in (24, 384, 6144)) for t in test.values()]}
    matched = all(sum(x) >= 2 for x in passes.values())
    variants = {f"{what}, {'mean' if m else 'sum'}, style over {'5.71' if sc else 'target'}": name(best(cells, tgt, mean=m, scale=sc))
                for what, tgt in (("fit", voy), ("recovery", planted)) for m in (False, True) for sc in (None, 5.71)}
    print(f"\n- Controls: drift measure {'PASS' if drift_ok else 'FAIL'}; planted (L 60, v 0.8) recovered as ({name(recovered)}) -> "
          f"{'PASS' if within_one(recovered, (60, 0.8)) else 'FAIL'}")
    print(f"- Fit on seed 11: {name(fit)}")
    print(f"- Test seeds: page style {', '.join(f'{t['style']:.2f}' for t in test.values())} ({sum(passes['style'])}/3); "
          f"rise {', '.join(f'{t['rise']:+.2f}' for t in test.values())} ({sum(passes['rise'])}/3); curve within 0.10 {sum(passes['curve'])}/3; "
          f"S79 misses {', '.join(str(len(t['misses'])) for t in test.values())} "
          f"({', '.join(sorted({k for t in test.values() for k in t['misses']}))})")
    print(f"- Drift {'matched' if matched else 'not matched'}")
    (out / "counts.json").write_text(json.dumps(dict(
        copy_check=same, voynich=voy, shuffled=shuf, planted=planted, cells={name(k): c for k, c in cells.items()},
        fit=name(fit), fit_key=fit, recovered=name(recovered), recovered_within_one=within_one(recovered, (60, 0.8)), drift_control=drift_ok,
        test={str(g): t for g, t in test.items()}, passes=passes, matched=matched, score_variants=variants,
        scores={name(k): [score(c, voy), score(c, planted)] for k, c in cells.items()}), indent=1) + "\n")


if __name__ == "__main__":
    main()
