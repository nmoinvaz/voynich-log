"""T717. Is the long paragraph-final word shared by every hand? Plan: results/t717/plan.md.

Usage: t717_final.py REPO BIBLES SCRIPTS DL fixture|gate|score [--mutate=NAME]
Cells are T693's: (reading-language, hand), paragraph-final lines, D standardized by the cell's continuing-line word SD.
"""
import sys
from contextlib import redirect_stdout
from io import StringIO
from math import isclose, sqrt
from pathlib import Path
from random import Random
from statistics import fmean, pstdev, pvariance

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ARGS = sys.argv[:]
sys.argv = ARGS[:5]
import t693_hands as H  # noqa: E402
from t459_hands import page_info  # noqa: E402
sys.argv = ARGS

prior, hands, old = H.prior, H.hands, H.old
row, table = H.row, H.table
ROOT = HERE.parent / "results/t717"
MUTATE = next((a.split("=", 1)[1] for a in ARGS if a.startswith("--mutate=")), "")
SEED, TRIALS, HITS, DRAWS = 717, 20, 16, 200
SHIFT = {"A": .23, "B": .13}
HANDS = ("1", "2", "3", "5")
PRIMARY = (("ZL3b-A", "1"), ("ZL3b-B", "2"), ("ZL3b-B", "3"))
DECISIVE = ("ZL3b",)


def planted(words, delta, sd):
    return [*words[:-1], words[-1] + (-1 if MUTATE == "minus" else 1) * delta * sd]


def detected(lo):
    return lo >= 0 if MUTATE == "zero" else lo > 0


def enough(hits):
    return hits >= (15 if MUTATE == "cut" else HITS)


def decide(intervals):
    """Intervals of the testable decisive hands."""
    if len(intervals) < 2:
        return "untestable"
    above = sum(detected(lo) for lo, hi in intervals)
    if above == len(intervals):
        return "shared"
    if above == 1:
        return "one hand's"
    return "mixed"


def cell_of(records, headers, lang, hand):
    if MUTATE == "pool":
        return [r for r in records if headers[r[0]][1] == hand]
    return H.subset(records, headers, lang, hand)


def by_section(records, info, section):
    return [r for r in records if info[r[0]]["section"] == section]


def fixture():
    H.fixture(None)
    hdr = {"u": ("A", "2"), "v": ("B", "2"), "w": ("B", None), "x": ("A", "1")}
    if cell_of(["u", "v", "w", "x"], hdr, "B", "2") != ["v"] or cell_of(["u", "v", "w", "x"], hdr, "A", "2") != ["u"]:
        raise ValueError("cell grouping fixture differs")
    info = {"u": {"section": "H"}, "v": {"section": "P"}, "x": {"section": "H"}}
    if by_section(["u", "v", "x"], info, "H") != ["u", "x"]:
        raise ValueError("section grouping fixture differs")
    toy = [4, 5, 3, 4]
    if not isclose(old.d(planted(toy, .23, 2), 2) - old.d(toy, 2), .23):
        raise ValueError("plant shift fixture differs")
    if detected(0) or not detected(1e-9) or enough(15) or not enough(16):
        raise ValueError("detection fixture differs")
    a, b, c = (.1, .5), (-.1, .5), (-.5, -.1)
    cases = [decide(v) for v in ([a], [a, a], [a, b], [a, b, c], [b, c], [a, a, b], [(0, .5), a], [a, a, a])]
    if cases != ["untestable", "shared", "one hand's", "one hand's", "mixed", "mixed", "one hand's", "shared"]:
        raise ValueError(f"decision fixture differs: {cases}")
    if SHIFT != {"A": .23, "B": .13}:
        raise ValueError("shift fixture differs")


