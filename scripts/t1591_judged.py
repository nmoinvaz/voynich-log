"""T1591: the recount under T614's conventions, written after the blind counts were committed.

usage: t1591_judged.py OUTDIR real | ctl | t600 | plant FIRST LAST | effects
"""
import json
import math
import random
import re
import sys
import time
from collections import Counter
from functools import lru_cache
from operator import add, itemgetter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1591_count as blind  # noqa: E402

REVIEWED = {"tilde": "join", "words": "letters only", "fros": "drop", "null": "block",
            "seeds": "per plant", "donors": "nearest count"}


def words(text, opt):
    if opt["words"] != "letters only":
        return blind.words(text.replace("<~>", "") if opt["tilde"] == "join" else text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    if opt["tilde"] != "join":
        text = text.replace("<~>", ".")
    text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
    return [w for w in text.split(".") if re.fullmatch("[a-z]+", w)]


def load(opt):
    """{hand: [pages]} in binding order, a page a list of encoded lines."""
    info, lines = {}, {}
    for row in blind.DATA.read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\w+)>\s+<!(.*)>", row)
        if head:
            info[head[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", head[2]))
            continue
        locus = re.match(r"<(f\w+)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", row)
        if not locus or (opt["fros"] == "drop" and not re.fullmatch(r"f\d+[rv]\d?", locus[1])):
            continue
        line = words(locus[3], opt)
        if line:
            lines.setdefault(locus[1], []).append(blind.encode(line))

    def key(name):
        num = re.fullmatch(r"f(\d+)([rv])(\d*)", name)
        rest = (0, int(num[1]), num[2], int(num[3] or 0)) if num else (1, 0, "", 0)
        return (info[name]["Q"], rest)

    return {h: [lines[n] for n in sorted(lines, key=key) if info[n].get("H") == h] for h in "123"}


@lru_cache(maxsize=None)
def permutations(seed, n):
    rng = random.Random(seed)
    return [itemgetter(*rng.sample(range(n), n)) for _ in range(blind.SHUFFLES)]


def block_edge(block, seed=0):
    """Edge MI minus its mean with the second members shuffled over the whole block."""
    left = [a[1] * blind.K for line in block for a in line[:-1]]
    right = [b[0] for line in block for b in line[1:]]
    n, look = len(left), blind.XLOG.__getitem__
    real = sum(map(look, Counter(map(add, left, right)).values()))
    null = 0.0
    for take in permutations(seed, n):
        null += sum(map(look, Counter(map(add, left, take(right))).values()))
    return (real - null / blind.SHUFFLES) / n


def scorer(opt, seed=0):
    if opt["null"] == "block":
        return lambda block: block_edge(block, seed)
    keys = blind.uniforms(seed, 1000)
    return lambda block: blind.edge_excess(block, keys)


def score(pages, size, edge):
    edges = [edge(b) for b in blind.blocks([x for p in pages for x in p], size)]
    return edges, blind.rho(edges)


def pool(pages, draws, rng, edge, size=500):
    order, out = list(pages), []
    for _ in range(draws):
        rng.shuffle(order)
        out.append(score(order, size, edge)[1])
    return out


def p_value(null, observed):
    return (1 + sum(r >= observed - 1e-12 for r in null)) / (1 + len(null))


class Planter:
    def __init__(self, h1, h2, size, opt):
        self.h1, self.size, self.opt = h1, size, opt
        self.donors = {}
        for line in (x for p in h2 for x in p):
            self.donors.setdefault(len(line), []).append(line)
        self.nb = sum(len(x) for p in h1 for x in p) // size
        self.share = [0.5 * i / (self.nb - 1) for i in range(self.nb)]

    def pages(self, rng):
        before, out = 0, []
        for p in self.h1:
            page = []
            for line in p:
                s = self.share[min(before // self.size, self.nb - 1)]
                before += len(line)
                if rng.random() < s:
                    n = len(line)
                    if self.opt["donors"] == "nearest count":
                        line = rng.choice(self.donors[min(self.donors, key=lambda k: (abs(k - n), k))])
                    elif n in self.donors:
                        line = rng.choice(self.donors[n])
                page.append(line)
            out.append(page)
        return out


def skip_word_swap(planter, words2, rng):
    """The draws T600's single-word plant takes from the shared stream."""
    before = 0
    for p in planter.h1:
        for line in p:
            for _ in line:
                s = planter.share[min(before // planter.size, planter.nb - 1)]
                before += 1
                if rng.random() < s:
                    rng.choice(words2)


def t600_plants(h1, h2, opt):
    planter = Planter(h1, h2, 1000, opt)
    words2 = [w for p in h2 for line in p for w in line]
    rng, out = random.Random(6000), []
    for _ in range(200):
        out.append(planter.pages(rng))
        skip_word_swap(planter, words2, rng)
    return out


def effects(out):
    cases = [("reviewed", {}), ("tilde", {"tilde": "split"}), ("words", {"words": "keep and strip"}),
             ("fros", {"fros": "keep"}), ("null", {"null": "line"}), ("seeds", {"seeds": "one stream"}),
             ("donors", {"donors": "same count"})]
    rows = []
    for name, change in cases:
        start = time.time()
        opt = {**REVIEWED, **change}
        hands, edge = load(opt), scorer(opt)
        h1, h2 = hands["1"], hands["2"]
        edges, real = score(h1, 500, edge)
        planter = Planter(h1, h2, 500, opt)
        stream = random.Random(6000)
        rhos = sorted(score(planter.pages(random.Random(6000 + i) if opt["seeds"] == "per plant" else stream), 500, edge)[1]
                      for i in range(200))
        rows.append({"step": name, "words": sum(len(x) for p in h1 for x in p), "blocks": len(edges),
                     "hand1_rho": real, "plant_median": rhos[100], "plant_p5": rhos[10], "plant_p95": rhos[189]})
        print(name, f"{time.time() - start:.1f}s", file=sys.stderr, flush=True)
    (out / "effects.json").write_text(json.dumps(rows, indent=1) + "\n")


def main():
    out, stage = Path(sys.argv[1]), sys.argv[2]
    out.mkdir(parents=True, exist_ok=True)
    if stage == "effects":
        effects(out)
        return
    opt = REVIEWED
    hands, edge = load(opt), scorer(opt)
    h1, h2 = hands["1"], hands["2"]
    if stage == "real":
        edges, r = score(h1, 500, edge)
        seeds = [score(h1, 500, scorer(opt, s))[1] for s in range(100)]
        null = pool(h1, 2000, random.Random(614), edge)
        result = {
            "pages": {h: len(x) for h, x in hands.items()},
            "lines": {h: sum(map(len, x)) for h, x in hands.items()},
            "words": {h: sum(len(y) for p in x for y in p) for h, x in hands.items()},
            "block_counts": {h: len(blind.blocks([y for p in x for y in p], 500)) for h, x in hands.items()},
            "blocks": len(edges), "edges": edges, "rho": r, "p": p_value(null, r),
            "rho_by_seed": seeds, "null": null,
        }
        name = "real"
    elif stage == "ctl":
        null = json.loads((out / "real.json").read_text())["null"]
        rhos = pool(h1, 200, random.Random(614001), edge)
        result = {"rhos": rhos, "p": [p_value(null, r) for r in rhos]}
        name = "ctl"
    elif stage == "t600":
        scored = [score(t, 1000, edge) for t in t600_plants(h1, h2, opt)]
        h2_edges = score(h2, 1000, edge)[0]
        result = {
            "blocks": len(scored[0][0]),
            "rhos": [s[1] for s in scored],
            "mean_edges": [sum(c) / len(c) for c in zip(*(s[0] for s in scored))],
            "hand2_mean_edge": sum(h2_edges) / len(h2_edges),
        }
        name = "t600"
    elif stage == "plant":
        first, last = int(sys.argv[3]), int(sys.argv[4])
        planter = Planter(h1, h2, 500, opt)
        rows = []
        for i in range(first, last):
            text = planter.pages(random.Random(6000 + i))
            r = score(text, 500, edge)[1]
            null = pool(text, 300, random.Random(614100 + i), edge)
            rows.append({"i": i, "rho": r, "p": p_value(null, r)})
        result = {"rows": rows}
        name = f"plant_{first:03d}"
    else:
        sys.exit(__doc__)
    (out / f"{name}.json").write_text(json.dumps(result) + "\n")


if __name__ == "__main__":
    main()
