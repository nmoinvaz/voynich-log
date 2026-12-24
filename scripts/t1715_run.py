"""T1715: does the next page's first paragraph lean like this page's last more than like its first?

Method: results/t1715/plan.md.

Usage: t1715_run.py check | cells|forecast|search|control|score FILE DL [--out DIR]
Paragraphs, tokens and the V floor are T1678's (through T1671), consecutive page pairs are T1701's,
strata, cells and redeal are T1663's, the planted redeal is T1674's.
"""
import math
import random
import sys
from fractions import Fraction
from itertools import compress
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1671  # noqa: E402
import t1674  # noqa: E402
import t1701_run  # noqa: E402

FILES = ("IT2a", "GC2a")
LOCAL = {
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "scripts/t1671.py": "41826da362bdc7943335944f062c281fbc012782da8200cae84f7ac4720db0c9",
    "scripts/t1674.py": "3c2861dd456d9022f5aaeca9ece437492ce02961e115006f7893ea98b1b79769",
    "scripts/t1701_run.py": "3e76f876167dde50f3862dd86ca0245fa3f31ed3b41f76bd92b8f583e7b7fcae",
    "scripts/t1600.py": "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237",
    "scripts/t442_ivtff.py": "0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4",
    "scripts/t442_load.py": "06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339",
    "results/t442/t442b_tables.json": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
}
MIN_V = Fraction(1, 2)
PERMS, NULL_SEED, SLACK, ALPHA = 10000, 1715, 1e-9, .01
FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 17151, 17152, 17153
PAGE_PLANT_SEED, NOISE_SEED, APART_SEED, HELD_SEED = 17154, 17155, 17156, 17157
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, SECONDS = 1000, 970, 20, 18, 200
PHI, SD = .5, .6
SEARCH_PHIS = (.1, .2, .3, .4, .5, .6, .7, .8, .85, .9, .95, .99)


def pinned():
    for path, digest in LOCAL.items():
        if t1663.sha(ROOT / path) != digest:
            raise SystemExit(f"{path}: unexpected SHA-256")


def design_from(paras, tokens, keep_page):
    """T1663's cells with one cell per paragraph: the three glyph pairs are pooled into it.

    The pair stays in the stratum key. `keep_page` leaves the page in the key, as T1678 did."""
    stream = [(n, "ch", key if keep_page else key[:-1], label) for n, _, key, label in tokens]
    t1663.MIN_V = MIN_V
    design = t1663.build(t1671.units(paras), iter(stream))
    design["glyph_of_stratum"] = [key[1] for key in sorted({row[2] for row in stream})]
    return design


def setup(dl, name, keep_page=False):
    """Pages, paragraphs, the paragraph design and the page pairs that can be scored."""
    if name not in FILES:
        raise SystemExit(f"{name}: not a file of this task")
    pinned()
    pages, _ = t1671.read_paragraphs(dl, name)
    paras, tokens, _ = t1671.design_of(dl, name)
    design = design_from(paras, tokens, keep_page)
    meta = t1674.meta_of(pages)
    near, _ = t1701_run.place_pairs(meta)
    return assemble(meta, paras, design, near, len(tokens))


def assemble(meta, paras, design, near, tokens):
    number = {(page, k): n for n, (page, k, _, _) in enumerate(paras)}
    cell = {number[c["page"]]: i for i, c in enumerate(design["cells"])}
    on_page = {}
    for n, (page, _, _, _) in enumerate(paras):
        on_page.setdefault(page, []).append(n)
    funnel = {"consecutive": len(near), "first page has 2 paragraphs": 0, "next page has a paragraph": 0,
              "last paragraph has V": 0, "first paragraph has V": 0, "next first paragraph has V": 0}
    pairs = []
    for i, j in near:
        here, there = on_page.get(meta[i]["page"], []), on_page.get(meta[j]["page"], [])
        if len(here) < 2:
            continue
        funnel["first page has 2 paragraphs"] += 1
        if not there:
            continue
        funnel["next page has a paragraph"] += 1
        if here[-1] not in cell:
            continue
        funnel["last paragraph has V"] += 1
        if here[0] not in cell:
            continue
        funnel["first paragraph has V"] += 1
        if there[0] not in cell:
            continue
        funnel["next first paragraph has V"] += 1
        pairs.append({"first_page": i, "next_page": j, "last": here[-1], "first": here[0], "next": there[0],
                      "paragraphs": len(here),
                      "cells": (cell[here[-1]], cell[here[0]], cell[there[0]])})
    return {"meta": meta, "paras": paras, "design": design, "pairs": pairs, "funnel": funnel, "tokens": tokens}


