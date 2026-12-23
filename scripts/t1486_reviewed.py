"""Recount under the reviewed conventions, with the scribe rebuilt. Usage: t1486_reviewed.py REPO [keep|drop] OUT"""
import ast
import importlib
import itertools
import json
import random
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
SEEDS = (21, 22, 23)
DRAWS = 10000
ORDERS = ("nesting order", "binding order", "sheets as units, shuffled")
TABLES = {"Table 14": (77, 78, 75, 76, 79), "Table 15": (76, 77, 79, 75, 78)}
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def glyphs(word):
    return tuple(UNIT.findall(word))


def load(repo, braces, all_loci=False, panels=False):
    """Folio sides (number, r or v): paragraph words, first panel header, order of appearance."""
    words, info, language, order, quires = defaultdict(list), {}, {}, [], []
    lines = []
    for raw in open(repo / "voynich_20261028/data/ZL3b-n.txt", encoding="utf-8"):
        head = re.match(r"<f(\d+)([rv])\d?>\s*<!(.*)>", raw)
        if head:
            meta = dict(re.findall(r"\$(\w)=(\w+)", head[3]))
            side = (int(head[1]), head[2]) + ((raw[1:raw.index(">")],) if panels else ())
            info.setdefault(side, meta)
            language[raw[1:raw.index(">")]] = meta.get("L")
            continue
        kind = r"\w+" if all_loci else r"P\w?"
        locus = re.match(r"<(f(\d+)([rv])\d?)\.\d+,[@+*=~&]?" + kind + r">\s*(.*)", raw)
        if locus:
            lines.append(locus.groups())
    for page, number, side, text in lines:
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1" if braces == "keep" else "", text).replace(",", ".")
        found = [glyphs(w) for w in text.split(".") if re.fullmatch("[a-z]+", w)]
        if found:
            key = (int(number), side) + ((page,) if panels else ())
            if key not in words:
                order.append(key)
            words[key] += found
    for key in order:
        if info[key]["Q"] not in quires:
            quires.append(info[key]["Q"])
    position = {k: (quires.index(info[k]["Q"]), ord(info[k]["P"])) for k in order}
    return words, info, order, position


def layout(words, info, order):
    lay = {}
    for key in order:
        meta = info[key]
        if meta.get("L") not in ("A", "B") or len(words[key]) < 30 or "B" not in meta:
            continue
        if meta["F"] in "abcdef":
            half = 0
        elif meta["F"] in "uvwxyz":
            half = 1
        else:
            continue
        lay[key] = (meta["Q"], meta["L"], int(meta["B"]), half)
    return lay


def build_strata(lay):
    leaves = defaultdict(list)
    for key, where in lay.items():
        leaves[where].append(key)
    strata = defaultdict(list)
    for (quire, language, s, half), first in leaves.items():
        if half:
            continue
        for (q2, l2, t, h2), second in leaves.items():
            if (q2, l2, h2) == (quire, language, 1) and s != t:
                strata[quire, language, s + t].append((abs(s - t), [(a, b) for a in first for b in second]))
    return {k: v for k, v in strata.items() if len({x for x, _ in v}) > 1}


def measures(pool):
    """The T282 word measures, chosen from the most common items of one language pool."""
    glyph = Counter(g for w in pool for g in w)
    first = Counter(w[0] for w in pool)
    last = Counter(w[-1] for w in pool)
    start = Counter(w[:2] for w in pool if len(w) >= 2)
    end = Counter(w[-2:] for w in pool if len(w) >= 2)
    whole = Counter(pool)
    out = [lambda w, x=x: sum(c == x for c in w) / len(w) for x, _ in glyph.most_common(14)]
    out += [lambda w, x=x: float(w[0] == x) for x, _ in first.most_common(8)]
    out += [lambda w, x=x: float(w[-1] == x) for x, _ in last.most_common(6)]
    out += [lambda w, x=x: float(w[:2] == x) for x, _ in start.most_common(8)]
    out += [lambda w, x=x: float(w[-2:] == x) for x, _ in end.most_common(8)]
    out += [lambda w, x=x: float(w == x) for x, _ in whole.most_common(10)]
    out.append(lambda w: float(len(w)))
    return out


