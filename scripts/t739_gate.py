"""T739. Which plant gives a fair power gate for the seven-pair count? Plan: results/t739/plan.md.

Usage: t739_gate.py REPO BIBLES SCRIPTS DL OUTDIR fixture|sweep SHARD|real|report|regate [--mutate=NAME]
Planted and exchanged data only. Units are T721's page-stratum rows: line openers (the margin rows) in page subsets, and real groups.
"""
import json
import sys
from bisect import bisect_left, bisect_right
from pathlib import Path
from random import Random

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t721_post as T  # noqa: E402
from t328_gap_junction import lines  # noqa: E402
sys.argv = ARGS

B, G = T.B, T.G
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, SIZE_DRAWS, RATIO, LEVEL = 739, 200, 10000, 1.37, .05
TARGETS = [3, 4, 5, 7, 9, 12, 15, 19, 24, 30, 38, 48, 62, 80, 104, 130]
SHARDS = 4
DESIGNS = ("fixed", "binomial", "midp")
FP_MAX, DROP_MAX, RISE_MAX, POWER = .055, 10, 30, .80


def midp(sorted_null, x):
    n = len(sorted_null)
    gt = n - bisect_right(sorted_null, x)
    eq = bisect_right(sorted_null, x) - bisect_left(sorted_null, x)
    return (gt + .5 * eq) / n


def binomial(n, p, rng):
    return sum(rng.random() < p for _ in range(n))


def subset(by_page, target, rng):
    """Random pages added until the exact expectation reaches the target; pages that would overshoot it by over 15% are skipped."""
    pages = sorted(by_page)
    rng.shuffle(pages)
    rows, have = [], 0.0
    for p in pages:
        e = sum(B.expected(B.strata(by_page[p])))
        if have + e > target * 1.15 and have > 0:
            continue
        rows += by_page[p]
        have += e
        if have >= target * .95:
            break
    return rows


def sweep_unit(rows, label, seed):
    by = B.strata(rows)
    rng = Random(seed)
    null = sorted(B.null_of(by, rng))
    e = sum(B.expected(by))
    n = sum(len(a) for a, _ in by.values())
    cut = next((x for x in range(n + 2) if (1 + len(null) - bisect_left(null, x)) / (1 + len(null)) < LEVEL), None)
    goal = int(e * RATIO + .5)
    pb = min(1.0, RATIO * e / n)
    size = [B.total(B.exchanged(by, rng)) for _ in range(SIZE_DRAWS)]
    hit = lambda x: cut is not None and x >= cut
    mid = (lambda x: midp(null, x) < LEVEL)
    det = dict.fromkeys(DESIGNS, 0)
    done = dict.fromkeys(DESIGNS, 0)
    planted = dict.fromkeys(DESIGNS, 0)
    for _ in range(TRIALS):
        fresh = B.exchanged(by, rng)
        text, ok = G.plant(fresh, goal, rng)
        B.check_plant(fresh, text)
        t = B.total(text)
        done["fixed"] += ok
        done["midp"] += ok
        planted["fixed"] += t
        det["fixed"] += bool(ok and hit(t))
        det["midp"] += bool(ok and mid(t))
        gb = binomial(n, pb, rng)
        text, ok = G.plant(fresh, gb, rng)
        B.check_plant(fresh, text)
        t = B.total(text)
        done["binomial"] += ok
        planted["binomial"] += t
        det["binomial"] += bool(ok and hit(t))
    fp_hit = sum(hit(x) for x in size)
    fp_mid = sum(mid(x) for x in size)
    return dict(label=label, pairs=n, pages=len(by), E=e, cut=cut, goal=goal, null_sd=(sum((x - sum(null) / len(null)) ** 2 for x in null) / len(null)) ** .5,
                detect=det, completed=done, mean_planted={k: v / TRIALS for k, v in planted.items()},
                fp200=dict(fixed=sum(hit(x) for x in size[:TRIALS]), binomial=sum(hit(x) for x in size[:TRIALS]), midp=sum(mid(x) for x in size[:TRIALS])),
                size=dict(fixed=fp_hit / SIZE_DRAWS, binomial=fp_hit / SIZE_DRAWS, midp=fp_mid / SIZE_DRAWS))