def z_triples(s, counts):
    """(last of p, first of p, first of p+1) z, one list each."""
    d = s["design"]
    z = [(n - e) / math.sqrt(v) for n, e, v in zip(counts, d["E"], d["V"])]
    return tuple([z[p["cells"][k]] for p in s["pairs"]] for k in range(3))


def swaps(n):
    """PERMS coin vectors: 1 swaps that pair's first and last labels."""
    rng = random.Random(NULL_SEED)
    return [[rng.getrandbits(1) for _ in range(n)] for _ in range(PERMS)]


def contrast(last, first, after, masks):
    """C = r(last, after) - r(first, after) as observed, and a generator of C under each swap."""
    n = len(after)
    sy, syy = math.fsum(after), math.fsum(y * y for y in after)
    total = math.fsum(last) + math.fsum(first)
    total_sq = math.fsum(x * x for x in last) + math.fsum(x * x for x in first)
    total_xy = math.fsum((a + b) * y for a, b, y in zip(last, first, after))
    spread = n * syy - sy * sy
    base = (math.fsum(last), math.fsum(x * x for x in last), math.sumprod(last, after))
    d = [b - a for a, b in zip(last, first)]
    dq = [b * b - a * a for a, b in zip(last, first)]
    dy = [(b - a) * y for a, b, y in zip(last, first, after)]

    def r(sx, sxx, sxy):
        bottom = (n * sxx - sx * sx) * spread
        if bottom <= 0:
            raise ValueError("a correlation is undefined")
        return (n * sxy - sx * sy) / math.sqrt(bottom)

    def both(sx, sxx, sxy):
        return r(sx, sxx, sxy), r(total - sx, total_sq - sxx, total_xy - sxy)

    def drawn():
        for m in masks:
            a, b = both(base[0] + sum(compress(d, m)), base[1] + sum(compress(dq, m)),
                        base[2] + sum(compress(dy, m)))
            yield a - b

    return both(*base), drawn()


def passes_at():
    """The smallest number of hits whose p is not below ALPHA."""
    return next(h for h in range(PERMS + 1) if (1 + h) / (1 + PERMS) >= ALPHA)


def test(values, masks, stop_at=None):
    """(r last, r first) observed and how many swaps reach their difference; `stop_at` ends a failed copy."""
    (a, b), drawn = contrast(*values, masks)
    observed, hits = a - b, 0
    for v in drawn:
        hits += v >= observed - SLACK
        if hits == stop_at:
            break
    return (a, b), hits


def paragraph_thetas(s, rng, phi, marginal, noise=None):
    """A first-order chain through the paragraphs in file order, restarted at each quire.

    Every paragraph's lean has SD `marginal`; `noise` overrides the step SD."""
    quire = {m["page"]: m["quire"] for m in s["meta"]}
    step = marginal * math.sqrt(1 - phi * phi) if noise is None else noise
    out, last, at = [], None, None
    for page, _, _, _ in s["paras"]:
        fresh = quire[page] != at
        last = rng.gauss(0, marginal) if fresh else phi * last + rng.gauss(0, step)
        at = quire[page]
        out.append(last)
    return out


def page_thetas(s, rng, phi, marginal):
    """One lean per page, shared by its paragraphs, chained from page to page within a quire."""
    number = {m["page"]: i for i, m in enumerate(s["meta"])}
    pages = t1674.thetas(s["meta"], rng, phi, marginal * math.sqrt(1 - phi * phi), marginal)
    return [pages[number[page]] for page, _, _, _ in s["paras"]]


def planted_draw(s, seed, phi=PHI, marginal=SD, noise=None):
    rng = random.Random(seed)

    def draw():
        theta = paragraph_thetas(s, rng, phi, marginal, noise)
        return z_triples(s, t1674.planted(s["design"], theta, rng))

    return draw


def apart_draw(s, seed):
    """As `planted_draw`, but each glyph pair follows its own chain."""
    rng = random.Random(seed)
    d = s["design"]

    def draw():
        counts = [0] * (len(d["cells"]) + 1)
        for glyph in t1663.GLYPHS:
            theta = paragraph_thetas(s, rng, PHI, SD)
            strata = [x for x, g in zip(d["strata"], d["glyph_of_stratum"]) if g == glyph]
            part = t1674.planted({"cells": d["cells"], "strata": strata}, theta, rng)
            counts = [a + b for a, b in zip(counts, part)]
        return z_triples(s, counts)

    return draw


def page_draw(s, seed):
    rng = random.Random(seed)

    def draw():
        theta = page_thetas(s, rng, PHI, SD)
        return z_triples(s, t1674.planted(s["design"], theta, rng))

    return draw