def distances(words, lay, strata):
    chosen = {L: measures([w for k in lay if lay[k][1] == L for w in words[k]]) for L in "AB"}
    cache = {}

    def d(a, b):
        if (a, b) not in cache:
            terms = []
            for f in chosen[lay[a][1]]:
                xa, xb = [f(w) for w in words[a]], [f(w) for w in words[b]]
                var = statistics.pvariance(xa + xb)
                if var > 1e-12:
                    gap = sum(xa) / len(xa) - sum(xb) / len(xb)
                    terms.append(gap ** 2 / (var * (1 / len(xa) + 1 / len(xb))))
            cache[a, b] = sum(terms) / len(terms)
        return cache[a, b]

    groups = {key: [(x, statistics.mean(d(a, b) for a, b in pairs)) for x, pairs in rows]
              for key, rows in strata.items()}
    return groups, d


def test(groups, seed=5):
    """Slope, upper p, lower p, upper hits, lower hits."""
    xs, ys, den = [], [], 0.0
    for g in groups:
        mean = sum(x for x, _ in g) / len(g)
        dx = [x - mean for x, _ in g]
        xs.append(dx)
        ys.append([y for _, y in g])
        den += sum(v * v for v in dx)

    def slope(values):
        return sum(d * (y - sum(v) / len(v)) for dx, v in zip(xs, values) for d, y in zip(dx, v)) / den

    observed = slope(ys)
    rng = random.Random(seed)
    high = low = 0
    for _ in range(DRAWS):
        shuffled = []
        for v in ys:
            copy = v[:]
            rng.shuffle(copy)
            shuffled.append(copy)
        s = slope(shuffled)
        high += s >= observed - 1e-12
        low += s <= observed + 1e-12
    return [observed, (high + 1) / (DRAWS + 1), (low + 1) / (DRAWS + 1), high, low]


def seriation(d, lay, quire="M"):
    sheets = defaultdict(list)
    for key, (q, _, s, _) in lay.items():
        if q == quire:
            sheets[s].append(key)
    numbers = sorted(sheets)
    between = {(i, j): statistics.mean(d(*sorted((a, b), key=lambda k: (lay[k][3], k)))
                                       for a in sheets[i] for b in sheets[j])
               for i in numbers for j in numbers if i != j}
    cost = {p: sum(between[p[i], p[i + 1]] for i in range(len(p) - 1))
            for p in itertools.permutations(numbers) if p[0] < p[-1]}
    ranked = sorted(cost, key=cost.get)

    def rank(path):
        path = tuple(path)
        return ranked.index(path if path[0] < path[-1] else path[::-1]) + 1

    leaf_sheet = {k[0]: s for k, (q, _, s, h) in lay.items() if q == quire and h == 0}
    out = {"nesting order": rank(numbers)}
    out.update({name: rank([leaf_sheet[n] for n in leaves]) for name, leaves in TABLES.items()})
    return out, "-".join(map(str, ranked[0]))