def assemble(repo, dl):
    """{(reading-language, hand): (main, final, sd)}, pooled lines, headers, section info, omissions."""
    path = repo / "voynich_20261028/data/ZL3b-n.txt"
    headers = {page: (lang, hand) for _, page, hand, lang in hands.paragraphs(path)}
    info = page_info(path)
    ready, pooled, omitted = {}, {}, []
    for key, blocks in old.lines.voynich(repo, dl):
        main, final, c = old.lines.collect(blocks, False)
        prior.check_old((key, c["all"], c["empty"], c["split"], c["unknown"], c["short"], len(final), len(main)))
        pooled[key] = main, final
        n = m = 0
        for h in HANDS:
            sample = cell_of(main, headers, key[-1], h)
            last = cell_of(final, headers, key[-1], h)
            n += len(sample)
            m += len(last)
            ready[key, h] = sample, last, pstdev(x for r in sample for x in r[1]) if sample else None
        omitted.append((key, len(main), len(final), n, m, len(main) - n, len(final) - m))
    return ready, pooled, headers, info, omitted


def trials(final, sd, delta, rng):
    pages = [r[0] for r in final]
    rows = [sorted(r[1]) for r in final]
    false, hits, lows = 0, 0, []
    for _ in range(TRIALS):
        shuf = [w.copy() for w in rows]
        for w in shuf:
            rng.shuffle(w)
        before = fmean(old.d(w, sd) for w in shuf)
        _, lo0, _ = old.page_ci(pages, [old.d(w, sd) for w in shuf])
        false += detected(lo0)
        after, lo, _ = old.page_ci(pages, [old.d(planted(w, delta, sd), sd) for w in shuf])
        if not isclose(after - before, delta, abs_tol=1e-12):
            raise ValueError("planted shift differs")
        hits += detected(lo)
        lows.append(lo)
    return false, hits, lows


def calibrate(ready):
    pooled_z, worst = [], 0
    table("Calibration on paragraph-final lines", "Reading Hand Pages Lines Word-SD Null-SD Mean Variance Mean-in-SE")
    for (key, h), (main, final, sd) in ready.items():
        if not final or sd is None:
            continue
        rows = [sorted(r[1]) for r in final]
        sigma = prior.exact(rows, sd, "")
        rng = Random(SEED)
        z = []
        for _ in range(DRAWS):
            vals = []
            for source in rows:
                w = source.copy()
                rng.shuffle(w)
                vals.append(old.d(w, sd))
            z.append(fmean(vals) / sigma)
        pooled_z.extend(z)
        score = fmean(z) * sqrt(len(z))
        worst = max(worst, abs(score))
        row(key, h, len(set(r[0] for r in final)), len(final), f"{sd:.5f}", f"{sigma:.7f}",
            f"{fmean(z):+.6f}", f"{pvariance(z):.6f}", f"{score:+.5f}")
    center, spread = fmean(pooled_z), pvariance(pooled_z)
    print(f"\n{len(pooled_z)} draws. Mean {center:+.6f}, variance {spread:.6f}, maximum absolute text mean in SE {worst:.5f}.")
    return prior.passes(center, spread, worst)


def gate(ready, groups):
    """Gate text for every cell and every section group, plus {id: testable}."""
    buf = StringIO()
    ok, status = True, {}
    with redirect_stdout(buf):
        ok = calibrate(ready)
        print("Cells with no continuing lines, so no word SD, are left out: " + (", ".join(
            f"{k} hand {h} ({len(v[1])} final lines)" for (k, h), v in ready.items() if v[2] is None) or "none") + ".\n")
        table("Frozen recovery list", "Reading Hand Group Pages Lines Planted Trials Unplanted-detected Min-lower Max-lower Detections Status")
        for gid, (key, h, sec, final, sd) in groups.items():
            delta = SHIFT[key[-1]]
            if len(final) < 2 or len(set(r[0] for r in final)) < 2:
                row(key, h, sec, len(set(r[0] for r in final)), len(final), f"{delta:+.2f}", 0, "-", "-", "-", 0, "untestable")
                status[gid] = False
                continue
            false, hits, lows = trials(final, sd, delta, Random(SEED))
            status[gid] = enough(hits)
            row(key, h, sec, len(set(r[0] for r in final)), len(final), f"{delta:+.2f}", TRIALS, false,
                f"{min(lows):+.6f}", f"{max(lows):+.6f}", hits, "testable" if status[gid] else "untestable")
    return buf.getvalue(), ok, status


