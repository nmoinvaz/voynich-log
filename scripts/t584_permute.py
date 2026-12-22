"""T584 exploratory: page-label permutation test for hand pairs, which has no repeated pages. Plan: results/t584/plan.md (exploratory).
Usage: python3 -P -B -u t584_permute.py REPO BIBLES WORK DL OUTDIR (results/t584)"""
import json, sys
from pathlib import Path
import numpy as np
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t584_hands_coupling as T  # noqa: E402

PERMS, SEED = 2000, 5842


def pair_units(a, b):
    """One unit holding the pages of a then b, with the page counts to split it again."""
    u = T.Unit.__new__(T.Unit); u.__dict__.update(a.__dict__)
    u.pages = a.pages + b.pages
    u.M = np.vstack([a.M, b.M]); u.X, u.Y = a.X + b.X, a.Y + b.Y
    return u


def stats(u, idx, rng):
    return {"edge": u.edge(idx, rng), "split": u.split(u.counts(idx))}


if __name__ == "__main__":
    repo, dl, out = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5])
    mx.setup(repo, dl); info, lines, order, glyph, _ = T.load(repo, dl)
    units = T.hand_units(info, lines, order, glyph)[0]
    # all units share one vocabulary so counts line up
    allp = [p for u in units.values() for p in u.pages]; whole = T.Unit("all", allp, lines, glyph)
    row = {p: i for i, p in enumerate(whole.pages)}
    res, md = {}, ["### Exploratory: permutation of page labels between two hands", "",
                   f"{PERMS} permutations of which pages belong to which hand, pages dealt to the first group until it holds the first hand's token count (split share moves with size, so page counts are not kept). Two-sided p on the difference of the two hands' values.", "",
                   "| Pair | Measure | Difference | Null 5th-95th | p |", "|---|---|---:|---|---:|"]
    for a, b in (("2 B", "3 B"), ("1 A", "2 B")):
        ia = np.array([row[p] for p in units[a].pages]); ib = np.array([row[p] for p in units[b].pages]); pool = np.concatenate([ia, ib])
        ptok = whole.M.sum(1); ta = int(ptok[ia].sum())
        rng = np.random.default_rng([SEED, len(ia), len(ib)]); sa, sb = stats(whole, ia, rng), stats(whole, ib, rng)
        obs = {m: sa[m] - sb[m] for m in sa}; null = {m: [] for m in sa}
        for _ in range(PERMS):
            perm = rng.permutation(pool); k = int(np.searchsorted(np.cumsum(ptok[perm]), ta)) + 1
            x, y = stats(whole, perm[:k], rng), stats(whole, perm[k:], rng)
            for m in null: null[m].append(x[m] - y[m])
        res[f"{a} vs {b}"] = {}
        for m in null:
            n = np.array(null[m]); p = (1 + int((np.abs(n) >= abs(obs[m])).sum())) / (PERMS + 1)
            res[f"{a} vs {b}"][m] = {"diff": obs[m], "null": [float(np.percentile(n, 5)), float(np.percentile(n, 95))], "p": p}
            f = "{:+.3f}" if m == "edge" else "{:+.1%}"
            md.append(f"| {a} minus {b} | {m} | {f.format(obs[m])} | {f.format(np.percentile(n, 5))} to {f.format(np.percentile(n, 95))} | {p:.4f} |")
    (out / "permute.json").write_text(json.dumps(res, indent=1) + "\n"); (out / "permute.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
