"""T751. Do IT2a's word divisions differ from ZL's at the glyph pairs the doubtful marks follow? Plan: results/t751/plan.md.

Usage: t751_join.py REPO BIBLES SCRIPTS DL OUTDIR fixture|gate|score|report [ARG] [--mutate=NAME]
  gate CHUNK   copies 5*CHUNK .. 5*CHUNK+4 of the 20 planted copies (CHUNK 0..3)
  score SAMPLE All, A or B
"""
import json
import sys
from pathlib import Path
from random import Random

import numpy as np

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t744_shared as T  # noqa: E402
import t745_gaps as P  # noqa: E402
import t745_exchange as X  # noqa: E402
sys.argv = ARGS

check = T.check
MUTATE = next((a.split("=")[1] for a in ARGS if a.startswith("--mutate=")), "")
POS = [a for a in ARGS[6:] if not a.startswith("--")]
SEED, COPIES, NEED, MIN = 751, 20, 16, 30
SAMPLES = ("All", "A", "B")
PAIRS = X.PAIRS


def pair(left, right):
    return 8*P.LX.get(left, 7)+P.RX.get(right, 7)


def cut_data(glyphs, marks, cuts):
    """Per-line inventories: ZL gap classes and doubtful flags, IT joins, and IT cuts inside ZL words."""
    offsets = sorted(marks)
    pairs = [pair(glyphs[o-1], glyphs[o]) for o in offsets]
    flags = [marks[o] == "," for o in offsets]
    join = [(o in cuts) if MUTATE == "join" else (o not in cuts) for o in offsets]
    inner = [o for o in range(1, len(glyphs)) if o not in marks]
    return (pairs, flags, join, [pair(glyphs[o-1], glyphs[o]) for o in inner], [o in cuts for o in inner])


def build(repo, dl):
    T.reader.lines.gc.shares.old.vx.setup(repo, dl)
    streams = {}
    for name in ("ZL3b", "IT2a"):
        path = repo / f"voynich_20261028/data/{name}-n.txt"
        raw = T.reader.ref.stream(path, None)
        _, loci = T.reader.iv.read(path)
        drawings = {(r["page"], r["num"]) for r in loci if "<->" in r["raw"] or "<~>" in r["raw"]}
        check(sum(s.count(",") for _, s, _ in raw.values()) == {"ZL3b": 2460, "IT2a": 0}[name], "separator inventory "+name)
        streams[name] = {k: (T.parse(v, k in drawings), v) for k, v in raw.items()}
    lines, audit = [], {"Frame": 0, "Readable": 0, "Matched": 0, "Gaps": 0}
    for key, (zl, rec) in streams["ZL3b"].items():
        audit["Frame"] += 1
        it = streams["IT2a"].get(key, (None,))[0]
        if zl and it:
            audit["Readable"] += 1
        if not zl or not it or zl[0] != it[0] or not zl[1]:
            continue
        audit["Matched"] += 1
        words, seps, sec = rec
        glyphs = zl[0]
        data = cut_data(glyphs, zl[1], it[1])
        slot, flags = P.slots(words, seps)
        check(slot == data[0] and flags == data[1], "T745 gap inventory")
        audit["Gaps"] += len(slot)
        lines.append((key, sec, *data))
    return lines, audit


def sample(lines, name):
    pick = [x for x in lines if name == "All" or x[1] == name]
    cat = lambda i, t: np.array([v for x in pick for v in x[i]], dtype=t)  # noqa: E731
    return dict(pairs=cat(2, np.int32), flags=cat(3, bool), join=cat(4, bool), sizes=[len(x[2]) for x in pick],
                inner=cat(5, np.int32), split=cat(6, bool), isizes=[len(x[5]) for x in pick], lines=len(pick),
                pages=len({x[0][0] for x in pick}))


def rates(pairs, flags):
    n = np.bincount(pairs, minlength=PAIRS)
    return np.bincount(pairs[flags], minlength=PAIRS)/np.maximum(1, n), n


