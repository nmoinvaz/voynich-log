"""Exploratory: gate misses, moves and witnesses above 5% under each other reading.

python3 t1581_variants.py REPO DATA OUTFILE
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1581_clean as clean
import t1581_gate as gate
import t1581_parse as parse

VARIANTS = ("", "split=spacepunct", "interior=notfirst", "vocab_first=False", "cross=True",
            "punct=PSC", "herne_pool=admitted")


def main(repo, data, out):
    rows = []
    for name in VARIANTS:
        opt = gate.options([name] if name else [])
        blocks, screened = gate.run(repo, data, opt)
        misses = sum(g[k] != w[k] for _, g, w in screened for k in gate.FIELDS)
        total, over = 0, []
        for wid in parse.ADMITTED:
            if wid[0] in clean.EXPLICIT_ONLY:
                continue
            pooled = clean.vocabulary(blocks, clean.pool_ids(wid, opt, parse.ADMITTED), opt)
            own = clean.vocabulary(blocks, [wid], opt)
            n = moves = 0
            for _, _, first, prev, line in clean.lines_of(blocks[wid], opt):
                if first:
                    continue
                n += 1
                moves += (clean.slot(clean.decide(wid, prev, line, pooled, opt), line)
                          != clean.slot(clean.decide(wid, prev, line, own, opt), line))
            total += moves
            if moves * 20 > n:
                over.append(wid)
        rows.append((name or "used", misses, total, " ".join(over)))
        print(*rows[-1], flush=True)
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(("reading", "gate_misses", "moves", "over_5pct"))
        w.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:4])
