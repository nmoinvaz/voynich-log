"""Exploratory, written after the counts: the page jackknife with one set of draws shared by all
replicates, so the standard error holds page-to-page spread and no redraw noise."""
import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1347_convention as C  # noqa: E402


def shared(paras, blocks, rng, draws):
    """[[mi_z, same_z] of all pages, then of all pages but each block]."""
    paras = sorted(paras, key=lambda u: blocks[u[0]])
    table = C.Table(paras, {})
    edges = [0]
    for b in range(C.BLOCKS):
        edges.append(edges[-1] + sum(len(line) - 1 for u in paras if blocks[u[0]] == b for line in u[1]))
    observed = list(map(C.add, table.x, map(table.y.__getitem__, table.b)))
    table.score = list
    f = C.FLOG.__getitem__

    def scores(codes):
        parts = [Counter(codes[edges[b]:edges[b + 1]]) for b in range(C.BLOCKS)]
        total = Counter(codes)
        s = sum(map(f, total.values()))
        same = sum(total.get(k, 0) for k in table.same)
        out = [(s, same)]
        for part in parts:
            out.append((s + sum(f(total[k] - n) - f(total[k]) for k, n in part.items()),
                        same - sum(part.get(k, 0) for k in table.same)))
        return out

    obs = scores(observed)
    null = [scores(table.own_draw(rng)) for _ in range(draws)]
    out = []
    for i, o in enumerate(obs):
        row = []
        for half in (0, 1):
            values = [d[i][half] for d in null]
            mean = sum(values) / draws
            sd = (sum((v - mean) ** 2 for v in values) / draws) ** .5
            row.append((o[half] - mean) / sd)
        out.append(row)
    return out


def contrast(a, b, half):
    o = [(a["A"][i][half] + a["B"][i][half]) / 2 for i in range(C.BLOCKS + 1)]
    j = [(b["A"][i][half] + b["B"][i][half]) / 2 for i in range(C.BLOCKS + 1)]
    change = j[0] - o[0]
    se = C.jack_se(change, [y - x for x, y in zip(o[1:], j[1:])])
    return {"as_read": o[0], "joined": j[0], "change": change, "se": se, "ratio": change / se}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", type=Path, required=True)
    ap.add_argument("--table", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--draws", type=int, default=1000)
    ap.add_argument("--copy-draws", type=int, default=500)
    args = ap.parse_args()
    table = json.loads(args.table.read_text())["GC"]
    text = {"ZL": (args.data / "ZL3b-n.txt").read_text(encoding="utf-8").splitlines(),
            "GC2a": [C.render(raw, table) for raw in
                     (args.data / "GC2a-n.txt").read_text(encoding="utf-8").splitlines()]}
    sections = {(r, h): C.parse(text[r], h)[0] for r in C.READINGS for h in C.HOW}
    pages = dict.fromkeys(u[0] for r in C.READINGS for l in C.LANGS for u in sections[r, "original"][l])
    blocks = {page: i % C.BLOCKS for i, page in enumerate(pages)}

    def measure(paras, key, draws):
        return {l: shared(paras[l], blocks, random.Random(f"t1347x|{key}|{l}"), draws) for l in C.LANGS}

    result = {"draws": args.draws, "copy_draws": args.copy_draws}
    for reading in C.READINGS:
        read = measure(sections[reading, "original"], f"{reading}|original", args.draws)
        joined = measure(sections[reading, "all"], f"{reading}|all", args.draws)
        rows = {name: contrast(read, joined, h) for h, name in enumerate(C.HALVES)}
        print(reading, rows, flush=True)
        copies = []
        for c in range(C.COPIES):
            paras, _ = C.parse(text[reading], "random", random.Random(f"754|{reading}|{c}"))
            got = measure(paras, f"{reading}|copy|{c}", args.copy_draws)
            copies.append({name: contrast(read, got, h) for h, name in enumerate(C.HALVES)})
            print(reading, "copy", c + 1, flush=True)
        within = {n: sum(abs(x[n]["change"]) <= x[n]["se"] for x in copies) for n in C.HALVES}
        print(reading, "random copies within 1 SE", within, flush=True)
        result[reading] = {"rows": rows, "copies": copies, "within": within}
    args.out.write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