def groups_of(ready, headers, info):
    """Cells (section '*') and, beside, each cell's section groups with at least 20 final lines."""
    out = {}
    ready = {k: v for k, v in ready.items() if v[2] is not None}
    for (key, h), (main, final, sd) in ready.items():
        out[f"{key}|{h}|*"] = (key, h, "*", final, sd)
    for (key, h), (main, final, sd) in ready.items():
        for sec in sorted({info[r[0]]["section"] for r in final}):
            sub = by_section(final, info, sec)
            if len(sub) >= 20:
                out[f"{key}|{h}|{sec}"] = (key, h, sec, sub, sd)
    return out


def estimate(final, sd):
    return old.page_ci([r[0] for r in final], [old.d(r[1], sd) for r in final])


def measure(groups, status, ready):
    md, rows_by = [], {}
    md.append("")
    table("Paragraph-final D by cell", "Reading Hand Group Gate Pages Lines Mean Low High Null-SD Mean/null-SD Above-zero")
    for gid, (key, h, sec, final, sd) in groups.items():
        if not final:
            continue
        sigma = prior.exact([r[1] for r in final], sd, "")
        avg, lo, hi = estimate(final, sd)
        rows_by[gid] = (avg, lo, hi)
        row(key, h, sec, "pass" if status[gid] else "fail", len(set(r[0] for r in final)), len(final),
            f"{avg:+.6f}", f"{lo:+.6f}", f"{hi:+.6f}", f"{sigma:.7f}", f"{avg / sigma:+.4f}", "yes" if detected(lo) else "no")
    ivs, calls = {}, {}
    for reading in ("ZL3b", "IT2a", "GC2a"):
        ivs[reading] = [rows_by[f"{k}|{h}|*"][1:] for k, h in
                        ((f"{reading}-A", "1"), (f"{reading}-B", "2"), (f"{reading}-B", "3"))
                        if status.get(f"{k}|{h}|*") and f"{k}|{h}|*" in rows_by]
        calls[reading] = decide(ivs[reading])
    print()
    for reading, c in calls.items():
        print(f"Decision for {reading} (hands 1 in A, 2 and 3 in B; {len(ivs[reading])} testable) - {c}" + (" (primary)." if reading == "ZL3b" else " (beside)."))
    return calls


def main(repo, dl, phase):
    fixture()
    if phase == "fixture":
        print("fixture ok")
        return
    ready, pooled, headers, info, omitted = assemble(repo, dl)
    groups = groups_of(ready, headers, info)
    inv = StringIO()
    with redirect_stdout(inv):
        table("Line inventory", "Reading Main Final Main-assigned Final-assigned Main-omitted Final-omitted")
        for r in omitted:
            row(*r)
    text, ok, status = gate(ready, groups)
    if not ok:
        raise SystemExit("calibration failed")
    ROOT.mkdir(parents=True, exist_ok=True)
    frozen = ROOT / "gate.md"
    if phase == "gate":
        frozen.write_text(inv.getvalue() + "\n" + text)
        print(inv.getvalue() + "\n" + text, end="")
        return
    committed = frozen.read_text()
    if committed != inv.getvalue() + "\n" + text + ("changed" if MUTATE == "freeze" else ""):
        raise ValueError("frozen gate changed")
    H.verify(pooled, "")
    out = StringIO()
    with redirect_stdout(out):
        print("# T717 · Paragraph-final words by hand\n")
        calls = measure(groups, status, ready)
    (ROOT / "scores.md").write_text(out.getvalue())
    (ROOT / "calls.txt").write_text("\n".join(f"{k} {v}" for k, v in calls.items()) + "\n")
    print(out.getvalue(), end="")


if __name__ == "__main__":
    phase = next((a for a in ARGS[5:] if not a.startswith("--")), "score")
    main(Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), phase)
