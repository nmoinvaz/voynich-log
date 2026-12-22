"""Power to recover one opening pair at 1.33 times its exact expectation."""
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
import json
from pathlib import Path
from random import Random
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t665_pairs as prior
import t665_load as loader
from t665_pairs import tp, ts, table, row

ROOT = prior.ROOT.parent / "t698"
TARGET = Fraction(133, 100)
KEYS = "F1 D3 H1 H3 H4 H5 H7 H11 H12 H13".split()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def power(paras, ref, means, factor, fault=""):
    rng = Random(658)
    for k, tails in ref.items():
        goal = tp.rounded(means[k] * factor)
        hits = 0
        if goal in tails:
            setup = tp.single_setup(paras, k)
            for _ in range(20):
                text = tp.single_draw(paras, k, goal, setup, rng)
                obs = tp.validate(paras, text, {k: goal}, fault)
                passed, _ = tp.tests(obs, ref)
                hits += k in passed and obs[k] > means[k]
        yield k, goal, hits


def fixtures(fault):
    prior.fixtures(fault)
    tp.check(fault)
    require("Passing manuscripts: " + ", ".join(KEYS) + "." in (prior.ROOT / "plan.md").read_text(),
            "T665 passing list mismatch")
    factor = Fraction(17, 10)
    paras = ["ooqqqyyyssso"] * 15
    means = ts.means(paras)
    ref = tp.profile(paras, [("q", "y"), ("s", "q"), ("y", "s")], means)
    with redirect_stdout(StringIO()):
        expected = tp.power(paras, ref, means)
    actual = {k: n for k, _, n in power(paras, ref, means, factor, fault)}
    require(actual == expected and any(actual.values()), "power loop mismatch")
    scale = TARGET if fault != "rate" else factor
    require(tp.rounded(50 * scale) == 67, "wrong target or tie rule")


def inputs(repo, dl, keys):
    if "ZL3b" in keys:
        tp.gc.shares.old.vx.setup(repo, dl)
        paras = ts.load(repo / "voynich_20261028/data/ZL3b-n.txt")
        means = ts.means(paras)
        require((tp.ROOT / "plan.md").read_text().endswith(ts.listing(means) + "\n"), "ZL eligibility")
        yield "ZL3b", paras, means, [k for k in ts.PAIRS if means[k] >= 5]
    if not set(keys).intersection(KEYS):
        return
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "blind.json"
        with redirect_stdout(StringIO()):
            loader.main(repo, dl, path, True)
        data = json.loads(path.read_text())
    for key in KEYS:
        if key not in keys:
            continue
        entry = data[key]
        prior.inventory(key, entry)
        top, _, paras, means, pairs = prior.setup(entry)
        saved = json.loads((prior.ROOT / "gate" / f"{key}.json").read_text())
        require(saved["clean"] >= 18 and saved["passed"] and saved["classes"] == top
                and saved["listing"] == prior.eligibility(pairs, means), f"{key} gate changed")
        yield key, paras, means, pairs


def gate(repo, dl, keys):
    require(set(keys) <= set(KEYS + ["ZL3b"]), "unknown manuscript")
    for key, paras, means, pairs in inputs(repo, dl, keys):
        print(f"{key} · {len(pairs)} pairs", flush=True)
        ref = tp.profile(paras, pairs, means)
        with (ROOT / "gate" / f"{key}.md").open("w") as out, redirect_stdout(out):
            print(f"# {key} · Single-pair plants at 1.33 times expectation")
            table("Power", "Pair Mean Target Maximum Target-p Detections Pass")
            total = 0
            for k, goal, hits in power(paras, ref, means, TARGET):
                raw = f"{float(ref[k][goal][2]):.9g}" if goal in ref[k] else "unreachable"
                row(tp.label(k), f"{float(means[k]):.6f}", goal, max(ref[k]), raw, hits,
                    "yes" if hits >= 16 else "no")
                out.flush()
                total += hits >= 16
        print(f"{key} · {total} powered", flush=True)


def data_rows(text):
    return [[c.strip() for c in s.split("|")[1:-1]] for s in text.splitlines() if s.startswith("|")][2:]