def criteria(points):
    """points: grid results sorted by E. Per design: max size, biggest drop and rise in detection (points) between neighbours, E at 80%."""
    out = {}
    for d in DESIGNS:
        det = [100 * p["detect"][d] / TRIALS for p in points]
        steps = [b - a for a, b in zip(det, det[1:])]
        e80 = None
        for i, p in enumerate(points):
            if all(x >= 100 * POWER for x in det[i:]):
                e80 = p["E"]
                break
        out[d] = dict(max_fp=max(p["size"][d] for p in points), max_drop=max([-s for s in steps] + [0]), max_rise=max(steps + [0]), e80=e80,
                      ok=max(p["size"][d] for p in points) <= FP_MAX and max([-s for s in steps] + [0]) <= DROP_MAX and max(steps + [0]) <= RISE_MAX)
    return out


def recommend(crit):
    ok = [d for d in DESIGNS if crit[d]["ok"]]
    if not ok:
        return None
    return min(ok, key=lambda d: (crit[d]["e80"] is None, crit[d]["e80"] or 0))


def load_margin(dl):
    L = lines(dl / "ivtff/ZL3b-n.txt")
    margin = T.rows_of(L)[2]
    by_page = {}
    for r in margin:
        by_page.setdefault(r[0], []).append(r)
    return by_page


def fixture():
    T.fixture()
    s = sorted([1, 3, 3, 5, 9])
    if abs(midp(s, 3) - (2 + .5 * 2) / 5) > 1e-12 or midp(s, 0) != 1 or midp(s, 10) != 0:
        raise ValueError("mid-p fixture differs")
    rng = Random(1)
    m = sum(binomial(100, .3, rng) for _ in range(2000)) / 2000
    if abs(m - 30) > .5:
        raise ValueError(f"binomial mean differs: {m}")
    by_page = {f"p{i}": [(f"p{i}", c, d) for c, d in zip("yoqdsyqdyo", "qyqqoqCoqy")] for i in range(40)}
    rows = subset(by_page, 20, Random(2))
    e = sum(B.expected(B.strata(rows)))
    if not 19 <= e <= 23:
        raise ValueError(f"subset expectation differs: {e}")
    pts = [dict(E=e_, detect=dict(zip(DESIGNS, (a, b, c))), size=dict(zip(DESIGNS, (.04, .04, .06 if k else .04))))
           for k, (e_, a, b, c) in enumerate([(3, 0, 10, 20), (6, 100, 70, 80), (9, 200, 130, 200), (12, 200, 170, 200)])]
    c = criteria(pts)
    if c["fixed"]["ok"] or not c["binomial"]["ok"] or c["midp"]["ok"] or c["binomial"]["e80"] != 12 or c["fixed"]["max_rise"] != 50:
        raise ValueError(f"criteria fixture differs: {c}")
    if recommend(c) != "binomial" or recommend({d: dict(ok=False, e80=1) for d in DESIGNS}) is not None:
        raise ValueError("recommend fixture differs")


def run_sweep(dl, out, shard):
    by_page = load_margin(dl)
    res = []
    for i, tgt in enumerate(TARGETS):
        if i % SHARDS != shard:
            continue
        rows = subset(by_page, tgt, Random(SEED + i))
        res.append(dict(sweep_unit(rows, f"openers E~{tgt}", SEED + 100 + i), target=tgt))
        print(res[-1]["label"], res[-1]["E"], res[-1]["detect"], res[-1]["size"], flush=True)
    (out / f"sweep_{shard}.json").write_text(json.dumps(res, indent=1))


def run_real(dl, out):
    rows = {}
    post = T.reading_rows(dl, "ZL3b")[0]
    rows["ZL3b all 452 post-stem pairs"] = post
    res = []
    for k, (label, r) in enumerate(rows.items()):
        res.append(sweep_unit(r, label, SEED + 200 + k))
        print(res[-1]["label"], res[-1]["E"], res[-1]["detect"], flush=True)
    (out / "real_base.json").write_text(json.dumps(res, indent=1))