def redeal_draw(s, seed):
    rng = random.Random(seed)

    def draw():
        return z_triples(s, t1663.redeal(s["design"], rng))

    return draw


def copies_of(draw, count, masks, full=False):
    """How many copies reach p below ALPHA. `full` runs every swap and also counts p below .05."""
    stop, passed, at_05, differences = passes_at(), 0, 0, []
    for _ in range(count):
        (a, b), hits = test(draw(), masks, None if full else stop)
        differences.append(a - b)
        passed += hits < stop
        at_05 += full and (1 + hits) / (1 + PERMS) < .05
    ordered = sorted(differences)
    out = {"copies": count, "p_below_01": passed, "difference_min": ordered[0],
           "difference_median": t1663.quantile(ordered, 50), "difference_max": ordered[-1]}
    if full:
        out["p_below_05"] = at_05
    return out


def cells_record(s):
    meta, d = s["meta"], s["design"]

    def paragraph(n, cell):
        return {"paragraph": s["paras"][n][1], "tokens": d["cells"][cell]["tokens"], "V": d["V"][cell]}

    rows = [{"first_page": meta[p["first_page"]]["page"], "next_page": meta[p["next_page"]]["page"],
             "quire": meta[p["first_page"]]["quire"], "language": meta[p["first_page"]]["language"],
             "paragraphs_on_first_page": p["paragraphs"],
             "last": paragraph(p["last"], p["cells"][0]), "first": paragraph(p["first"], p["cells"][1]),
             "next_first": paragraph(p["next"], p["cells"][2])} for p in s["pairs"]]
    by_language = {}
    for row in rows:
        by_language[row["language"]] = by_language.get(row["language"], 0) + 1
    return {"pages_in_file": len(meta), "paragraphs": len(s["paras"]), "paragraphs_with_V": len(d["cells"]),
            "tokens_in_strata": s["tokens"], "funnel": s["funnel"], "pairs": rows,
            "pairs_by_language": by_language}


def committed(dl, name, out):
    s = setup(dl, name)
    if t1663.load_json(out, f"cells_{name}.json") != cells_record(s):
        raise ValueError("pairs differ from the committed file")
    return s


def run_cells(dl, name, out):
    t1663.dump(out, f"cells_{name}.json", cells_record(setup(dl, name)))


def run_forecast(dl, name, out):
    """Counts alone: no observed A count enters any value."""
    s = committed(dl, name, out)
    if len(s["pairs"]) < 3:
        raise SystemExit(f"{name}: fewer than 3 page pairs, so undecided")
    masks = swaps(len(s["pairs"]))
    run_on = copies_of(planted_draw(s, FORECAST_SEED), COPIES, masks)
    held = setup(dl, name, keep_page=True)
    t1663.dump(out, f"forecast_{name}.json", {
        "pairs": len(s["pairs"]), "run_on": run_on, "need": NEED_COPIES,
        "pass": run_on["p_below_01"] >= NEED_COPIES,
        "not_deciding_noise_sd": copies_of(planted_draw(s, NOISE_SEED, noise=SD), SECONDS, masks, True),
        "not_deciding_page_set_lean": copies_of(page_draw(s, PAGE_PLANT_SEED), SECONDS, masks, True),
        "not_deciding_page_held": {"pairs": len(held["pairs"]),
                                   **copies_of(planted_draw(held, HELD_SEED), SECONDS,
                                               swaps(len(held["pairs"])), True)},
        "not_deciding_glyph_pairs_apart": copies_of(apart_draw(s, APART_SEED), SECONDS, masks, True)})


def run_search(dl, name, out):
    """The lag-1 that gives 97%, only after a failed forecast."""
    if t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast passed, so there is nothing to search")
    s = committed(dl, name, out)
    masks = swaps(len(s["pairs"]))
    steps, found = [], None
    for phi in SEARCH_PHIS:
        step = {"phi": phi, "search": copies_of(planted_draw(s, FORECAST_SEED, phi), SECONDS, masks)}
        if step["search"]["p_below_01"] * COPIES >= NEED_COPIES * SECONDS:
            step["confirm"] = copies_of(planted_draw(s, FORECAST_SEED, phi), COPIES, masks)
            if found is None and step["confirm"]["p_below_01"] >= NEED_COPIES:
                found = phi
        steps.append(step)
    t1663.dump(out, f"search_{name}.json", {"steps": steps, "phi_for_97_percent": found, "need": NEED_COPIES})


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    s = committed(dl, name, out)
    masks = swaps(len(s["pairs"]))
    positive = copies_of(planted_draw(s, CONTROL_SEED), DRAWS, masks, True)
    t1663.dump(out, f"control_{name}.json", {
        "positive": positive, "need": NEED_DRAWS, "pass": positive["p_below_01"] >= NEED_DRAWS,
        "not_deciding_unplanted_arm": copies_of(redeal_draw(s, NULL_ARM_SEED), DRAWS, masks, True)})


