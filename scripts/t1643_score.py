"""T1643: controls and score. The rules are in results/t1643/plan.md.

Usage: t1643_score.py pos|neg|score DL OUTDIR FILE
"""
import json, random, re, sys
from pathlib import Path

import t1643_lib as M

PAGE = re.compile(r"f(\d+)([rv])")


def control(kind, cells, name):
    groups, keep = M.twin_groups(name), M.scored(cells)
    draws = []
    for i in range(M.DRAWS):
        rng = random.Random(f"1643-{name}-{kind}-{i}")
        copy = M.planted(keep, rng, groups) if kind == "pos" else M.L.shuffled(keep, rng)
        r = M.score(copy)
        draws.append(dict(draw=i, ratio=r["ratio"], p=r["p"], below_alpha=r["p"] < M.ALPHA))
        print(name, kind, i, round(r["ratio"], 4), round(r["p"], 5), flush=True)
    hits = sum(d["below_alpha"] for d in draws)
    met = hits >= 18 if kind == "pos" else hits <= 1
    return dict(file=name, control=kind, below_alpha=hits, bar="at least 18" if kind == "pos" else "at most 1",
                met=met, draws=draws)


def leans(cells):
    """page -> (e tokens minus expected) over its standard deviation, from the groups with an e form."""
    sums = {}
    for _, pages in M.scored(cells):
        total = sum(sum(c) for _, c in pages)
        q = sum(c[0] for _, c in pages) / total
        for page, c in pages:
            s = sums.setdefault(page, [0.0, 0.0])
            s[0] += c[0] - sum(c) * q
            s[1] += sum(c) * q * (1 - q)
    return {page: d / v ** .5 for page, (d, v) in sorted(sums.items()) if v > 0}


def agreement(cells, meta):
    """Mean distance between the leans of paired pages against leans reshuffled within their stratum."""
    lean = leans(cells)
    pages = list(lean)
    blocks, where = {}, {}
    for i, page in enumerate(pages):
        blocks.setdefault(tuple(meta[page].get(f, "?") for f in "ILH"), []).append(i)
        m = PAGE.fullmatch(page)
        if m: where[i] = (int(m[1]), (meta[page].get("Q"), meta[page].get("B")))
    stratum = {i: k for k, ids in blocks.items() for i in ids}
    every = [(i, j) for i in where for j in where if i < j]
    kinds = {"leaf": [(i, j) for i, j in every if where[i][0] == where[j][0]],
             "bifolium": [(i, j) for i, j in every if where[i][0] != where[j][0] and where[i][1] == where[j][1]]}
    out, values = {}, [lean[p] for p in pages]
    for kind, both in kinds.items():
        pairs = [(i, j) for i, j in both if stratum[i] == stratum[j]]
        if not pairs: continue
        rng, order = random.Random(M.SEED), list(range(len(pages)))
        mean = lambda: sum(abs(values[order[i]] - values[order[j]]) for i, j in pairs) / len(pairs)
        obs, hits, total = mean(), 0, 0.0
        for _ in range(M.PERMS):
            for ids in blocks.values():
                moved = ids[:]
                rng.shuffle(moved)
                for i, j in zip(ids, moved): order[i] = j
            x = mean()
            total += x
            hits += x <= obs + 1e-12
        out[kind] = dict(pairs=len(pairs), cross_stratum_left_out=len(both) - len(pairs), distance=obs,
                         random_distance=total / M.PERMS, p=(1 + hits) / (1 + M.PERMS))
    return out


def decide(r):
    if r["pages"] < M.MIN_PAGES: return "undecided"
    if r["p"] < .01: return "supported"
    if r["p"] > .05: return "refuted"
    return "mixed"


def histogram(values, width=.01):
    counts = {}
    for v in values:
        counts[int(v / width)] = counts.get(int(v / width), 0) + 1
    return [[round(i * width, 2), n] for i, n in sorted(counts.items())]


def main(mode, dl, out, name):
    meta, words = M.T.words(dl, name)
    cells = M.cells_of(meta, words, M.twin_groups(name))
    if mode in ("pos", "neg"):
        result = control(mode, cells, name)
    else:
        result = M.score(cells, keep=True)
        null = sorted(result.pop("null"))
        result.update(file=name, pages_eligible=len(M.pages_of(cells)), verdict=decide(result),
                      null=dict(median=null[M.PERMS // 2], q95=null[int(M.PERMS * .95)],
                                q99=null[int(M.PERMS * .99)], max=null[-1], counts=histogram(null)),
                      agreement=agreement(cells, meta))
        print(name, result["verdict"], result["ratio"], result["p"])
    Path(out, f"{mode}_{name}.json").write_text(json.dumps(result, indent=1) + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