def run_regate(dl, out):
    import t732_transfer as X  # noqa: E402
    import t736_groups as H  # noqa: E402
    repo = Path(ARGS[1]).resolve()
    pairs, per, why, m, m3 = X.sets(dl, repo)
    units = [("T732 ZL3b on M", [pairs[i]["row"] for i in m], "T732: untestable (plant 16, cut 17)"),
             ("T732 GC2a on M", [per["GC2a"][i] for i in m], "T732: testable (plant 18, cut 17)"),
             ("T732 IT2a on M3", [per["IT2a"][i] for i in m3], "T732: testable")]
    logged = {}
    for name in ("ZL3b", "IT2a"):
        gate = {x["group"]: x for x in json.loads((Path(__file__).resolve().parents[1] / f"results/t736/gate_{name}.json").read_text())}
        _, s = H.reading_groups(dl, name)
        for fam in H.FAMILIES:
            for g, v in sorted(s[fam].items()):
                x = gate[f"{fam}|{g}"]
                if len(v) >= H.FLOOR:
                    units.append((f"T736 {name} {fam}|{g}", v, f"T736: {'testable' if x['testable'] else 'untestable'} (plant {x['target']}, cut {x['cut']})"))
    res = []
    for k, (label, r, was) in enumerate(units):
        res.append(dict(sweep_unit(r, label, SEED + 300 + k), logged=was))
        print(label, res[-1]["E"], res[-1]["detect"], flush=True)
    (out / "regate.json").write_text(json.dumps(res, indent=1))


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def grid(out):
    pts = []
    for i in range(SHARDS):
        pts += json.loads((out / f"sweep_{i}.json").read_text())
    return sorted(pts, key=lambda p: p["E"])


def run_report(out):
    pts = grid(out)
    crit = criteria(pts)
    rec = recommend(crit)
    (out / "recommendation.json").write_text(json.dumps(dict(recommended=rec, criteria=crit), indent=1))
    md = ["# T739: which plant gives a fair power gate for the seven-pair count?\n",
          f"Recommended by the rule: **{rec or 'none passes'}**.\n", "## Criteria over the 16 opener subsets\n"]
    md += table(["Design", "Max false-positive rate", "Largest drop (points)", "Largest rise (points)", "E at which detection stays at 80%", "Passes"],
                [(d, f"{c['max_fp']:.4f}", f"{c['max_drop']:.1f}", f"{c['max_rise']:.1f}", f"{c['e80']:.1f}" if c["e80"] is not None else "never",
                  "yes" if c["ok"] else "no") for d, c in crit.items()]) + ["", "## Detection and false positives by design and E (200 trials; false positives of 200 and rate over 10,000 unplanted draws)\n"]
    head = ["Subset", "Pairs", "E", "Null sd", "Cut", "Plant", *[f"{d} detected" for d in DESIGNS], *[f"{d} FP/200 (rate)" for d in DESIGNS]]
    rows = []
    for p in pts:
        rows.append((p["label"], p["pairs"], f"{p['E']:.2f}", f"{p['null_sd']:.2f}", p["cut"], p["goal"], *[f"{p['detect'][d]} ({100 * p['detect'][d] / TRIALS:.0f}%)" for d in DESIGNS],
                     *[f"{p['fp200'][d]} ({p['size'][d]:.3f})" for d in DESIGNS]))
    md += table(head, rows) + [""]
    md += ["Mean planted total over the 200 trials (fixed and midp use the same plant)\n"]
    md += table(["E", "Fixed plant", "Binomial mean", "1.37 E"], [(f"{p['E']:.2f}", f"{p['mean_planted']['fixed']:.2f}", f"{p['mean_planted']['binomial']:.2f}", f"{RATIO * p['E']:.2f}") for p in pts]) + [""]
    base = out / "real_base.json"
    if base.exists():
        md += ["## Real unit: T721's 452 post-stem pairs\n"]
        r = json.loads(base.read_text())[0]
        md += table(["Unit", "Pairs", "E", "Cut", "Plant", *[f"{d} detected" for d in DESIGNS]], [(r["label"], r["pairs"], f"{r['E']:.2f}", r["cut"], r["goal"], *[f"{r['detect'][d]}" for d in DESIGNS])]) + [""]
    rg = out / "regate.json"
    if rg.exists() and rec:
        md += [f"## Post hoc re-gate under the recommended design ({rec}); logged verdicts unchanged\n"]
        rows = []
        for x in json.loads(rg.read_text()):
            det = x["detect"][rec]
            rows.append((x["label"], x["pairs"], f"{x['E']:.2f}", x["logged"], f"{det} ({100 * det / TRIALS:.0f}%)", "testable" if det >= POWER * TRIALS else "untestable",
                         f"{x['size'][rec]:.3f}"))
        md += table(["Unit", "Pairs", "E", "Logged gate", "Detected of 200", "Re-gate", "False-positive rate"], rows) + [""]
    notes = out / "notes.md"
    if notes.exists():
        md.append(notes.read_text())
    (out / "t739.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    dl, out = Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    phase = ARGS[6]
    if phase == "fixture":
        fixture()
        print("fixture ok")
    elif phase == "sweep":
        fixture()
        run_sweep(dl, out, int(ARGS[7]))
    elif phase == "real":
        run_real(dl, out)
    elif phase == "regate":
        run_regate(dl, out)
    else:
        run_report(out)