def verdict(p):
    return "supported" if p < ALPHA else "refuted" if p > .05 else "mixed"


def run_score(dl, name, out):
    for gate in ("IT2a", name):
        path = out / f"control_{gate}.json"
        if not path.exists() or not t1663.load_json(out, path.name)["pass"]:
            raise SystemExit(f"{gate}: no passed positive control, so {name} is not scored")
    s = committed(dl, name, out)
    values = z_triples(s, s["design"]["observed"])
    (r_last, r_first), drawn = contrast(*values, swaps(len(s["pairs"])))
    observed, null = r_last - r_first, sorted(drawn)
    hits = sum(v >= observed - SLACK for v in null)
    p = (1 + hits) / (1 + PERMS)
    meta = s["meta"]
    t1663.dump(out, f"score_{name}.json", {
        "r_last": r_last, "r_first": r_first, "difference": observed, "hits": hits, "p": p,
        "verdict": verdict(p), "pairs": len(s["pairs"]), "null_mean": math.fsum(null) / len(null),
        "null_q95": t1663.quantile(null, 95), "null_q99": t1663.quantile(null, 99),
        "z": [{"first_page": meta[q["first_page"]]["page"], "last": a, "first": b, "next_first": c}
              for q, a, b, c in zip(s["pairs"], *values)]})


def check():
    """Made-up data only."""
    assert passes_at() == 100
    rng = random.Random(1)
    last, first, after = ([rng.gauss(0, 1) for _ in range(30)] for _ in range(3))
    masks = swaps(30)
    assert len(masks) == PERMS and abs(sum(map(sum, masks)) / (30 * PERMS) - .5) < .01
    (a, b), drawn = contrast(last, first, after, masks[:50])
    assert abs(a - t1674.pearson(last, after)) < 1e-12 and abs(b - t1674.pearson(first, after)) < 1e-12
    for m, got in zip(masks, drawn):
        x = [f if s else l for l, f, s in zip(last, first, m)]
        y = [l if s else f for l, f, s in zip(last, first, m)]
        assert abs(got - (t1674.pearson(x, after) - t1674.pearson(y, after))) < 1e-12
    after = [v + rng.gauss(0, .3) for v in last]
    assert test((last, first, after), masks)[1] < passes_at()
    assert test((first, last, after), masks, passes_at())[1] == passes_at()

    # 20 pages of 3 paragraphs, each with 8 A and 8 B forms of one twin
    meta = t1674.meta_of([(f"f{i // 2 + 1}{'rv'[i % 2]}", {"Q": "A", "L": "B"}, []) for i in range(20)])
    paras = [(m["page"], k, {"L": "B"}, []) for m in meta for k in (1, 2, 3)]
    tokens = [(n, "ch", ("B", "ch", 0, 0, paras[n][0]), int(i < 8)) for n in range(60) for i in range(16)]
    near, _ = t1701_run.place_pairs(meta)
    design = design_from(paras, tokens, False)
    s = assemble(meta, paras, design, near, len(tokens))
    assert len(s["pairs"]) == 19 and s["pairs"][0]["last"] == 2 and s["pairs"][0]["next"] == 3
    assert design["E"] == [8.0] * 60 and design["observed"][:60] == [8] * 60
    held = design_from(paras, tokens, True)
    assert held["V"][0] < design["V"][0]
    drop = [t for t in tokens if t[0] != 3]
    fewer = assemble(meta, paras, design_from(paras, drop, False), near, len(drop))
    assert len(fewer["pairs"]) == 17 and fewer["funnel"]["next first paragraph has V"] == 17
    theta = paragraph_thetas(s, random.Random(1), .99, .6)
    assert len(theta) == 60 and abs(theta[1] - theta[0]) < .4
    leans = page_thetas(s, random.Random(1), .5, .6)
    assert all(leans[3 * i] == leans[3 * i + 1] == leans[3 * i + 2] for i in range(20))
    one, two = planted_draw(s, 1)(), planted_draw(s, 1)()
    assert one == two and [len(v) for v in one] == [19, 19, 19]
    assert design["glyph_of_stratum"] == ["ch"] and held["glyph_of_stratum"] == ["ch"] * 20
    assert apart_draw(s, 1)() == apart_draw(s, 1)()
    assert [verdict(.005), verdict(.01), verdict(.05), verdict(.06)] == ["supported", "mixed", "mixed", "refuted"]
    print("t1715 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1715"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "search": run_search, "control": run_control,
     "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
