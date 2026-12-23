"""Exploratory: does the call depend on the path search? Usage: t1481_explore.py REPO OUTFILE"""
import random, sys
from collections import Counter
from pathlib import Path

src = (Path(__file__).parent / "t1481_recount.py").read_text()
# reuse the recount's own functions and set-up, stopping before its checks
body = src.replace("\nmain(sys.argv[1], sys.argv[2])\n", "\n")
body = body.replace("    exact(\"sheets\", 23, n, True)\n", "    return dict(herbal=herbal, units=units, words=words, sizes=sizes, matrices=matrices, stream=stream, fill=fill, neg=neg)\n    exact(\"sheets\", 23, n, True)\n")
body = body.replace("    (out / \"run.txt\")", "    (out / \"unused\")")
ns = {"__name__": "recount"}; exec(compile(body, "t1481_recount", "exec"), ns)


def best(M, seed, starts):
    n = len(M); r = random.Random(seed); b = None
    for _ in range(starts):
        p = list(range(n)); r.shuffle(p); p = ns["improve"](p, M); length = ns["plen"](p, M)
        if b is None or length < b[0] - 1e-12: b = (length, p)
    return b


def main(repo, outfile):
    g = ns["main"](repo, "")
    herbal, units, sizes = g["herbal"], g["units"], g["sizes"]
    halves = [[g["matrices"](g["words"], herbal, h)[0]["cos"] for h in (0, 1)]]
    for run in range(20):
        W = {}
        for i, u in enumerate(herbal):
            W.update(g["fill"](units[u], g["stream"](5000 + 100 * run + i, sum(sizes[k] for k in units[u]), 3000)))
        halves.append([g["matrices"](W, herbal, h)[0]["cos"] for h in (0, 1)])
    log = []
    for starts, seeds in ((50, range(20)), (2000, range(3))):
        calls = Counter()
        for seed in seeds:
            R, lengths = [], []
            for Ms in halves:
                a, b = (best(M, seed, starts) for M in Ms)
                R.append(abs(ns["rho"](a[1], b[1])))
                if not lengths: lengths = [a[0], b[0]]
            hits = sum(x >= R[0] - 1e-12 for x in R[1:]); p = (1 + hits) / 21
            calls["supported" if p < .05 else "refuted"] += 1
            log.append("starts %d seed %d R %.4f hits %d p %.3f negative mean %.3f voynich path lengths %.5f %.5f"
                       % (starts, seed, R[0], hits, p, sum(R[1:]) / 20, *lengths))
        log.append(f"starts {starts} calls {sorted(calls.items())}")
    Path(outfile).write_text("\n".join(log) + "\n")


main(sys.argv[1], sys.argv[2])