def correlate(simulated, reference, keep):
    """Spearman of each exchanged row (row 0 observed) against a fixed reference rate vector."""
    x = simulated[:, keep]
    values = X.spearman(x, np.tile(reference[keep], (len(x), 1)))
    return values[0], values[1:], X.pvalue(values[0], values[1:])


def exchanged(pairs, sizes, flags, rng):
    n = np.bincount(pairs, minlength=PAIRS)
    sim = X.exchange(pairs, sizes, flags, rng)
    return np.vstack((np.bincount(pairs[flags], minlength=PAIRS), sim))/np.maximum(1, n)


def test(s, rng, zl=None):
    zl_rate, n = rates(s["pairs"], s["flags"])
    keep = n >= MIN
    sim = exchanged(s["pairs"], s["sizes"], s["join"], rng)
    rho, null, p = correlate(sim, zl_rate if zl is None else zl, keep)
    return dict(rho=float(rho), null=float(null.mean()), p=float(p), kept=int(keep.sum())), sim, zl_rate, n


def weights(pairs):
    return np.array([P.WEIGHT[k] for k in pairs])


def plant(s, rng):
    out = dict(s)
    for field, total in (("flags", s["flags"].sum()), ("join", s["join"].sum())):
        w = weights(s["pairs"])
        scale = total/w.sum()
        check(0 < scale < .5, "plant probabilities")
        out[field] = np.fromiter((rng.random() < scale*x for x in w), bool, count=len(w))
    return out


def decision(hits, p):
    if hits < NEED:
        return "untestable"
    return "same pairs" if p < .05 else "not"


def fixture(fault):
    X.fixture(fault if fault in ("rank", "line", "tail") else "")
    glyphs = ("ch", "e", "d", "y", "q", "o")
    got = cut_data(glyphs, {2: ",", 4: "."}, {3: ".", 4: "."})
    want = ([59, 2], [True, False], [True, False], [63, 63, 56], [False, True, False])
    check(got == want, "gap classes, joins and inner cuts")
    check(decision(15, 0) == "untestable" and decision(16, .049) == "same pairs"
          and decision(16, .05 if fault != "edge" else .049) == "not", "decision thresholds")
    check(list(weights(np.array([0, 1, 9, 10]))) == [2, 1, 2, 1], "checkerboard")
    ref = np.array([.1, .2, .3, .4, .5])
    rho, null, p = correlate(np.vstack((ref, ref[::-1], ref)), ref, np.array([1, 1, 1, 1, 0], bool))
    check(abs(rho-1) < 1e-12 and abs(null[0]+1) < 1e-12 and p == (1+1)/3, "correlation and tail")


def design(repo, dl):
    lines, audit = build(repo, dl)
    return sample(lines, "All"), audit


def run_gate(repo, dl, out, chunk):
    s, audit = design(repo, dl)
    w = weights(s["pairs"])
    zt, jt = int(s["flags"].sum()), int(s["join"].sum())
    rows = []
    for c in range(5*chunk, 5*chunk+5):
        planted = plant(s, Random(1751000+c))
        res, *_ = test(planted, Random(SEED))
        rows.append(dict(copy=c+1, zl=int(planted["flags"].sum()), join=int(planted["join"].sum()), **res,
                         detected=bool(res["p"] < .05)))
        print(rows[-1], flush=True)
    (out / f"gate_{chunk}.json").write_text(json.dumps(dict(
        rows=rows, audit=audit, gaps=len(s["pairs"]), zl_total=zt, join_total=jt,
        low_zl=zt/w.sum(), low_join=jt/w.sum()), indent=1))


