"""T1724: are a page's two halves alike more than its bottom and the next page's top?

Method: results/t1724/plan.md.

Usage: t1724_run.py check | cells|forecast|search|below|control|score FILE DL [--out DIR]
Loader, twins, strata and redeal are T1663's and T1679's, page pairs and the five classes are
T1701's, the swap contrast and the planted leans are T1715's, the planted redeal is T1674's.
"""
import math
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1674  # noqa: E402
import t1701_run  # noqa: E402
import t1715_run  # noqa: E402

FILES = ("IT2a", "GC2a")
LOCAL = {
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "scripts/t1674.py": "3c2861dd456d9022f5aaeca9ece437492ce02961e115006f7893ea98b1b79769",
    "scripts/t1701_run.py": "3e76f876167dde50f3862dd86ca0245fa3f31ed3b41f76bd92b8f583e7b7fcae",
    "scripts/t1715_run.py": "c55868b71561682f161c5c8e179b3fbabd09f7bf5de511f6189be4c67c5f7401",
    "scripts/t1600.py": "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237",
    "scripts/t442_ivtff.py": "0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4",
    "scripts/t442_load.py": "06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339",
    "results/t442/t442b_tables.json": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
    "results/t1701/pages_IT2a.json": "5abe4f4550095cbde9e4b59c8e51eb47724254552f88ae498508fb38f79115eb",
    "results/t1701/pages_GC2a.json": "50ae64133fbd8246d1aef573cf6cb941d056510727146d849657f1bbaa0ae889",
}
CLASSES = t1701_run.CLASSES
MIN_HALF_V, MIN_CLASS_V = 4, 1
PERMS, NULL_SEED, SLACK, ALPHA, WEAK = 10000, 1724, 1e-9, .01, .05
FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 17241, 17242, 17243
DRIFT_SEED, APART_SEED, NOISE_SEED = 17244, 17245, 17246
COPIES, NEED_PAGE, NEED_DRIFT, DRAWS, NEED_DRAWS, SECONDS = 1000, 970, 950, 20, 18, 200
SD, PHI = .6, .5
SEARCH_SDS = tuple(k / 10 for k in range(7, 21))
BELOW_SDS = tuple(k / 20 for k in range(1, 12))


def pinned():
    for path, digest in LOCAL.items():
        if t1663.sha(ROOT / path) != digest:
            raise SystemExit(f"{path}: unexpected SHA-256")


def halves_of(pages):
    """Two pseudo-pages a page, in file order; an odd count's middle line goes to the top."""
    out = []
    for page, fields, lines in pages:
        k = (len(lines) + 1) // 2
        out += [(f"{page} top", fields, lines[:k]), (f"{page} bottom", fields, lines[k:])]
    return out


def view_of(design, number_of, halves, near, classes, floor):
    """Per half: its cells of `classes`, their E and V; and the page pairs with all three halves at `floor`."""
    ids = [[] for _ in range(halves)]
    for i, cell in enumerate(design["cells"]):
        if cell["pair"] in classes:
            ids[number_of[cell["page"]]].append(i)
    v = [math.fsum(design["V"][i] for i in x) for x in ids]
    pairs = [(i, j) for i, j in near if all(v[h] >= floor for h in (2 * i, 2 * i + 1, 2 * j))]
    return {"ids": ids, "E": [math.fsum(design["E"][i] for i in x) for x in ids], "V": v,
            "tokens": [sum(design["cells"][i]["tokens"] for i in x) for x in ids], "pairs": pairs}


def assemble(pages, meta, index, near):
    halves = halves_of(pages)
    t1663.GLYPHS, t1663.MIN_V = CLASSES, 0
    stream = list(t1663.tokens(halves, index))
    design = t1663.build(halves, iter(stream))
    design["class_of_stratum"] = [key[1] for key in sorted({row[2] for row in stream})]
    number_of = {name: h for h, (name, _, _) in enumerate(halves)}

    def view(classes, floor):
        return view_of(design, number_of, len(halves), near, classes, floor)

    return {"pages": pages, "meta": meta, "near": near, "halves": halves, "design": design,
            "main": view(CLASSES, MIN_HALF_V), "classes": {c: view((c,), MIN_CLASS_V) for c in CLASSES},
            "tokens": len(stream),
            # T1715's planted leans read pages from `meta` and units from `paras`
            "paras": [(m["page"], k, None, None) for m in meta for k in (0, 1)]}


