"""Recount of T419c as fixed in results/t1471/plan.md. Writes one JSON file."""
import collections
import json
import math
import pathlib
import random
import re
import statistics
import sys

DATA = pathlib.Path.home() / "Source/voynich-log/dl/ivtff"
FILES = {"ZL": "ZL3b-n.txt", "IT": "IT2a-n.txt"}
LAYOUTS = "AB"
GLYPHS = "ei"
PERMS = 5000
DRAWS = 100
MIN_RUNS = 10


def words_of(text):
    text = re.sub(r"<!.*?>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "").replace("'", "")
    return [w.lower() for w in re.split(r"[.,\s]+", text) if w and "?" not in w and "@" not in w]


def parse(path):
    pages = {}
    for line in path.read_text(encoding="latin-1").splitlines():
        head = re.match(r"<(f\w+)>\s", line)
        if head:
            variables = dict(re.findall(r"\$(\w)=(\w+)", line))
            pages[head[1]] = {"var": variables, "words": []}
            continue
        locus = re.match(r"<(f\w+)\.[^>]*>\s+(.*)", line)
        if locus:
            pages[locus[1]]["words"] += words_of(locus[2])
    return pages


def leaf(page):
    number = re.match(r"f(\d+)", page)
    return int(number[1]) if number else page


def sheet(var):
    return (var.get("Q"), var.get("B"))


def partner_pairs(pages, layout):
    groups = collections.defaultdict(list)
    for name, page in pages.items():
        if page["var"].get("L") == layout and page["words"]:
            groups[sheet(page["var"])].append(name)
    out = {}
    for key, names in groups.items():
        pairs = [(a, b) for i, a in enumerate(names) for b in names[i + 1:] if leaf(a) != leaf(b)]
        if pairs:
            out[key] = pairs
    return out


def tokens(pages, layout, glyph):
    """One (page, frame, length) per run."""
    out = []
    for name, page in pages.items():
        if page["var"].get("L") != layout:
            continue
        for word in page["words"]:
            for run in re.finditer(glyph + "+", word):
                frame = word[:run.start()] + "*" + word[run.end():]
                out.append((name, frame, len(run[0])))
    return out


def residuals(toks, lengths):
    total = collections.defaultdict(int)
    count = collections.defaultdict(int)
    for (_, frame, _), n in zip(toks, lengths):
        total[frame] += n
        count[frame] += 1
    by_page = collections.defaultdict(list)
    for (name, frame, _), n in zip(toks, lengths):
        by_page[name].append(n - total[frame] / count[frame])
    return {p: sum(v) / len(v) for p, v in by_page.items() if len(v) >= MIN_RUNS}


def strata(pages, names):
    groups = collections.defaultdict(list)
    for i, name in enumerate(names):
        var = pages[name]["var"]
        groups[tuple(var.get(k) for k in "QLHI")].append(i)
    return [g for g in groups.values() if len(g) > 1]


def shuffled(values, groups, rng):
    out = list(values)
    for group in groups:
        sub = [values[i] for i in group]
        rng.shuffle(sub)
        for i, v in zip(group, sub):
            out[i] = v
    return out


def score_s1(pages, res, pairs, rng):
    names = sorted(res)
    index = {n: i for i, n in enumerate(names)}
    used = [(index[a], index[b]) for plist in pairs.values() for a, b in plist
            if a in index and b in index]
    values = [res[n] for n in names]
    groups = strata(pages, names)

    def stat(v):
        return sum((v[a] - v[b]) ** 2 for a, b in used) / len(used)

    observed = stat(values)
    null = [stat(shuffled(values, groups, rng)) for _ in range(PERMS)]
    sd = statistics.pstdev(null)
    z = (statistics.fmean(null) - observed) / sd if sd else 0.0
    return {"units": len(used), "stat": observed, "z": z}


def score_s2(pages, res_e, res_i, rng):
    names = sorted(set(res_e) & set(res_i))
    x = [res_e[n] for n in names]
    y = [res_i[n] for n in names]
    mx, my = statistics.fmean(x), statistics.fmean(y)
    x = [v - mx for v in x]
    y = [v - my for v in y]
    norm = math.sqrt(sum(v * v for v in x) * sum(v * v for v in y))
    groups = strata(pages, names)

    def stat(v):
        return math.sumprod(x, v) / norm

    observed = stat(y)
    null = [stat(shuffled(y, groups, rng)) for _ in range(PERMS)]
    sd = statistics.pstdev(null)
    z = (observed - statistics.fmean(null)) / sd if sd else 0.0
    return {"units": len(names), "stat": observed, "z": z}


def frame_shuffle(toks, rng):
    groups = collections.defaultdict(list)
    for i, (_, frame, _) in enumerate(toks):
        groups[frame].append(i)
    return shuffled([t[2] for t in toks], list(groups.values()), rng)


def plant(toks, lengths, unit_of, signs, rng):
    return [n + signs[unit_of(t[0])] if rng.random() < 0.15 else n for t, n in zip(toks, lengths)]


def control(pages, toks, pairs, test, positive, tag):
    rng = random.Random(tag)
    glyphs = GLYPHS if test == "S2" else test[-1]
    unit_of = (lambda p: p) if test == "S2" else (lambda p: sheet(pages[p]["var"]))
    units = sorted({unit_of(t[0]) for g in glyphs for t in toks[g]}, key=str)
    signs = {u: rng.choice((-1, 1)) for u in units} if positive else None
    res = []
    for g in glyphs:
        lengths = frame_shuffle(toks[g], rng)
        if positive:
            lengths = plant(toks[g], lengths, unit_of, signs, rng)
        res.append(residuals(toks[g], lengths))
    if test == "S2":
        return score_s2(pages, res[0], res[1], rng)["z"]
    return score_s1(pages, res[0], pairs, rng)["z"]


def main(out_path):
    out = {"perms": PERMS, "draws": DRAWS, "sheets": {}, "voynich": {}, "hands": {}, "controls": {}}
    for tr, filename in FILES.items():
        pages = parse(DATA / filename)
        for layout in LAYOUTS:
            pairs = partner_pairs(pages, layout)
            out["sheets"][f"{tr} {layout}"] = len(pairs)
            toks = {g: tokens(pages, layout, g) for g in GLYPHS}
            res = {g: residuals(toks[g], [t[2] for t in toks[g]]) for g in GLYPHS}
            for g in GLYPHS:
                by_hand = collections.defaultdict(list)
                for name, r in res[g].items():
                    by_hand[pages[name]["var"].get("H", "-")].append(r)
                out["hands"][f"{tr} {layout} {g}"] = {
                    h: [statistics.fmean(v), len(v)] for h, v in sorted(by_hand.items())}
            for test in ("S1 e", "S1 i", "S2"):
                key = f"{tr} {layout} {test}"
                rng = random.Random(f"voynich {key}")
                out["voynich"][key] = (
                    score_s2(pages, res["e"], res["i"], rng) if test == "S2"
                    else score_s1(pages, res[test[-1]], pairs, rng))
                for arm, positive in (("neg", False), ("pos", True)):
                    zs = [control(pages, toks, pairs, test, positive, f"{key} {arm} {d}")
                          for d in range(DRAWS)]
                    hits = sum(z >= 3 if positive else z < 2 for z in zs)
                    out["controls"][f"{key} {arm}"] = {
                        "hits": hits, "share": hits / DRAWS,
                        "mean_z": statistics.fmean(zs), "sd_z": statistics.stdev(zs)}
                print(key, flush=True)
    pathlib.Path(out_path).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv[1])