def run_gate_report(out):
    parts = [json.loads((out / f"gate_{c}.json").read_text()) for c in range(4)]
    rows = [r for x in parts for r in x["rows"]]
    a = parts[0]
    hits = sum(r["detected"] for r in rows)
    text = ["# T751 · Planted glyph-pair effects", "", "| Frame | Readable in both | Matched glyph string | ZL gaps | ZL doubtful | IT2a joins |",
            "|---|---|---|---|---|---|",
            f"| {a['audit']['Frame']} | {a['audit']['Readable']} | {a['audit']['Matched']} | {a['gaps']} | {a['zl_total']} | {a['join_total']} |",
            "", f"Planted low probabilities: doubtful {a['low_zl']:.6f}, join {a['low_join']:.6f}; high is twice each.", "",
            "| Trial | ZL-marks | IT-joins | Pairs | Spearman | Null-mean | Upper-p | Detected |", "|---|---|---|---|---|---|---|---|"]
    for r in rows:
        text.append(f"| {r['copy']} | {r['zl']} | {r['join']} | {r['kept']} | {r['rho']:+.6f} | {r['null']:+.6f} | {r['p']:.6f} | {'yes' if r['detected'] else 'no'} |")
    text += ["", f"Gate — {'pass' if hits >= NEED else 'untestable'}, {hits}/20 detections."]
    (out / "gate.md").write_text("\n".join(text)+"\n")
    print("\n".join(text))


def run_score(repo, dl, out, name):
    lines, audit = build(repo, dl)
    s = sample(lines, name)
    res, sim, zl_rate, n = test(s, Random(SEED))
    keep = n >= MIN
    gc_rows = P.load(repo, dl, name, True)
    full = []
    for pairs, _, marks in gc_rows:
        r, m = rates(pairs, marks)
        full.append((r, m))
    (zr, zn), (gr, gn) = full
    beside = {}
    for label, ref, ok in (("GC2a", gr, keep & (gn >= MIN)), ("ZL3b all lines", zr, keep & (zn >= MIN))):
        rho, null, p = correlate(sim, ref, ok)
        beside[label] = dict(rho=float(rho), null=float(null.mean()), p=float(p), kept=int(ok.sum()))
    reference = float(X.spearman(zl_rate[keep][None], gr[keep][None])[0]) if keep.sum() > 1 else None
    inner_rate, inner_n = rates(s["inner"], s["split"])
    ik = keep & (inner_n >= MIN)
    split_sim = exchanged(s["inner"], s["isizes"], s["split"], Random(SEED))
    rho, null, p = correlate(split_sim, zl_rate, ik)
    splits = dict(rho=float(rho), null=float(null.mean()), p=float(p), kept=int(ik.sum()))
    table = [dict(pair=k, left=P.LEFT[k//8], right=P.RIGHT[k % 8], gaps=int(n[k]), doubtful=float(zl_rate[k]),
                  join=float(sim[0, k]), expected=float(sim[1:, k].mean()), gc=float(gr[k]), gc_gaps=int(gn[k]),
                  zl_all=float(zr[k]), positions=int(inner_n[k]), split=float(inner_rate[k])) for k in range(PAIRS)]
    (out / f"score_{name}.json").write_text(json.dumps(dict(
        sample=name, audit=audit, lines=s["lines"], pages=s["pages"], gaps=len(s["pairs"]),
        zl_marks=int(s["flags"].sum()), joins=int(s["join"].sum()), primary=res, beside=beside,
        zl_vs_gc=reference, splits=splits, positions=len(s["inner"]), cuts=int(s["split"].sum()),
        pairs=table), indent=1))
    print(json.dumps(dict(sample=name, primary=res, beside=beside, splits=splits)))


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]), Path(ARGS[4]), Path(ARGS[5])
    out.mkdir(parents=True, exist_ok=True)
    phase = ARGS[6]
    if phase == "fixture":
        fixture(MUTATE)
        print("fixture ok")
    elif phase == "gate":
        run_gate(repo, dl, out, int(POS[1]))
    elif phase == "gate_report":
        run_gate_report(out)
    elif phase == "score":
        run_score(repo, dl, out, POS[1])