def page_sums(s):
    """Halves' tokens and E against T1701's page cells, for every page and class T1701 scores."""
    where = {name: h for h, (name, _, _) in enumerate(s["halves"])}
    out = {}
    for i, cell in enumerate(s["design"]["cells"]):
        key = (where[cell["page"]] // 2, cell["pair"])
        tokens, expected = out.get(key, (0, 0.0))
        out[key] = (tokens + cell["tokens"], expected + s["design"]["E"][i])
    return out


def setup(dl, name):
    """Half-page design and T1701's consecutive page pairs."""
    if name not in FILES:
        raise SystemExit(f"{name}: not a file of this task")
    pinned()
    page_level = t1701_run.setup(dl, name)
    t1663.GLYPHS = t1701_run.GLYPH
    index = t1663.twin_index()
    module = t1701_run.load_t1679()
    for word, entries in module.twin_index(module.twin_lists(name)).items():
        index.setdefault(word, []).extend(entries)
    s = assemble(page_level["pages"], page_level["meta"], index, page_level["near"])
    sums = page_sums(s)
    for c in CLASSES:
        cls = page_level["classes"][c]
        for place, tokens, expected in zip(cls["places"], cls["tokens"], cls["E"]):
            got = sums[place, c]
            if got[0] != tokens or abs(got[1] - expected) > 1e-9:
                raise ValueError(f"{s['meta'][place]['page']} {c}: halves do not sum to the page")
    return s


def cells_record(s):
    meta, main_ = s["meta"], s["main"]

    def half(h):
        return {"lines": len(s["halves"][h][2]), "tokens": main_["tokens"][h], "V": main_["V"][h]}

    rows = [{"first_page": meta[i]["page"], "next_page": meta[j]["page"], "quire": meta[i]["quire"],
             "language": meta[i]["language"], "kind": t1674.pair_class(meta[i], meta[j]),
             "A": half(2 * i), "B": half(2 * i + 1), "C": half(2 * j)} for i, j in main_["pairs"]]
    by = {}
    for key in ("language", "kind"):
        by[key] = {}
        for row in rows:
            by[key][row[key]] = by[key].get(row[key], 0) + 1
    funnel = {"consecutive": len(s["near"])}
    kept = s["near"]
    for label, h in (("A has V", lambda i, j: 2 * i), ("B has V", lambda i, j: 2 * i + 1),
                     ("C has V", lambda i, j: 2 * j)):
        kept = [(i, j) for i, j in kept if main_["V"][h(i, j)] >= MIN_HALF_V]
        funnel[label] = len(kept)
    return {"pages_in_file": len(meta), "tokens_in_strata": s["tokens"], "funnel": funnel, "pairs": rows,
            "pairs_by": by, "pairs_by_class": {c: len(s["classes"][c]["pairs"]) for c in CLASSES}}


def values_of(view, pairs, counts):
    """(A, B, C) half-page z, one list each: top of p, bottom of p, top of the next page."""
    def z(h):
        return (sum(counts[i] for i in view["ids"][h]) - view["E"][h]) / math.sqrt(view["V"][h])

    return ([z(2 * i) for i, _ in pairs], [z(2 * i + 1) for i, _ in pairs], [z(2 * j) for _, j in pairs])


def swaps(n):
    """PERMS coin vectors: 1 swaps that pair's A and C."""
    rng = random.Random(NULL_SEED)
    return [[rng.getrandbits(1) for _ in range(n)] for _ in range(PERMS)]


def contrast(values, masks):
    """(r(A, B), r(B, C)) observed, and a generator of G = r(A, B) - r(B, C) under each swap."""
    a, b, c = values
    return t1715_run.contrast(a, c, b, masks)


def test(values, masks, stop_at=None):
    """G, r(A, B), r(B, C) and how many swaps reach |G|; `stop_at` ends a decided copy."""
    (ab, bc), drawn = contrast(values, masks)
    g, hits = ab - bc, 0
    for v in drawn:
        hits += abs(v) >= abs(g) - SLACK
        if hits == stop_at:
            break
    return g, ab, bc, hits


def p_of(hits):
    return (1 + hits) / (1 + PERMS)


def first_hits(level):
    """The smallest number of hits whose p is not below ALPHA, or is above WEAK."""
    if level == ALPHA:
        return next(h for h in range(PERMS + 1) if p_of(h) >= ALPHA)
    return next(h for h in range(PERMS + 1) if p_of(h) > WEAK)


def page_draw(s, seed, sd=SD):
    """Planted copies: one lean a page, shared by both halves and all classes, none carried over."""
    rng = random.Random(seed)

    def draw():
        return t1674.planted(s["design"], t1715_run.page_thetas(s, rng, 0.0, sd), rng)

    return draw


def drift_draw(s, seed, noise=None):
    """Planted copies: a first-order chain over half-pages, restarted at each quire."""
    rng = random.Random(seed)

    def draw():
        return t1674.planted(s["design"], t1715_run.paragraph_thetas(s, rng, PHI, SD, noise), rng)

    return draw


def apart_draw(s, seed):
    """As `page_draw`, but each class draws its own page leans."""
    rng = random.Random(seed)
    d = s["design"]

    def draw():
        counts = [0] * (len(d["cells"]) + 1)
        for c in CLASSES:
            theta = t1715_run.page_thetas(s, rng, 0.0, SD)
            strata = [x for x, k in zip(d["strata"], d["class_of_stratum"]) if k == c]
            part = t1674.planted({"cells": d["cells"], "strata": strata}, theta, rng)
            counts = [a + b for a, b in zip(counts, part)]
        return counts

    return draw


def redeal_draw(s, seed):
    rng = random.Random(seed)

    def draw():
        return t1663.redeal(s["design"], rng)

    return draw


def copies_of(s, draw, count, masks, arm):
    """`page`: copies with p < .01 and G above 0. `drift`: copies with p above .05.
    `full` runs every swap and counts both, and p below .05."""
    view = s["main"]
    stop = {"page": first_hits(ALPHA), "drift": first_hits(WEAK), "full": None}[arm]
    below_01 = below_05 = above_05 = 0
    gs, abs_, bcs = [], [], []
    for _ in range(count):
        g, ab, bc, hits = test(values_of(view, view["pairs"], draw()), masks, stop)
        gs.append(g)
        abs_.append(ab)
        bcs.append(bc)
        below_01 += g > 0 and hits < first_hits(ALPHA)
        below_05 += p_of(hits) < WEAK
        above_05 += hits >= first_hits(WEAK)

    def spread(values):
        ordered = sorted(values)
        return {"min": ordered[0], "median": t1663.quantile(ordered, 50), "max": ordered[-1]}

    out = {"copies": count, "G": spread(gs), "r_AB": spread(abs_), "r_BC": spread(bcs)}
    if arm != "drift":
        out["p_below_01_G_above_0"] = below_01
    if arm != "page":
        out["p_above_05"] = above_05
    if arm == "full":
        out["p_below_05"] = below_05
    return out


def committed(dl, name, out):
    s = setup(dl, name)
    if t1663.load_json(out, f"cells_{name}.json") != cells_record(s):
        raise ValueError("pairs differ from the committed file")
    return s


def run_cells(dl, name, out):
    t1663.dump(out, f"cells_{name}.json", cells_record(setup(dl, name)))


def forecast_record(s, copies=COPIES, seconds=SECONDS):
    """Counts alone: no observed A count enters any value."""
    n = len(s["main"]["pairs"])
    if n < 3:
        raise SystemExit("fewer than 3 page pairs, so undecided")
    masks = swaps(n)
    page = copies_of(s, page_draw(s, FORECAST_SEED), copies, masks, "page")
    drift = copies_of(s, drift_draw(s, DRIFT_SEED), copies, masks, "drift")
    pass_page = page["p_below_01_G_above_0"] * COPIES >= NEED_PAGE * copies
    pass_drift = drift["p_above_05"] * COPIES >= NEED_DRIFT * copies
    return {"pairs": n, "page_effect": page, "drift": drift, "need_page": NEED_PAGE, "need_drift": NEED_DRIFT,
            "pass_page": pass_page, "pass_drift": pass_drift, "pass": pass_page and pass_drift,
            "not_deciding_page_lean_apart_per_class": copies_of(s, apart_draw(s, APART_SEED), seconds, masks, "full"),
            "not_deciding_drift_noise_sd":
                copies_of(s, drift_draw(s, NOISE_SEED, noise=SD), seconds, masks, "full")}


def run_forecast(dl, name, out):
    t1663.dump(out, f"forecast_{name}.json", forecast_record(committed(dl, name, out)))


def search_record(s, copies=COPIES, seconds=SECONDS, sds=SEARCH_SDS):
    masks = swaps(len(s["main"]["pairs"]))
    steps, found = [], None
    for sd in sds:
        step = {"sd": sd, "search": copies_of(s, page_draw(s, FORECAST_SEED, sd), seconds, masks, "page")}
        steps.append(step)
        if step["search"]["p_below_01_G_above_0"] * COPIES >= NEED_PAGE * seconds:
            step["confirm"] = copies_of(s, page_draw(s, FORECAST_SEED, sd), copies, masks, "page")
            if step["confirm"]["p_below_01_G_above_0"] * COPIES >= NEED_PAGE * copies:
                found = sd
                break
    return {"steps": steps, "sd_for_97_percent": found, "need": NEED_PAGE}


def run_search(dl, name, out):
    """The page SD that gives 97%, only after the page-effect arm failed."""
    if t1663.load_json(out, f"forecast_{name}.json")["pass_page"]:
        raise SystemExit(f"{name}: the page-effect arm passed, so there is nothing to search")
    t1663.dump(out, f"search_{name}.json", search_record(committed(dl, name, out)))


def run_below(dl, name, out):
    """Outside the plan: the smallest page SD under .6 that gives 97%, after the page arm passed."""
    if not t1663.load_json(out, f"forecast_{name}.json")["pass_page"]:
        raise SystemExit(f"{name}: the page-effect arm failed, so the search goes upward")
    t1663.dump(out, f"below_{name}.json", search_record(committed(dl, name, out), sds=BELOW_SDS))


def control_record(s):
    masks = swaps(len(s["main"]["pairs"]))
    positive = copies_of(s, page_draw(s, CONTROL_SEED), DRAWS, masks, "full")
    return {"positive": positive, "need": NEED_DRAWS, "pass": positive["p_below_01_G_above_0"] >= NEED_DRAWS,
            "not_deciding_unplanted_arm": copies_of(s, redeal_draw(s, NULL_ARM_SEED), DRAWS, masks, "full")}


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    t1663.dump(out, f"control_{name}.json", control_record(committed(dl, name, out)))


def verdict(g, p):
    return "supported" if p < ALPHA and g > 0 else "refuted" if p > WEAK else "mixed"


def judge(values, names=False):
    g, ab, bc, hits = test(values, swaps(len(values[0])))
    return {"pairs": len(values[0]), "r_AB": ab, "r_BC": bc, "G": g, "hits": hits, "p": p_of(hits)}


def class_pool(s):
    """Not deciding, the other reading of the pooling: G per class, weighted by its pairs.

    One coin a page pair serves every class."""
    everywhere = swaps(len(s["near"]))
    at = {pair: k for k, pair in enumerate(s["near"])}
    counts = s["design"]["observed"]
    rows, drawn, top, weight = {}, [], 0.0, 0
    for c in CLASSES:
        view = s["classes"][c]
        n = len(view["pairs"])
        if n < 3:
            rows[c] = {"pairs": n}
            continue
        positions = [at[pair] for pair in view["pairs"]]
        (ab, bc), null = contrast(values_of(view, view["pairs"], counts),
                                  [[m[k] for k in positions] for m in everywhere])
        null = list(null)
        g = ab - bc
        hits = sum(abs(v) >= abs(g) - SLACK for v in null)
        rows[c] = {"pairs": n, "r_AB": ab, "r_BC": bc, "G": g, "hits": hits, "p": p_of(hits)}
        drawn.append((n, null))
        top += n * g
        weight += n
    if not weight:
        return {"classes": rows}
    g = top / weight
    hits = sum(abs(math.fsum(n * null[k] for n, null in drawn) / weight) >= abs(g) - SLACK for k in range(PERMS))
    return {"classes": rows, "G": g, "hits": hits, "p": p_of(hits)}


def score_record(s):
    meta, view, counts = s["meta"], s["main"], s["design"]["observed"]
    pairs = view["pairs"]
    values = values_of(view, pairs, counts)
    (ab, bc), drawn = contrast(values, swaps(len(pairs)))
    g, null = ab - bc, list(drawn)
    hits = sum(abs(v) >= abs(g) - SLACK for v in null)
    p = p_of(hits)
    ordered = sorted(null)
    sizes = sorted(map(abs, null))
    low, high = ordered[0], ordered[-1]
    width = (high - low) / 60 or 1
    bins = [0] * 60
    for v in null:
        bins[min(59, int((v - low) / width))] += 1

    def subset(keep):
        kept = [(i, j) for i, j in pairs if keep(i, j)]
        return judge(values_of(view, kept, counts)) if len(kept) >= 3 else {"pairs": len(kept)}

    kinds = {kind: subset(lambda i, j: t1674.pair_class(meta[i], meta[j]) == kind)
             for kind in ("same leaf", "facing", "other")}
    languages = {lang: subset(lambda i, j: meta[i]["language"] == lang)
                 for lang in sorted({meta[i]["language"] for i, _ in pairs})}
    return {"pairs": len(pairs), "r_AB": ab, "r_BC": bc, "G": g, "hits": hits, "p": p,
            "verdict": verdict(g, p), "null_mean": math.fsum(null) / len(null),
            "null_abs_q95": t1663.quantile(sizes, 95), "null_abs_q99": t1663.quantile(sizes, 99),
            "null_histogram": {"low": low, "width": width, "counts": bins},
            "not_deciding_kinds": kinds, "not_deciding_languages": languages,
            "not_deciding_class_by_class": class_pool(s),
            "z": [{"first_page": meta[i]["page"], "next_page": meta[j]["page"], "A": a, "B": b, "C": c}
                  for (i, j), a, b, c in zip(pairs, *values)]}


def check_observed(s, name):
    """Top plus bottom O - E must be the page's O - E that T1701 published."""
    stored = t1663.load_json(ROOT / "results" / "t1701", f"pages_{name}.json")
    number = {m["page"]: i for i, m in enumerate(s["meta"])}
    got = {}
    for i, cell in enumerate(s["design"]["cells"]):
        page, _ = cell["page"].rsplit(" ", 1)
        key = (number[page], cell["pair"])
        got[key] = got.get(key, 0.0) + s["design"]["observed"][i] - s["design"]["E"][i]
    for c in CLASSES:
        for row in stored[c]:
            if abs(got[number[row["page"]], c] - row["O_minus_E"]) > 1e-9:
                raise ValueError(f"{row['page']} {c}: halves differ from T1701's page")


def run_score(dl, name, out):
    for gate in ("IT2a", name):
        for stem in ("forecast", "control"):
            path = out / f"{stem}_{gate}.json"
            if not path.exists() or not t1663.load_json(out, path.name)["pass"]:
                raise SystemExit(f"{gate}: no passed {stem}, so {name} is not scored")
    s = committed(dl, name, out)
    check_observed(s, name)
    t1663.dump(out, f"score_{name}.json", score_record(s))


def check():
    """Made-up data only, down the whole score path."""
    assert first_hits(ALPHA) == 100 and first_hits(WEAK) == 500 and p_of(500) > WEAK >= p_of(499)
    assert [verdict(.3, .005), verdict(-.3, .005), verdict(.3, .01), verdict(.3, .05), verdict(.3, .06)] == [
        "supported", "mixed", "mixed", "mixed", "refuted"]
    rng = random.Random(1)
    a, b, c = ([rng.gauss(0, 1) for _ in range(30)] for _ in range(3))
    masks = swaps(30)
    (ab, bc), drawn = contrast((a, b, c), masks[:50])
    assert abs(ab - t1674.pearson(a, b)) < 1e-12 and abs(bc - t1674.pearson(b, c)) < 1e-12
    for m, got in zip(masks, drawn):
        x = [z if s else v for v, z, s in zip(a, c, m)]
        y = [v if s else z for v, z, s in zip(a, c, m)]
        assert abs(got - (t1674.pearson(x, b) - t1674.pearson(b, y))) < 1e-12
    b = [v + rng.gauss(0, .3) for v in a]
    assert test((a, b, c), masks)[3] < 100 and test((c, b, a), masks)[3] < 100
    assert test((c, b, a), masks)[0] < 0

    words = {"ch": ("chy", "shy"), "e": ("cheedy", "chedy")}
    index = {w: [(cls, 0, label)] for cls, (x, y) in words.items() for w, label in ((x, 1), (y, 0))}
    pages = []
    for n in range(24):
        lines = []
        for _ in range(7):
            lean = .8 if n % 3 else .2
            mid = [words[cls][rng.random() > lean] for cls in ("ch", "e") for _ in range(5)]
            lines.append(("B", "?", ["x", *mid, "x"]))
        pages.append((f"f{n // 2 + 1}{'rv'[n % 2]}", {"Q": "A" if n < 12 else "B", "L": "B"}, lines))
    pages[5] = (pages[5][0], pages[5][1], pages[5][2][:1])
    meta = t1674.meta_of(pages)
    near, _ = t1701_run.place_pairs(meta)
    s = assemble(pages, meta, index, near)
    assert len(s["halves"]) == 48 and [len(h[2]) for h in s["halves"][:2]] == [4, 3]
    assert [len(h[2]) for h in s["halves"][10:12]] == [1, 0]
    record = cells_record(s)
    # page 5's one line leaves its bottom empty and its top under the floor, so two pairs drop
    assert record["funnel"]["consecutive"] == 22 and len(s["main"]["pairs"]) == 20
    assert record["pairs_by_class"]["o"] == 0 and record["pairs_by_class"]["ch"] >= 20
    sums = page_sums(s)
    assert sum(tokens for tokens, _ in sums.values()) == s["tokens"]
    observed = s["design"]["observed"]
    z = values_of(s["main"], s["main"]["pairs"], observed)
    assert len(z) == 3 and z[2][0] == values_of(s["main"], s["main"]["pairs"][1:2], observed)[0][0]
    for draw in (page_draw(s, 1), drift_draw(s, 1), apart_draw(s, 1), redeal_draw(s, 1)):
        counts = draw()
        assert len(counts) == len(s["design"]["cells"]) + 1 and sum(counts) == sum(observed)
    assert page_draw(s, 2)() == page_draw(s, 2)()
    scored = score_record(s)
    assert scored["pairs"] == 20 and abs(scored["p"] - p_of(scored["hits"])) < 1e-12
    assert scored["not_deciding_kinds"]["other"] == {"pairs": 0}
    assert scored["not_deciding_class_by_class"]["classes"]["o"] == {"pairs": 0}
    assert 0 < scored["not_deciding_class_by_class"]["p"] <= 1
    forecast = forecast_record(s, copies=5, seconds=3)
    assert forecast["page_effect"]["copies"] == 5 and "p_above_05" in forecast["drift"]
    assert search_record(s, copies=4, seconds=2, sds=(1.0,))["steps"]
    assert control_record(s)["positive"]["copies"] == DRAWS
    print("t1724 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1724"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "search": run_search, "below": run_below, "control": run_control,
     "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
