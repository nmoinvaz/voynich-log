"""T1680: T1675 with each shared word counted in one pair. Method: results/t1680/plan.md.

Usage: t1680.py check | cells|forecast|control|scores|result FILE DL [--count-order] [--out DIR]
"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1675  # noqa: E402
import t1675_counts  # noqa: E402

NAMED_ORDER, COUNT_ORDER = ("t", "ch", "o"), ("ch", "t", "o")
ORDER = NAMED_ORDER
NULL_ARM_SEED = 16803


def assign(index, order):
    """(every word in the one pair that keeps it, the words that sat in two)."""
    kept = {w: [min(v, key=lambda entry: order.index(entry[0]))] for w, v in index.items()}
    return kept, {w: v for w, v in index.items() if len(v) > 1}


def token_counts(dl, name):
    """Mid-line tokens and pages with a score, per pair."""
    index = t1663.twin_index()
    kept, _ = assign(index, ORDER)
    pages = t1663.read_pages(dl, name)
    total, counted, given_up = Counter(), Counter(), Counter()
    for _, _, lines in pages:
        for _, _, words in lines:
            for w in words[1:-1]:
                for pair, _, _ in index.get(w, ()):
                    total[pair] += 1
                    (counted if pair == kept[w][0][0] else given_up)[pair] += 1
    return {"order": list(ORDER), "tokens_shared_kept": dict(total), "tokens_counted": dict(counted),
            "tokens_given_up": dict(given_up), "pages": t1675_counts.summary(pages, kept)}


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design, lay = t1675.committed(dl, name, out)
    table = t1675.getters(t1675.permutations(design, lay), lay["shared"])
    positive = t1675.copies(design, lay, table, t1675.POSITIVE_SEED, t1675.DRAWS, "shared")
    positive["need"] = t1675.NEED
    sd, t1675.SD = t1675.SD, 0.0
    unplanted = t1675.copies(design, lay, table, NULL_ARM_SEED, t1675.DRAWS, "shared")
    t1675.SD = sd
    t1663.dump(out, f"control_{name}.json", {
        "positive": positive, "null_arm_not_deciding": unplanted, "pass": positive["p_below_01"] >= t1675.NEED})


def couple_agreement(z, lay, design):
    """Per two pairs, the pages whose two scores have one sign, over all pages and per language."""
    out = {}
    for (a, b), rows in lay["shared"].items():
        groups = {"all": []}
        for i, j in rows:
            same = z[a][i] * z[b][j] > 0
            language = design["cells"][lay["ids"][a][i]]["language"]
            groups["all"].append(same)
            groups.setdefault(language, []).append(same)
        out[f"{a} {b}"] = {k: {"pages": len(v), "agree": sum(v), "share": sum(v) / len(v)}
                           for k, v in groups.items() if v}
    return out


def run_result(dl, name, out):
    t1675.run_result(dl, name, out)
    design, lay = t1675.committed(dl, name, out)
    z = t1675.scores(design, lay, design["observed"])
    t1663.dump(out, f"agreement_{name}.json", couple_agreement(z, lay, design))


def configure():
    """The issue's changes to T1675: the shared words, the planted SD and the seeds."""
    t1675.split_index = lambda index: assign(index, ORDER)
    t1675.dropped = token_counts
    t1675.SD = 0.6
    t1675.NULL_SEED, t1675.FORECAST_SEED, t1675.POSITIVE_SEED, t1675.BOTH_SEED = 1680, 16801, 16802, 16804


def check():
    t1675.check()
    words = {"chckhy": [("ch", 1, 1), ("t", 0, 0)], "otaiin": [("o", 0, 1), ("t", 1, 1)], "chy": [("ch", 0, 1)]}
    kept, shared = assign(words, NAMED_ORDER)
    assert kept == {"chckhy": [("t", 0, 0)], "otaiin": [("t", 1, 1)], "chy": [("ch", 0, 1)]}
    assert list(shared) == ["chckhy", "otaiin"]
    kept, _ = assign(words, COUNT_ORDER)
    assert kept == {"chckhy": [("ch", 1, 1)], "otaiin": [("t", 1, 1)], "chy": [("ch", 0, 1)]}
    configure()
    single, _ = t1675.split_index(words)
    assert single["otaiin"] == [("t", 1, 1)] and t1675.SD == 0.6 and t1675.NULL_SEED == 1680
    rng = t1675.random.Random(1)
    assert set(t1675.thetas(rng, 3, "shared")["ch"]) != {0.0}
    t1675.SD = 0.0
    assert all(v == [0.0] * 3 for v in t1675.thetas(rng, 3, "shared").values())
    design = {"cells": [{"language": "A"}, {"language": "B"}]}
    lay = {"ids": {"ch": [0, 1]}, "shared": {("ch", "o"): [(0, 0), (1, 1)]}}
    got = couple_agreement({"ch": [1.0, 1.0], "o": [2.0, -1.0]}, lay, design)["ch o"]
    assert got["all"]["agree"] == 1 and got["A"]["share"] == 1 and got["B"]["share"] == 0
    print("t1680 check passed")


def main():
    global ORDER
    args = sys.argv[1:]
    if args == ["check"]:
        return check()
    out = ROOT / "results" / "t1680"
    if "--count-order" in args:
        args.remove("--count-order")
        ORDER, out = COUNT_ORDER, out / "count_order"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    phase, name, dl = args
    configure()
    {"cells": t1675.run_cells, "forecast": t1675.run_forecast, "control": run_control,
     "scores": t1675.run_scores, "result": run_result}[phase](dl, name, out)


if __name__ == "__main__":
    main()
