"""T1632: controls and score. The rules are in results/t1632/plan.md.

Usage: t1632_score.py pos|neg|score DL OUTDIR FILE
"""
import json, random, re, sys
from pathlib import Path

import t1632_lib as L

PAGE = re.compile(r"f(\d+)([rv])")


def control(kind, strata, name):
    build = L.planted if kind == "pos" else L.shuffled
    draws = []
    for i in range(L.DRAWS):
        r = L.score(build(strata, random.Random(f"1632-{name}-{kind}-{i}")))
        draws.append(dict(draw=i, ratio=r["ratio"], p=r["p"], below_alpha=r["p"] < L.ALPHA))
        print(name, kind, i, round(r["ratio"], 4), round(r["p"], 5), flush=True)
    hits = sum(d["below_alpha"] for d in draws)
    met = hits >= 18 if kind == "pos" else hits <= 1
    return dict(file=name, control=kind, below_alpha=hits, bar="at least 18" if kind == "pos" else "at most 1",
                met=met, draws=draws)


def pairs_of(strata):
    """Facing pages and leaf sides among eligible pages, as index pairs within one stratum. Panel pages are left out."""
    where, shares = {}, []
    for s, (_, pages) in enumerate(strata):
        for page, c in pages:
            m = PAGE.fullmatch(page)
            if m: where[int(m[1]), m[2]] = (s, len(shares))
            shares.append([x / sum(c) for x in c])
    out = {}
    for kind, (side, step, other) in dict(leaf=("r", 0, "v"), facing=("v", 1, "r")).items():
        both = [(where[n, side], where[n + step, other]) for n, s in sorted(where)
                if s == side and (n + step, other) in where]
        out[kind] = dict(cross_stratum=sum(a[0] != b[0] for a, b in both),
                         pairs=[(a[1], b[1]) for a, b in both if a[0] == b[0]])
    return out, shares


def agreement(strata):
    """Mean total variation distance of each kind of pair against pages reshuffled within their stratum."""
    kinds, shares = pairs_of(strata)
    blocks, a = [], 0
    for _, pages in strata:
        blocks.append(list(range(a, a + len(pages))))
        a += len(pages)

    def mean(order, pairs):
        return sum(sum(abs(x - y) for x, y in zip(shares[order[i]], shares[order[j]])) / 2 for i, j in pairs) / len(pairs)

    rng = random.Random(L.SEED)
    order = list(range(len(shares)))
    obs = {k: mean(order, v["pairs"]) for k, v in kinds.items() if v["pairs"]}
    hits, total = dict.fromkeys(obs, 0), dict.fromkeys(obs, 0.0)
    for _ in range(L.PERMS):
        for block in blocks:
            moved = block[:]
            rng.shuffle(moved)
            for i, j in zip(block, moved): order[i] = j
        for k in obs:
            x = mean(order, kinds[k]["pairs"])
            total[k] += x
            hits[k] += x <= obs[k] + 1e-12
    return {k: dict(pairs=len(kinds[k]["pairs"]), cross_stratum_left_out=kinds[k]["cross_stratum"], distance=obs[k],
                    random_distance=total[k] / L.PERMS, p=(1 + hits[k]) / (1 + L.PERMS)) for k in obs}


def decide(r):
    if r["pages"] < L.MIN_PAGES: return "undecided"
    if r["p"] < .01: return "supported"
    if r["p"] > .05: return "refuted"
    return "mixed"


def main(mode, dl, out, name):
    strata = L.load(dl, name)
    if mode in ("pos", "neg"):
        result = control(mode, strata, name)
    else:
        result = L.score(strata, keep=True)
        null = sorted(result.pop("null"))
        result.update(file=name, pages_eligible=sum(len(p) for _, p in strata), verdict=decide(result),
                      null=dict(median=null[L.PERMS // 2], q95=null[int(L.PERMS * .95)], q99=null[int(L.PERMS * .99)],
                                max=null[-1], counts=histogram(null)),
                      agreement=agreement(strata))
        two = L.score(L.load(dl, name, vowels="eo"), k=2)
        two.pop("strata")
        result["two_vowels_not_deciding"] = two
        print(name, result["verdict"], result["ratio"], result["p"])
    Path(out, f"{mode}_{name}.json").write_text(json.dumps(result, indent=1) + "\n")


def histogram(values, width=.01):
    counts = {}
    for v in values:
        counts[int(v / width)] = counts.get(int(v / width), 0) + 1
    return [[round(i * width, 2), n] for i, n in sorted(counts.items())]


if __name__ == "__main__":
    main(*sys.argv[1:])
