"""T635. Repeat T586 within paragraphs using the original list of directed pairs."""
from itertools import permutations
from math import factorial
import json
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t586_openings as original
from nulls_hapax_confirm import lines_from
from t385_common import headers

STORED = Path(__file__).resolve().parents[1] / "results/t586"


def expected(d, mutate=False):
    out = np.zeros((d.G, d.G))
    for pg in np.unique(d.page):
        here = d.page == pg
        upper = np.bincount(d.fg[here], minlength=d.G)
        lower = np.bincount(d.fg[here & (d.pos > 0)], minlength=d.G)
        # The same physical line cannot occupy both positions.
        pairs = np.outer(upper, lower)
        if not mutate:
            pairs -= np.diag(lower)
        out += pairs / here.sum()
    return out


def fixture(mutate):
    for glyphs, starts in (("y", [0]), ("yyt", [0]), ("ktkyy", [0, 2]), ("ttt", [0, 1])):
        rows = [("A", "f1r", [(g,)], i in starts, False) for i, g in enumerate(glyphs)]
        d = original.D("A", rows, {})
        counts = np.zeros((d.G, d.G))
        for order in permutations(range(d.n)):
            for a, b in zip(order, order[1:]):
                if b not in starts:
                    counts[d.ix[glyphs[a]], d.ix[glyphs[b]]] += 1
        if not np.allclose(expected(d, mutate), counts/factorial(d.n), rtol=0, atol=1e-12):
            raise ValueError("short-page enumeration mismatch")


def check(d, obs, null, stats, ref):
    def same(a, b):
        if not abs(a-b) <= 1e-8:
            raise ValueError(f"T586 value differs: {a} vs {b}")

    for key in ("within", "within_diff"):
        for field in ("N", "mi_z"):
            same(stats[key][field], ref[key][field])
    gallows = original.gallows_block(d, obs["all"], null["all"])
    same(gallows["gal>gal"]["oe"], ref["all"]["gallows"]["gal>gal"]["oe"])
    cells, _, total = original.cell_table(d, obs["all"], null["all"])
    best, _ = original.top10(cells, total)
    for cell, saved in zip(best, ref["all"]["top10"], strict=True):
        if (cell["x"], cell["y"]) != (saved["x"], saved["y"]):
            raise ValueError("T586 pair order differs")
        same(cell["oe"], saved["oe"])


def measure(d, ref, baseline):
    obs = d.counts(*d.pairs(d.order()), "F")
    null = d.stack("F", original.NULL, original.SEED)
    stats = {key: original.summarize(obs[key], null[key]) for key in ("within", "within_diff")}
    if baseline:
        check(d, obs, null, stats, ref)
    E, O = expected(d), obs["within"]
    gallows = np.ix_(d.galid, d.galid)
    go, ge = O[gallows].sum(), E[gallows].sum()
    directed = []
    for pair in ref["all"]["top10"]:
        x, y = pair["x"], pair["y"]
        i, j = d.ix[x], d.ix[y]
        directed.append((x, y, O[i,j], E[i,j], O[i,j]/E[i,j], O[j,i]/E[j,i]))
    hits = sum(ratio > 1.3 for *_, ratio, reverse in directed)
    diff = stats["within_diff"]
    z = diff["mi_z"]
    print(f"| {d.lang} | {stats['within']['N']} | {diff['N']} | {diff['mi']:.5f} | "
          f"{diff['mi_null']:.5f} | {z:+.3f} | {go} | {ge:.3f} | {go/ge:.3f} | {hits} |")
    return directed, z, z >= 4 and go/ge < .7 and hits >= 3


def main(repo, mutate):
    fixture(mutate)
    print("# T635 · Adjacent openings within paragraphs\n")
    reference = {lg: json.loads((STORED / f"t586_{lg}.json").read_text())["F"] for lg in "AB"}
    for name in ("ZL3b", "IT2a"):
        path = repo / "voynich_20261028/data" / f"{name}-n.txt"
        rows, hdr = lines_from(path), headers(path)
        print(f"## {name}\n")
        print("| Section | All | Unequal | Unequal MI | Null MI | MI z | Gallows pairs | Expected | O/E | Above 1.3 / 10 |")
        print("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
        results = {lg: measure(original.D(lg, rows, hdr), reference[lg], name == "ZL3b") for lg in "AB"}
        print("\n| Section | Above | Below | Observed | Expected | O/E | Reverse O/E |")
        print("|---|---|---|---:|---:|---:|---:|")
        for lg, (pairs, _, _) in results.items():
            for a, b, o, e, ratio, rev in pairs:
                print(f"| {lg} | {a} | {b} | {o} | {e:.3f} | {ratio:.3f} | {rev:.3f} |")
        print()
    if all(passed for _, _, passed in results.values()):
        print("Replicated.")
    elif all(z < 2 for _, z, _ in results.values()):
        print("Not replicated.")
    else:
        print("Partial.")


if __name__ == "__main__":
    main(Path(sys.argv[1]), "--mutate=self" in sys.argv)