def scribe(repo):
    """Page generator: the S79 scripts from the research repo and the one function of t289_fuse.py."""
    folder = repo / "research/2026-12-19-fabrication"
    sys.path.insert(0, str(folder))
    first = importlib.import_module("fabriquer")
    local = first.retoucher
    second = importlib.import_module("fabriquer2")
    first.retoucher = local
    tree = ast.parse((HERE / "t289_fuse.py").read_text())
    function = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "fabriquer")
    best = next(n.value for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", None) == "BEST")
    space = {"random": random}
    exec(compile(ast.Module(body=[function], type_ignores=[]), "t289_fuse.py", "exec"), space)
    settings = json.loads(best.args[0].value)
    plan, reserve, _ = second.section("B", settings["reserve"])
    return lambda seed: space["fabriquer"](first, plan, reserve, settings, seed, 0.8, 60)


def main(repo, braces):
    words, info, order, position = load(repo, braces)
    lay = layout(words, info, order)
    strata = build_strata(lay)
    out = {"strata": {f"{q}{L}{c}": sorted(x for x, _ in v) for (q, L, c), v in sorted(strata.items())},
           "leaf_pairs": sum(map(len, strata.values())),
           "page_pairs": sum(len(p) for v in strata.values() for _, p in v),
           "rows": {}, "seed1": {}, "seriation": {}}
    groups, d = distances(words, lay, strata)

    def row(name, chosen):
        out["rows"][name] = test(chosen)
        out["seed1"][name] = test(chosen, seed=1)

    row("Voynich|unknown", list(groups.values()))
    for L in "AB":
        row(f"Voynich {L} only|unknown", [g for k, g in groups.items() if k[1] == L])
    for q in sorted({k[0] for k in groups}):
        row(f"Voynich quire {q}|unknown", [g for k, g in groups.items() if k[0] == q])
    ranks, best = seriation(d, lay)
    out["seriation"]["Voynich"] = dict(ranks, smoothest=best)

    keep = [k for k in order if len(words[k]) >= 30 and info[k].get("L") in ("A", "B")]
    size = {k: len(words[k]) for k in keep}
    language = {k: info[k]["L"] for k in keep}
    need = {L: sum(size[k] for k in keep if language[k] == L) for L in "AB"}

    def writing(kind, seed):
        def inside(k):
            return 2 * lay[k][3] + (k[1] == "v")
        if kind == "binding order":
            return sorted(keep, key=position.get)
        if kind == "nesting order":
            rank = {(v[0], v[2]): v[2] for v in lay.values()}
        else:
            rng, rank = random.Random(seed), {}
            for q in sorted({v[0] for v in lay.values()}):
                numbers = sorted({v[2] for v in lay.values() if v[0] == q})
                rng.shuffle(numbers)
                rank.update({(q, s): i + 1 for i, s in enumerate(numbers)})
        return sorted(keep, key=lambda k: (position[k][0], rank[lay[k][0], lay[k][2]], inside(k)) if k in lay
                      else (position[k][0], 0, position[k][1]))

    pages = scribe(repo)
    pooled, averaged = defaultdict(list), defaultdict(list)
    for seed in SEEDS:
        stream = {}
        for L, offset in (("A", 0), ("B", 100)):
            text, x = [], seed + offset
            while len(text) < need[L]:
                text += [glyphs(w) for page in pages(x) for line in page for w in line if w]
                x += 1000
            stream[L] = text[:need[L]]
        for kind in ORDERS:
            written = writing(kind, seed)
            filled = {}
            for L in "AB":
                at = 0
                for k in (k for k in written if language[k] == L):
                    filled[k] = stream[L][at:at + size[k]]
                    at += size[k]
            made, dist = distances(filled, lay, strata)
            row(f"Scribe seed {seed}|{kind}", list(made.values()))
            pooled[kind] += made.values()
            averaged[kind].append(made)
            if kind == "nesting order":
                ranks, best = seriation(dist, lay)
                out["seriation"][f"Scribe seed {seed}"] = dict(ranks, smoothest=best)
    for kind in ORDERS:
        row(f"Scribe, 3 seeds pooled|{kind}", pooled[kind])
        mean = [[(x, sum(m[k][i][1] for m in averaged[kind]) / 3) for i, (x, _) in enumerate(averaged[kind][0][k])]
                for k in averaged[kind][0]]
        out.setdefault("pooled_by_mean_D", {})[kind] = test(mean)

    # not part of the reviewed code: does page size go with nesting distance?
    size_rows = [[(x, statistics.mean(len(words[a]) + len(words[b]) for a, b in pairs) / 2) for x, pairs in v]
                 for v in strata.values()]
    out["page_size_slope"] = {"all": test(size_rows)[:2]}
    for q in sorted({k[0] for k in strata}):
        out["page_size_slope"][q] = test([g for g, k in zip(size_rows, strata) if k[0] == q])[:2]
    flat = [(statistics.mean(len(words[a]) + len(words[b]) for a, b in pairs) / 2, groups[k][i][1])
            for k, v in strata.items() for i, (_, pairs) in enumerate(v)]
    out["size_D_correlation"] = statistics.correlation(*zip(*flat))
    return out


if __name__ == "__main__":
    result = main(Path(sys.argv[1]).expanduser().resolve(), sys.argv[2])
    Path(sys.argv[3]).write_text(json.dumps(result, indent=1) + "\n")