def saved_gate(key):
    if key == "ZL3b":
        listing = (tp.ROOT / "plan.md").read_text().split("## ZL eligibility list")[1]
    else:
        listing = json.loads((prior.ROOT / "gate" / f"{key}.json").read_text())["listing"]
    pairs = {a+"→"+b: mean for a, b, mean in data_rows(listing)}
    results = data_rows((ROOT / "gate" / f"{key}.md").read_text())
    require([(r[0], r[1]) for r in results] == list(pairs.items()), f"{key} gate is incomplete")
    for _, _, n, m, p, count, passed in results:
        require(0 <= int(count) <= 20 and passed == ("yes" if int(count) >= 16 else "no"), "bad detection count")
        if p == "unreachable":
            require(count == "0", "unreachable plant recovered")
        else:
            require(int(n) <= int(m) and 0 <= float(p) <= 1, "bad probability")
            if float(p) < .05/len(results) - 1e-10:
                require(count == "20", "missed a guaranteed BH call")
            if float(p) > .05:
                require(count == "0", "BH call above .05")
    return results


def freeze(fault):
    print("# Power for a single pair at 1.33 times its expected count\n")
    print("A pair needs 16 detections in 20 trials. A text needs 16 such pairs. ZL is a reference.\n")
    row("Text", "Eligible", "Feasible", "Target p ≤ .05", "Powered", "Status")
    row(*(["---"] * 6))
    keep = []
    for key in ["ZL3b", *KEYS]:
        records = saved_gate(key)
        feasible = [float(r[4]) for r in records if r[4] != "unreachable"]
        count = sum(r[-1] == "yes" for r in records)
        if key != "ZL3b" and count >= 16:
            keep.append(key)
        row(f"[{key}](gate/{key}.md)", len(records), len(feasible), sum(p <= .05 for p in feasible),
            count, "pass" if count >= 16 else "set aside")
    if fault == "freeze":
        print("changed gate")
    return keep


def verdict(excess):
    if len(excess) < 3:
        return "Unpowered"
    if all(n < 3 for n in excess):
        return "Holds"
    if 4 * sum(n >= 7 for n in excess) >= len(excess):
        return "Fails"
    return "Mixed"


def report(repo, dl, fault):
    with redirect_stdout(StringIO()) as buf:
        keep = freeze(fault)
    require(buf.getvalue() == (ROOT / "gate.md").read_text(), "changed gate")
    print("# Original observed results for passing manuscripts\n")
    print("Raw p is twice the smaller inclusive tail, capped at one. Observed columns are from T665.\n")
    counts = []
    for key, _, means, pairs in inputs(repo, dl, keep):
        observed = (prior.ROOT / "observed" / f"{key}.md").read_text().split(f"\n## {key}\n")[1]
        rows = data_rows(observed)
        records = saved_gate(key)
        table(key, "Pair Expected Target Target-p Detected Observed Ratio Raw-p BH-p Call Ratio≥1.33")
        high, excess, powered_high = [], 0, 0
        for k, r, saved in zip(pairs, rows, records, strict=True):
            pair, m, target, _, raw, hits, powered = saved
            require(tp.label(k) == pair == r[0]+"→"+r[1] and m == r[3] == f"{float(means[k]):.6f}",
                    "observed eligibility mismatch")
            ratio = int(r[2]) / Fraction(means[k])
            require(f"{float(ratio):.4f}" == r[4], "observed ratio mismatch")
            excess += r[9] == "yes" and ratio > 1
            if ratio >= TARGET:
                high.append(f"{pair} ({r[7]})")
                powered_high += powered == "yes"
            row(pair, m, target, raw, hits, r[2], r[4], r[7], r[8], r[9], "yes" if ratio >= TARGET else "no")
        counts.append((key, excess, len(high), powered_high, ", ".join(high) or "—"))
    table("Comparison", "Text BH-excess At-least-1.33 Also-powered Pairs-(raw-p)")
    for summary in counts:
        row(*summary)
    print(f"\n**{verdict([r[1] for r in counts])}** · {len(counts)} passing manuscripts.")


if __name__ == "__main__":
    mode = sys.argv[5]
    fault = next((a[9:] for a in sys.argv if a.startswith("--mutate=")), "")
    fixtures(fault)
    if mode != "gate":
        sample = "| x |\n|---|\n| a |"
        require(data_rows(sample) == data_rows(sample.replace("|---|", "| --- |")) == [["a"]],
                "table header mismatch")
        for counts, expected in (([7, 7], "Unpowered"), ([0, 1, 2], "Holds"),
                                 ([0, 0, 7, 0], "Fails"), ([0, 0, 7, 0, 0], "Mixed")):
            require(verdict(counts) == expected, "decision boundary")
    if mode == "gate":
        gate(Path(sys.argv[1]), Path(sys.argv[4]), sys.argv[6:] or ["ZL3b", *KEYS])
    elif mode == "freeze":
        freeze(fault)
    elif mode == "report":
        report(Path(sys.argv[1]), Path(sys.argv[4]), fault)
    elif mode != "fixture":
        raise ValueError(mode)
