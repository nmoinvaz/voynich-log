"""T1561: rerun under the conventions read in T520's code. Args: own|same outdir."""
import json
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1561_load as L
import t1561_recount as R

MIN_BASE = 20
TOKEN = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
HEADER = re.compile(r"<(f\w+)>\s+<!(.*)>")

FULL, NONE = lambda k: k, lambda k: ()
OA_LEVELS = (FULL, lambda k: (k[2], k[3]), lambda k: (k[2],), NONE)
ERUN_LEVELS = (FULL, NONE)
FINAL_LEVELS = (FULL, lambda k: (k[0],), NONE)


def load(drop=True, tilde_joins=True, marker_starts=True):
    meta, pages = {}, {}
    for raw in L.IVTFF.read_text(encoding="utf-8").splitlines():
        head = HEADER.match(raw)
        if head:
            meta[head[1]] = dict(re.findall(r"\$(\w)=([^\s>]+)", head[2]))
            continue
        m = LOCUS.match(raw)
        if not m:
            continue
        info = meta[m[1]]
        if info.get("L") != "B" or info.get("I") != "H" or info.get("H") not in ("2", "3", "5"):
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        if not tilde_joins:
            text = text.replace("<~>", ".")
        first, end = "<%>" in text or (marker_starts and m[3] == "@"), "<$>" in text
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        words = [TOKEN.findall(w) for w in text.split(".")
                 if re.fullmatch(r"[a-z]+", w) or (not drop and w)]
        words = [w for w in words if w]
        if words:
            pages.setdefault(m[1], []).append({"words": words, "first": first, "end": end})
    return [{"name": n, "lines": pages[n]} for n in sorted(pages)]


def residual(per_page, levels):
    """Leave-page-out observed minus expected, backing off while the baseline holds under 20."""
    totals = [(Counter(), Counter()) for _ in levels]
    stats = []
    for items in per_page:
        own = [(Counter(), Counter()) for _ in levels]
        cells = Counter()
        sums = Counter()
        for (cell, value), count in items.items():
            cells[cell] += count
            sums[cell] += value * count
            for key, (n, v), (tn, tv) in zip(levels, own, totals):
                k = key(cell)
                n[k] += count
                v[k] += value * count
                tn[k] += count
                tv[k] += value * count
        stats.append((own, cells, sums))
    out = []
    for own, cells, sums in stats:
        acc = 0.0
        for cell, count in cells.items():
            for depth, (key, (n, v), (tn, tv)) in enumerate(zip(levels, own, totals)):
                k = key(cell)
                base = tn[k] - n[k]
                if base >= MIN_BASE or depth == len(levels) - 1:
                    acc += sums[cell] - count * (tv[k] - v[k]) / max(base, 1)
                    break
        out.append(acc / max(sum(cells.values()), 1))
    return out


def oa_columns(pages):
    o, a, slot, raw_o, raw_a = [], [], [], [], []
    for page in pages:
        items = list(R.glyph_cells(page))
        o.append(Counter((cell, int(g == "o")) for g, cell in items))
        a.append(Counter((cell, int(g == "a")) for g, cell in items))
        slot.append(Counter((cell, int(g == "a")) for g, cell in items if g in ("o", "a")))
        raw_o.append(sum(g == "o" for g, _ in items) / len(items))
        raw_a.append(sum(g == "a" for g, _ in items) / len(items))
    return {"o": residual(o, OA_LEVELS), "a": residual(a, OA_LEVELS),
            "slot": residual(slot, OA_LEVELS), "raw_o": raw_o, "raw_a": raw_a}


def erun_columns(pages):
    per = [Counter(((b, c), n) for n, b, c, _ in R.runs(p)) for p in pages]
    return {"erun": residual(per, ERUN_LEVELS)}


def final_columns(pages, classes):
    data = [list(R.final_data(p)) for p in pages]
    return {"final_" + c: residual([Counter((cell, int(g == c)) for g, cell in d) for d in data],
                                   FINAL_LEVELS) for c in classes}


def draws(pages, null, classes, kind, f, seeds):
    spec = {"oa": {n: R.FAMILIES[n] for n in ("oa", "aonly", "slot", "raw")},
            "erun": {"erun": R.FAMILIES["erun"]}}.get(
                kind, {"final": ["final_" + c for c in classes]})
    names = [p["name"] for p in pages]
    ps = {n: [] for n in spec}
    for d in range(R.NDRAWS):
        if seeds == "same":
            pick, rng = random.Random(520000 + d), random.Random(52000 + d)
        else:
            pick, rng = random.Random(f"t1561:y:{d}"), random.Random(f"t1561:flip:{d}")
        minority = sorted(names.index(n) for n in pick.sample(names, R.NMIN))
        planted = R.plant(pages, minority, f, rng, kind) if f else pages
        if kind == "oa":
            columns = oa_columns(planted)
        elif kind == "erun":
            columns = erun_columns(planted)
        else:
            columns = final_columns(planted, classes)
        for name, p in null.pvalues(columns, minority, spec).items():
            ps[name].append(p)
    return {n: {"p01": sum(p < 0.01 for p in v), "p05": sum(p < 0.05 for p in v),
                "median_p": sorted(v)[len(v) // 2], "p": v} for n, v in ps.items()}


def spread(pages):
    out = R.spread(pages)
    columns = oa_columns(pages)
    for g in "oa":
        out[g + " leave-page-out with backoff"] = statistics.stdev(columns[g])
    for g in "oa":
        for name, key in {"prev,next,wordpos": lambda c: (c[2], c[3], c[1]),
                          "prev,next,wordpos,gpos": lambda c: (c[2], c[3], c[1], c[4]),
                          "full": FULL}.items():
            per = [Counter((key(c), int(x == g)) for x, c in R.glyph_cells(p)) for p in pages]
            out[f"{g} {name}"] = statistics.stdev(R.residual(per, False))
    positions = {"raw": NONE, "pos": lambda c: (c[0],),
                 "prev": lambda c: (c[2],), "prev,next": lambda c: (c[2], c[3]), "full": FULL}
    for g in "oae":
        for name, key in positions.items():
            per = [Counter((key(c), int(x == g)) for x, c in R.glyph_cells(p)) for p in pages]
            out[f"{g}-glyph {name}"] = statistics.stdev(R.residual(per, False))
    return out


def main():
    seeds, outdir = sys.argv[1], Path(sys.argv[2])
    pages = load()
    classes = R.final_classes(pages)
    null = R.Null()
    anchors = L.anchors(pages)
    out = {"anchors": anchors, "classes": classes, "spread": spread(pages), "control": {}}
    print(f"pages {anchors['pages']} lines {anchors['lines']} glyphs {anchors['glyphs']} "
          f"final classes {classes}")
    for kind in ("oa", "erun", "final", "finalv1"):
        out["control"][kind] = {}
        for f in R.FS:
            cells = draws(pages, null, classes, kind, f, seeds)
            out["control"][kind][f"{f:.2f}"] = cells
            R.show(kind, f, cells)
    for f in R.POWER_FS:
        cells = draws(pages, null, classes, "oa", f, seeds)
        out["control"]["oa"][f"{f:.2f}"] = cells
        R.show("oa", f, cells)
    outdir.mkdir(parents=True, exist_ok=True)
    text = json.dumps(out, indent=1, sort_keys=True) + "\n"
    (outdir / f"counts_code_{seeds}.json").write_text(text)


if __name__ == "__main__":
    main()
