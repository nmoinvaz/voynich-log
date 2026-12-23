"""T1561: recount T520's planted controls and spread table. Args: convention outdir [measure]."""
import json
import random
import statistics
import sys
import time
from collections import Counter
from operator import itemgetter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1561_load as L

CONVENTIONS = {"plan": {**L.PRIMARY, "ent": "drop"},
               "oldbrace": {**L.PRIMARY, "brace": "delete", "q": "dropword"}}
NPAGES, NMIN, NNULL, NDRAWS = 32, 12, 20000, 20
FS = [0.0, 0.01, 0.02, 0.05, 0.10, 0.20]
POWER_FS = [0.06, 0.07, 0.08, 0.09]


def position(i, n):
    return "first" if i == 0 else "last" if i == n - 1 else "middle"


def glyph_cells(page):
    """Yield (glyph, full context cell) for every glyph."""
    for line in page["lines"]:
        words = line["words"]
        for wi, word in enumerate(words):
            wpos = position(wi, len(words))
            n = len(word)
            for i, g in enumerate(word):
                prev = word[i - 1] if i else "^"
                nxt = word[i + 1] if i + 1 < n else "$"
                yield g, (line["first"], wpos, prev, nxt, position(i, n))


def runs(page):
    """Yield (length, before, after, gpos) for every maximal e run."""
    for line in page["lines"]:
        for word in line["words"]:
            i, n = 0, len(word)
            while i < n:
                if word[i] != "e":
                    i += 1
                    continue
                j = i
                while j < n and word[j] == "e":
                    j += 1
                yield j - i, word[i - 1] if i else "^", word[j] if j < n else "$", position(i, n)
                i = j


def residual(per_page, leave_out):
    """per_page: list of Counter[(cell, value)]. Mean observed minus expected for each page."""
    total_n, total_v = Counter(), Counter()
    stats = []
    for items in per_page:
        n, v = Counter(), Counter()
        for (cell, value), count in items.items():
            n[cell] += count
            v[cell] += value * count
        stats.append((n, v))
        total_n.update(n)
        for cell, x in v.items():
            total_v[cell] += x
    all_n, all_v = sum(total_n.values()), sum(total_v.values())
    out = []
    for n, v in stats:
        size = sum(n.values())
        rest_n = all_n - size if leave_out else all_n
        rest_v = all_v - sum(v.values()) if leave_out else all_v
        acc = 0.0
        for cell, count in n.items():
            base_n = total_n[cell] - (count if leave_out else 0)
            base_v = total_v[cell] - (v[cell] if leave_out else 0)
            expected = base_v / base_n if base_n else rest_v / rest_n
            acc += v[cell] - count * expected
        out.append(acc / size)
    return out


def oa_columns(pages):
    o, a, slot, raw_o, raw_a = [], [], [], [], []
    for page in pages:
        items = list(glyph_cells(page))
        o.append(Counter((cell, int(g == "o")) for g, cell in items))
        a.append(Counter((cell, int(g == "a")) for g, cell in items))
        slot.append(Counter((cell, int(g == "a")) for g, cell in items if g in ("o", "a")))
        raw_o.append(sum(g == "o" for g, _ in items) / len(items))
        raw_a.append(sum(g == "a" for g, _ in items) / len(items))
    return {"o": residual(o, True), "a": residual(a, True), "slot": residual(slot, True),
            "raw_o": raw_o, "raw_a": raw_a}


def erun_columns(pages):
    return {"erun": residual([Counter(((b, c), n) for n, b, c, _ in runs(p)) for p in pages], True)}


def final_data(page):
    for line in page["lines"]:
        word = line["words"][-1]
        yield word[-1], (word[-2] if len(word) > 1 else "^", line["end"])


def final_classes(pages):
    count = Counter(g for p in pages for g, _ in final_data(p))
    total = sum(count.values())
    return sorted(g for g in count if count[g] >= 0.03 * total)


def final_columns(pages, classes):
    data = [list(final_data(p)) for p in pages]
    return {"final_" + c: residual([Counter((cell, int(g == c)) for g, cell in d) for d in data],
                                   True) for c in classes}


FAMILIES = {"oa": ["o", "a"], "aonly": ["a"], "slot": ["slot"], "raw": ["raw_o", "raw_a"],
            "erun": ["erun"]}


def t2(s1, q1, s, q):
    n1, n2 = NMIN, NPAGES - NMIN
    s2, q2 = s - s1, q - q1
    diff = s1 / n1 - s2 / n2
    den = (q1 - s1 * s1 / n1) / (n1 - 1) / n1 + (q2 - s2 * s2 / n2) / (n2 - 1) / n2
    if den <= 0:
        return 0.0 if diff == 0 else float("inf")
    return diff * diff / den


class Null:
    def __init__(self):
        rng = random.Random("t1561:null")
        self.getters = [itemgetter(*rng.sample(range(NPAGES), NMIN)) for _ in range(NNULL)]

    def column(self, values, minority):
        """Observed t squared and its null list for one column."""
        mean = sum(values) / len(values)
        v = [x - mean for x in values]
        w = [x * x for x in v]
        s, q = sum(v), sum(w)
        pick = itemgetter(*minority)
        observed = t2(sum(pick(v)), sum(pick(w)), s, q)
        return observed, [t2(sum(g(v)), sum(g(w)), s, q) for g in self.getters]

    def pvalues(self, columns, minority, families):
        done = {name: self.column(values, minority) for name, values in columns.items()}
        out = {}
        for family, names in families.items():
            observed = sum(done[n][0] for n in names)
            if len(names) == 1:
                null = done[names[0]][1]
            else:
                null = map(sum, zip(*(done[n][1] for n in names)))
            bar = observed * (1 - 1e-12)
            out[family] = (1 + sum(x >= bar for x in null)) / (NNULL + 1)
        return out


