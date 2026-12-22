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


if __name__ == "__main__":
    mode = sys.argv[5]
    fault = next((a[9:] for a in sys.argv if a.startswith("--mutate=")), "")
    fixtures(fault)
    if mode == "gate":
        gate(Path(sys.argv[1]), Path(sys.argv[4]), sys.argv[6:] or ["ZL3b", *KEYS])
    elif mode != "fixture":
        raise ValueError(mode)
