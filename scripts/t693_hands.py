"""Assign eligible lines to scribes by the ZL headers, then gate on shuffled lines."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from math import isclose, sqrt
from pathlib import Path
from random import Random
from statistics import fmean, pstdev, pvariance
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t667_length as prior
import t668_hands as hands
from t667_length import old, row, table

ROOT = Path(__file__).resolve().parents[1] / "results/t693"
GROUPS = {"A": ("1",), "B": ("2", "3", "5")}


def subset(records, headers, sec, hand):
    return [r for r in records if headers[r[0]] == (sec, hand)]


def planted(words, scale, mutation):
    delta = .12 if mutation == "sign" else -.12
    return [*words[:-1], words[-1]+delta*scale]


def enough(hits):
    return hits >= 16


def decide(intervals):
    if len(intervals) < 2:
        return "untestable"
    below = sum(hi < 0 for lo, hi in intervals)
    if below == len(intervals):
        return "shared"
    if below == 1 and all(lo <= 0 for lo, hi in intervals):
        return "one hand's"
    return "mixed"


def fixture(mutation):
    prior.fixtures(mutation)
    hands.fixture()
    hdr = {"u": ("A", "2"), "v": ("B", "2"), "w": ("B", None)}
    if subset(["u", "v", "w"], hdr, "B", "2") != ["v"]:
        raise ValueError("section grouping failed")
    toy = [4, 5, 3, 4]
    if not isclose(old.d(planted(toy, 2, mutation), 2), -.12):
        raise ValueError("plant sign failed")
    if enough(15) or not enough(15 if mutation == "cut" else 16):
        raise ValueError("recovery threshold failed")
    a, b, c = (-2, -1), (-2, -.1 if mutation == "zero" else 0), (1, 2)
    if ([decide(v) for v in ([a], [a, a], [a, b], [a, c], [b, b], [a, a, b])]
            != ["untestable", "shared", "one hand's", "mixed", "mixed", "mixed"]):
        raise ValueError("hand decision fixture failed")


def calibration(main, sd, mutation):
    pages = [r[0] for r in main]
    rows = [sorted(r[1]) for r in main]
    sigma = prior.exact(rows, sd, mutation)
    rng = Random(663)
    draws, highs, false = [], [], 0
    for i in range(prior.N):
        shuffled = [w.copy() for w in rows]
        for w in shuffled:
            rng.shuffle(w)
        values = [old.d(w, sd) for w in shuffled]
        before = fmean(values)
        draws.append(before/sigma)
        if i < 20:
            false += int(old.page_ci(pages, values)[2] < 0)
            shifts = [old.d(planted(w, sd, mutation), sd) for w in shuffled]
            after, _, upper = old.page_ci(pages, shifts)
            if not isclose(after-before, -.12, abs_tol=1e-12):
                raise ValueError("planted D shift failed")
            highs.append(upper)
    return draws, sigma, false, highs


def screen(repo, dl, mutation):
    path = repo / "voynich_20261028/data/ZL3b-n.txt"
    headers = {page: (lang, hand) for _, page, hand, lang in hands.paragraphs(path)}
    pooled, ready = {}, {}
    table("Line inventory", "Reading Main Final Main-assigned Final-assigned Main-omitted Final-omitted")
    for key, blocks in old.lines.voynich(repo, dl):
        main, final, c = old.lines.collect(blocks, False)
        prior.check_old((key, c["all"], c["empty"], c["split"], c["unknown"], c["short"], len(final), len(main)))
        pooled[key] = main, final
        section = key[-1]
        n = m = 0
        for h in GROUPS[section]:
            sample = subset(main, headers, section, h)
            last = subset(final, headers, section, h)
            n += len(sample)
            m += len(last)
            ready[key, h] = sample, last, pstdev(x for r in sample for x in r[1])
        row(key, len(main), len(final), n, m, len(main)-n, len(final)-m)
    table("Calibration on continuing lines", "Reading Hand Pages Lines Final Word-SD Null-SD Mean Variance Mean-in-SE")
    all_z, worst, gates = [], 0, {}
    for (key, h), (main, final, sd) in ready.items():
        z, sigma, false, upper = calibration(main, sd, mutation)
        all_z.extend(z)
        score = fmean(z)*sqrt(len(z))
        worst = max(worst, abs(score))
        row(key, h, len(set(r[0] for r in main)), len(main), len(final), f"{sd:.5f}", f"{sigma:.7f}",
            f"{fmean(z):+.6f}", f"{pvariance(z):.6f}", f"{score:+.5f}")
        gates[key, h] = sigma, false, upper, sum(int(x < 0) for x in upper)
    center, spread = fmean(all_z), pvariance(all_z)
    print(f"\n{len(all_z)} draws. Mean {center:+.6f}, variance {spread:.6f}, maximum absolute text mean in SE {worst:.5f}.")
    table("Frozen recovery list", "Reading Hand Trials Unplanted-negative Min-upper Max-upper Detections Status")
    for (key, h), (_, false, upper, hits) in gates.items():
        row(key, h, len(upper), false, f"{min(upper):+.6f}", f"{max(upper):+.6f}", hits,
            "testable" if enough(hits) else "untestable")
    return ready, pooled, gates, len(all_z) == 2400 and prior.passes(center, spread, worst)


def estimate(sample, sd):
    return old.page_ci([r[0] for r in sample], [old.d(r[1], sd) for r in sample])


def verify(pooled, mutation):
    records = (ROOT.parent / "t667/tables.md").read_text().splitlines()
    for key, (main, final) in pooled.items():
        sd = pstdev(x for r in main for x in r[1])
        for label, sample in (("Main", main), ("Final", final)):
            avg, low, high = estimate(sample, sd)
            if mutation == "pooled":
                avg += .01
            if f"| {key} | {label} | {len(sample)} | {avg:+.5f} | {low:+.5f} | {high:+.5f} |" not in records:
                raise ValueError(f"pooled T667 contrast changed for {key}")


def measure(ready, gates):
    intervals = []
    for index, title in enumerate(("Continuing lines", "Paragraph ends")):
        table(title, "Reading Hand Main-gate Pages Lines Mean Low High Null-SD Mean/null-SD")
        for (key, h), (main, last, sd) in ready.items():
            sample = (main, last)[index]
            sigma = prior.exact([r[1] for r in sample], sd, "")
            avg, lo, hi = estimate(sample, sd)
            testable = enough(gates[key, h][-1])
            row(key, h, "pass" if testable else "fail", len(set(r[0] for r in sample)), len(sample),
                f"{avg:+.6f}", f"{lo:+.6f}", f"{hi:+.6f}", f"{sigma:.7f}", f"{avg/sigma:+.4f}")
            if not index and key == "ZL3b-B" and testable:
                intervals.append((lo, hi))
    print(f"\nDecision for ZL B — {decide(intervals)}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--gate", action="store_true")
    parser.add_argument("--mutate", choices=("hands", "cut", "zero", "freeze", "pooled", "sign", "variance"))
    args = parser.parse_args(sys.argv[5:])
    fixture(args.mutate)
    buf = StringIO()
    with redirect_stdout(buf):
        ready, pooled, gates, ok = screen(Path(sys.argv[1]), Path(sys.argv[4]), args.mutate)
    frozen = buf.getvalue()
    if args.gate:
        print(frozen, end="")
    if not ok:
        raise SystemExit("calibration failed")
    if not args.gate:
        if args.mutate == "freeze":
            frozen += "changed"
        if not (ROOT / "plan.md").read_text().endswith(frozen):
            raise ValueError("frozen list changed")
        verify(pooled, args.mutate)
        print("# T693 · Last words by hand")
        measure(ready, gates)