def plant(pages, minority, f, rng, kind):
    out = list(pages)
    for i in sorted(minority):
        lines = []
        for line in pages[i]["lines"]:
            words = [list(w) for w in line["words"]]
            if kind == "oa":
                for word in words:
                    for j, g in enumerate(word):
                        if g == "o" and rng.random() < f:
                            word[j] = "a"
            elif kind == "erun":
                for k, word in enumerate(words):
                    grown = []
                    for j, g in enumerate(word):
                        grown.append(g)
                        ends = g == "e" and (j + 1 == len(word) or word[j + 1] != "e")
                        if ends and rng.random() < f:
                            grown.append("e")
                    words[k] = grown
            else:
                last = words[-1]
                eligible = kind == "final" or last[-1] == "r"
                if eligible and rng.random() < f:
                    last[-1] = "m"
            lines.append({**line, "words": words})
        out[i] = {**pages[i], "lines": lines}
    return out


def draws(pages, null, classes, kind, f, count=NDRAWS):
    families = {"oa": ["oa", "aonly", "slot", "raw"], "erun": ["erun"]}.get(kind, ["final"])
    spec = {n: FAMILIES[n] for n in families if n != "final"}
    if families == ["final"]:
        spec = {"final": ["final_" + c for c in classes]}
    ps = {n: [] for n in spec}
    for k in range(count):
        rng = random.Random(f"t1561:{kind}:{f}:{k}")
        minority = rng.sample(range(NPAGES), NMIN)
        planted = plant(pages, minority, f, rng, kind)
        if kind == "oa":
            columns = oa_columns(planted)
        elif kind == "erun":
            columns = erun_columns(planted)
        else:
            columns = final_columns(planted, classes)
        for name, p in null.pvalues(columns, minority, spec).items():
            ps[name].append(p)
    return {n: {"p01": sum(p < 0.01 for p in v), "p05": sum(p < 0.05 for p in v),
                "median_p": statistics.median(v), "p": v} for n, v in ps.items()}


def spread(pages):
    contexts = {"raw": lambda b, c, pos: (), "pos": lambda b, c, pos: (pos,),
                "prev": lambda b, c, pos: (b,), "prev,next": lambda b, c, pos: (b, c),
                "prev,next,pos": lambda b, c, pos: (b, c, pos)}
    out = {}
    for name, key in contexts.items():
        for g in "oa":
            per = [Counter((key(c[2], c[3], c[4]), int(x == g)) for x, c in glyph_cells(p))
                   for p in pages]
            out[f"{g} {name}"] = statistics.stdev(residual(per, False))
        per = [Counter((key(b, c, pos), n) for n, b, c, pos in runs(p)) for p in pages]
        out[f"e {name}"] = statistics.stdev(residual(per, False))
    columns = oa_columns(pages)
    for name in ("o", "a"):
        out[name + " leave-page-out full cell"] = statistics.stdev(columns[name])
    counts = [sum(1 for _ in glyph_cells(p)) for p in pages]
    o = [sum(g == "o" for g, _ in glyph_cells(p)) for p in pages]
    a = [sum(g == "a" for g, _ in glyph_cells(p)) for p in pages]
    share = [y / (x + y) for x, y in zip(o, a)]
    out["o mean"] = statistics.mean(x / n for x, n in zip(o, counts))
    out["a mean"] = statistics.mean(x / n for x, n in zip(a, counts))
    out["ratio mean"] = statistics.mean(share)
    out["ratio sd"] = statistics.stdev(share)
    pooled_o, pooled_share = out["o mean"], out["ratio mean"]
    n_glyph, n_oa = sum(counts) / NPAGES, (sum(o) + sum(a)) / NPAGES
    out["binom sd o"] = (pooled_o * (1 - pooled_o) / n_glyph) ** 0.5
    out["binom sd ratio"] = (pooled_share * (1 - pooled_share) / n_oa) ** 0.5
    return out


def show(kind, f, cells):
    body = " | ".join(f"{n} <.01 {c['p01']}/20 <.05 {c['p05']}/20 med {c['median_p']:.4f}"
                      for n, c in cells.items())
    print(f"control {kind} f={f:.2f}: {body}", flush=True)


def main():
    name, outdir = sys.argv[1], Path(sys.argv[2])
    pages = L.load(CONVENTIONS[name])
    classes = final_classes(pages)
    start = time.monotonic()
    null = Null()
    if len(sys.argv) > 3:
        for kind in ("oa", "erun", "final"):
            begin = time.monotonic()
            draws(pages, null, classes, kind, 0.05, count=1)
            print(kind, "one draw", round(time.monotonic() - begin, 2), "s", file=sys.stderr)
        return
    anchors = L.anchors(pages)
    out = {"anchors": anchors, "classes": classes, "spread": spread(pages), "control": {}}
    print(f"pages {anchors['pages']} lines {anchors['lines']} glyphs {anchors['glyphs']} "
          f"final classes {classes}")
    for kind in ("oa", "erun", "final", "finalv1"):
        out["control"][kind] = {}
        for f in FS:
            cells = draws(pages, null, classes, kind, f)
            out["control"][kind][f"{f:.2f}"] = cells
            show(kind, f, cells)
    for f in POWER_FS:
        cells = draws(pages, null, classes, "oa", f)
        out["control"]["oa"][f"{f:.2f}"] = cells
        show("oa", f, cells)
    outdir.mkdir(parents=True, exist_ok=True)
    (outdir / f"counts_{name}.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    print("seconds", round(time.monotonic() - start), file=sys.stderr)


if __name__ == "__main__":
    main()
