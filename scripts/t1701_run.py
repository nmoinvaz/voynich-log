"""T1701: does the page lean carry across the page turn, pooled over five choices?

Method: results/t1701/plan.md.

Usage: t1701_run.py check | cells|forecast|search|control|pages|score FILE DL [--out DIR]
Loader, twins and cells are T1663's and T1679's; page pairs, plant and Pearson r are T1674's.
"""
import hashlib
import json
import math
import random
import subprocess
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1674  # noqa: E402

MAIN = "ddb07c125da189dd55ae30133f50dd7f5a71fd59"
BLOBS = {  # read from MAIN, since this branch does not hold them
    "scripts/t1679.py": "3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1",
    "results/t1679/t1639_pairs.md": "c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e",
    "results/t1679/score_IT2a.json": "69d55d1120d716540f72fdcfd5ac7275179d9b7cf50a6edca3cc52c454b21244",
    "results/t1679/score_GC2a.json": "be5c4c1b39c0dba6582bbabe62556341abe188f66a45d66dc7534eaadf1a4443",
}
LOCAL = {
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "scripts/t1674.py": "3c2861dd456d9022f5aaeca9ece437492ce02961e115006f7893ea98b1b79769",
    "scripts/t1600.py": "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237",
    "results/t1663/score_IT2a.json": "1e3899d840ea2d613a237d8de73fb0fe86a695f9629b0494252235253e5e32a0",
    "results/t1663/score_GC2a.json": "4a6768f1bd1a32ac86573ed0aa35575157996785c75be6871e9cd628f2f74d3f",
}
FILES = ("IT2a", "GC2a")
GLYPH, RUNS = ("ch", "o", "t"), ("e", "i")
CLASSES = GLYPH + RUNS
NAMES = {"ch": "ch/sh", "o": "o/qo", "t": "t/k", "e": "e runs", "i": "i runs"}
PERMS, NULL_SEED, SLACK = 10000, 1701, 1e-9
FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED, SECOND_SEED = 17011, 17012, 17013, 17014
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, SECONDS, SEARCHES = 1000, 970, 20, 18, 200, 200
PHI, SD, MIN_PAGE_V, ALPHA = .7, .6, 4, .01
SEARCH_SDS = tuple(k / 10 for k in range(7, 21))


def blob(path):
    data = subprocess.run(["git", "-C", str(ROOT), "show", f"{MAIN}:{path}"], capture_output=True, check=True).stdout
    if hashlib.sha256(data).hexdigest() != BLOBS[path]:
        raise SystemExit(f"{path}: unexpected SHA-256")
    return data.decode("utf-8")


def pinned():
    for path, digest in LOCAL.items():
        if t1663.sha(ROOT / path) != digest:
            raise SystemExit(f"{path}: unexpected SHA-256")


def load_t1679():
    """T1679's module from MAIN, with its twin list also read from there."""
    module = types.ModuleType("t1679")
    module.__file__ = str(ROOT / "scripts" / "t1679.py")
    exec(compile(blob("scripts/t1679.py"), module.__file__, "exec"), module.__dict__)
    module.checked = lambda name: types.SimpleNamespace(read_text=lambda encoding: blob(name))
    return module


def designs(dl, name, section_hand=False):
    """pages, T1663's glyph design and T1679's run design, every cell kept."""
    if name not in FILES:
        raise SystemExit(f"{name}: not a file of this task")
    pinned()
    pages = t1663.read_pages(dl, name)
    t1663.MIN_V = 0
    t1663.GLYPHS = GLYPH
    glyph = t1663.build(pages, t1663.tokens(pages, t1663.twin_index(), section_hand))
    t1663.GLYPHS = RUNS
    runs = load_t1679().design_of(dl, name, section_hand)
    return pages, glyph, runs


def classes_of(meta, glyph, runs):
    """class -> the places it scores (summed V of MIN_PAGE_V), their E and V, and its strata."""
    where = {m["page"]: i for i, m in enumerate(meta)}
    out = {}
    for design, names in ((glyph, GLYPH), (runs, RUNS)):
        for c in names:
            cells = {where[cell["page"]]: i for i, cell in enumerate(design["cells"]) if cell["pair"] == c}
            places = sorted(p for p, i in cells.items() if design["V"][i] >= MIN_PAGE_V)
            strata = [(pages, pages, ones) for ids, pages, ones in design["strata"]
                      if design["cells"][ids[0]]["pair"] == c]
            out[c] = {"places": places, "index": {p: k for k, p in enumerate(places)},
                      "E": [design["E"][cells[p]] for p in places], "V": [design["V"][cells[p]] for p in places],
                      "tokens": [design["cells"][cells[p]]["tokens"] for p in places],
                      "observed": [design["observed"][cells[p]] for p in places],
                      "design": {"cells": range(len(meta)), "strata": strata}}
    return out


def setup(dl, name, section_hand=False):
    pages, glyph, runs = designs(dl, name, section_hand)
    meta = t1674.meta_of(pages)
    near, far = place_pairs(meta)
    return {"pages": pages, "meta": meta, "near": near, "far": far, "classes": classes_of(meta, glyph, runs)}


def place_pairs(meta):
    """T1674's consecutive and far pairs over all places, scored or not."""
    return t1674.pair_lists(t1674.current_order(meta), meta, {i: i for i in range(len(meta))})


def orders(meta):
    """PERMS page orders: order[place] is the page put there, drawn within quire and language."""
    groups = {}
    for place, m in enumerate(meta):
        groups.setdefault((m["quire"], m["language"]), []).append(place)
    rng = random.Random(NULL_SEED)
    for _ in range(PERMS):
        order = list(range(len(meta)))
        for key in sorted(groups):
            members = groups[key]
            drawn = members.copy()
            rng.shuffle(drawn)
            for place, source in zip(members, drawn):
                order[place] = source
        yield order


def arrangement(order, classes, near, far):
    """Per class: the consecutive pair count and four getters of page scores, or None under 3 pairs."""
    out = []
    for c in CLASSES:
        index = classes[c]["index"].get
        sides = []
        for pairs in (near, far):
            found = []
            for i, j in pairs:
                a, b = index(order[i]), index(order[j])
                if a is not None and b is not None:
                    found.append((a, b))
            sides.append(found)
        if len(sides[0]) < 3 or len(sides[1]) < 3:
            out.append(None)
            continue
        out.append((len(sides[0]), len(sides[1]),
                    *(t1674.pick([pair[k] for pair in side]) for side in sides for k in (0, 1))))
    return out


def identity(meta):
    return list(range(len(meta)))


def arrangements(s, near=None, far=None):
    """The observed arrangement and the permuted ones."""
    near, far = s["near"] if near is None else near, s["far"] if far is None else far
    return (arrangement(identity(s["meta"]), s["classes"], near, far),
            [arrangement(order, s["classes"], near, far) for order in orders(s["meta"])])


def class_r(values, a):
    """(r over consecutive pairs, r over far pairs), or None where undefined."""
    if a is None:
        return None
    _, _, near_left, near_right, far_left, far_right = a
    x = t1674.pearson(near_left(values), near_right(values))
    y = t1674.pearson(far_left(values), far_right(values))
    return None if x is None or y is None else (x, y)


def pooled(values, arranged):
    """Mean over classes of (near r - far r), weighted by consecutive pairs."""
    top = weight = 0
    for v, a in zip(values, arranged):
        r = class_r(v, a)
        if r is not None:
            top += a[0] * (r[0] - r[1])
            weight += a[0]
    if not weight:
        raise ValueError("no class has a defined correlation")
    return top / weight


def test(values, observed_arr, arrs, stop_at=None):
    """Observed pooled difference and how many arrangements reach it; `stop_at` ends a failed copy."""
    observed = pooled(values, observed_arr)
    hits = 0
    for arr in arrs:
        hits += pooled(values, arr) >= observed - SLACK
        if hits == stop_at:
            break
    return observed, hits


def passes_at():
    """The smallest number of hits whose p is not below ALPHA."""
    return next(h for h in range(PERMS + 1) if (1 + h) / (1 + PERMS) >= ALPHA)


def judge(values, observed_arr, arrs, breakdown=False):
    """The pooled statistic and each class's, with p from the same arrangements.
    A breakdown drops the arrangements that leave no class defined."""
    observed = pooled(values, observed_arr)
    used = [arr for arr in arrs if any(class_r(v, a) for v, a in zip(values, arr))] if breakdown else arrs
    null = [pooled(values, arr) for arr in used]
    hits = sum(v >= observed - SLACK for v in null)
    ordered = sorted(null)
    per_class, weight = {}, 0
    for k, c in enumerate(CLASSES):
        a = observed_arr[k]
        r = class_r(values[k], a)
        if r is None:
            per_class[c] = {"scored": False}
            continue
        drawn = [class_r(values[k], arr[k]) for arr in arrs]
        drawn = sorted(x - y for x, y in (d for d in drawn if d is not None))
        d = r[0] - r[1]
        above = sum(v >= d - SLACK for v in drawn)
        weight += a[0]
        per_class[c] = {"scored": True, "consecutive_pairs": a[0], "far_pairs": a[1], "r_consecutive": r[0],
                        "r_far": r[1], "difference": d, "hits": above, "defined": len(drawn),
                        "p": (1 + above) / (1 + len(drawn)), "null_q025": t1663.quantile(drawn, 2.5),
                        "null_q975": t1663.quantile(drawn, 97.5)}
    scored = [v for v in per_class.values() if v["scored"]]
    for v in scored:
        v["weight"] = v["consecutive_pairs"] / weight
    return {"difference": observed, "hits": hits, "p": (1 + hits) / (1 + len(null)),
            "r_consecutive": math.fsum(v["weight"] * v["r_consecutive"] for v in scored),
            "r_far": math.fsum(v["weight"] * v["r_far"] for v in scored), "consecutive_pairs": weight,
            "null_mean": math.fsum(null) / len(null), "null_q95": t1663.quantile(ordered, 95),
            "null_q99": t1663.quantile(ordered, 99), "classes": per_class,
            **({"kept": len(null)} if breakdown else {})}, null


def z_of(cls, counts):
    return [(n - e) / math.sqrt(v) for n, e, v in zip(counts, cls["E"], cls["V"])]


def planted_draw(s, seed, sd=SD, noise=None):
    """One planted copy a call: page scores of every class, each with its own page leans.

    `noise` overrides the noise SD; a quire's first page then has SD `sd`."""
    rng = random.Random(seed)
    start = sd / math.sqrt(1 - PHI * PHI) if noise is None else sd
    noise = sd if noise is None else noise

    def draw():
        out = []
        for c in CLASSES:
            cls = s["classes"][c]
            theta = t1674.thetas(s["meta"], rng, PHI, noise, start)
            counts = t1674.planted(cls["design"], theta, rng)
            out.append(z_of(cls, [counts[p] for p in cls["places"]]))
        return out

    return draw


def redeal_draw(s, seed):
    """One unplanted copy a call: labels redealt within each stratum."""
    rng = random.Random(seed)

    def draw():
        out = []
        for c in CLASSES:
            cls = s["classes"][c]
            counts = t1663.redeal(cls["design"], rng)
            out.append(z_of(cls, [counts[p] for p in cls["places"]]))
        return out

    return draw


def copies_of(draw, count, observed_arr, arrs, full=False):
    """How many copies reach p below ALPHA. `full` also counts p below .05."""
    stop, passed, at_05, differences = passes_at(), 0, 0, []
    for _ in range(count):
        observed, hits = test(draw(), observed_arr, arrs, None if full else stop)
        differences.append(observed)
        passed += hits < stop
        at_05 += full and (1 + hits) / (1 + PERMS) < .05
    ordered = sorted(differences)
    out = {"copies": count, "p_below_01": passed, "difference_min": ordered[0],
           "difference_median": t1663.quantile(ordered, 50), "difference_max": ordered[-1]}
    if full:
        out["p_below_05"] = at_05
    return out


def counts_of(s, pairs):
    """class -> how many of the place pairs have both pages scored."""
    return {c: sum(i in cls["index"] and j in cls["index"] for i, j in pairs) for c, cls in s["classes"].items()}


def kinds(s):
    meta = s["meta"]
    return {kind: [(i, j) for i, j in s["near"] if t1674.pair_class(meta[i], meta[j]) == kind]
            for kind in ("same leaf", "facing", "other")}


def of_language(s, language, pairs):
    return [(i, j) for i, j in pairs if s["meta"][i]["language"] == language]


def languages(s):
    scored = {p for cls in s["classes"].values() for p in cls["places"]}
    return sorted({s["meta"][p]["language"] for p in scored})


def overlap(s, dl, name):
    """Mid-line twin tokens by the set of classes they enter."""
    t1663.GLYPHS = GLYPH
    index = t1663.twin_index()
    module = load_t1679()
    runs = module.twin_index(module.twin_lists(name))
    out = {}
    for _, _, lines in s["pages"]:
        for _, _, words in lines:
            for word in words[1:-1]:
                got = [c for c, _, _ in index.get(word, []) + runs.get(word, [])]
                if got:
                    key = "+".join(got)
                    out[key] = out.get(key, 0) + 1
    return out


def cells_record(s):
    meta = s["meta"]
    classes = {}
    for c in CLASSES:
        cls = s["classes"][c]
        classes[c] = {"pages": [{"page": meta[p]["page"], "quire": meta[p]["quire"], "place": meta[p]["at"],
                                 "language": meta[p]["language"], "tokens": n, "V": v}
                                for p, n, v in zip(cls["places"], cls["tokens"], cls["V"])]}
        for label, pairs in (("consecutive", s["near"]), ("far", s["far"])):
            classes[c][label] = [[meta[i]["page"], meta[j]["page"]] for i, j in pairs
                                 if i in cls["index"] and j in cls["index"]]
    groups = {"all": (s["near"], s["far"])}
    groups.update({kind: (pairs, s["far"]) for kind, pairs in kinds(s).items()})
    groups.update({f"language {lang}": (of_language(s, lang, s["near"]), of_language(s, lang, s["far"]))
                   for lang in languages(s)})
    return {"pages_in_file": len(meta), "classes": classes,
            "counts": {key: {"pages": {c: len(s["classes"][c]["places"]) for c in CLASSES} if key == "all" else None,
                             "consecutive": counts_of(s, near), "far": counts_of(s, far)}
                       for key, (near, far) in groups.items()}}


def committed(dl, name, out):
    s = setup(dl, name)
    stored = t1663.load_json(out, f"cells_{name}.json")
    if {k: v for k, v in stored.items() if k != "tokens_by_classes"} != cells_record(s):
        raise ValueError("pages or pairs differ from the committed file")
    return s


def run_cells(dl, name, out):
    s = setup(dl, name)
    record = cells_record(s)
    record["tokens_by_classes"] = overlap(s, dl, name)
    t1663.dump(out, f"cells_{name}.json", record)


def run_forecast(dl, name, out):
    s = committed(dl, name, out)
    observed_arr, arrs = arrangements(s)
    main_ = copies_of(planted_draw(s, FORECAST_SEED), COPIES, observed_arr, arrs)
    second = copies_of(planted_draw(s, SECOND_SEED, SD, SD * math.sqrt(1 - PHI * PHI)), SECONDS, observed_arr, arrs)
    t1663.dump(out, f"forecast_{name}.json", {
        "run_on": main_, "need": NEED_COPIES, "pass": main_["p_below_01"] >= NEED_COPIES,
        "not_deciding_marginal_sd": second})


def run_search(dl, name, out):
    """The noise SD that gives 97%, only after a failed forecast."""
    if t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast passed, so there is nothing to search")
    s = committed(dl, name, out)
    observed_arr, arrs = arrangements(s)
    steps, found = [], None
    for sd in SEARCH_SDS:
        step = {"sd": sd, "search": copies_of(planted_draw(s, FORECAST_SEED, sd), SEARCHES, observed_arr, arrs)}
        steps.append(step)
        if step["search"]["p_below_01"] * COPIES >= NEED_COPIES * SEARCHES:
            step["confirm"] = copies_of(planted_draw(s, FORECAST_SEED, sd), COPIES, observed_arr, arrs)
            if step["confirm"]["p_below_01"] >= NEED_COPIES:
                found = sd
                break
    t1663.dump(out, f"search_{name}.json", {"steps": steps, "sd_for_97_percent": found, "need": NEED_COPIES})


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    s = committed(dl, name, out)
    observed_arr, arrs = arrangements(s)
    positive = copies_of(planted_draw(s, CONTROL_SEED), DRAWS, observed_arr, arrs, True)
    null = copies_of(redeal_draw(s, NULL_ARM_SEED), DRAWS, observed_arr, arrs, True)
    t1663.dump(out, f"control_{name}.json", {
        "positive": positive, "need": NEED_DRAWS, "pass": positive["p_below_01"] >= NEED_DRAWS,
        "not_deciding_unplanted_null_arm": null})


def gates(name, out):
    for gate in ("IT2a", name):
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")


def pages_record(s, name):
    """Observed page scores per class, checked against T1663's and T1679's committed cell z."""
    published = {}
    for score in (t1663.load_json(ROOT / "results" / "t1663", f"score_{name}.json"),
                  json.loads(blob(f"results/t1679/score_{name}.json"))):
        published.update({(cell["page"], cell["pair"]): cell["z"] for cell in score["cells"]})
    out = {}
    for c in CLASSES:
        cls = s["classes"][c]
        rows = []
        for p, n, e, v, z in zip(cls["places"], cls["observed"], cls["E"], cls["V"], z_of(cls, cls["observed"])):
            page = s["meta"][p]["page"]
            if abs(published[page, c] - z) > 1e-9:
                raise ValueError(f"{page} {c}: page score differs from the published one")
            rows.append({"page": page, "O_minus_E": n - e, "V": v, "z": z})
        out[c] = rows
    return out


def run_pages(dl, name, out):
    gates(name, out)
    t1663.dump(out, f"pages_{name}.json", pages_record(committed(dl, name, out), name))


def fixed_pairs(s, values):
    """Not deciding: pairs stay as observed and each class's scores move among its own scored places,
    in the order one shared page permutation gives them."""
    meta = s["meta"]
    observed_arr = arrangement(identity(meta), s["classes"], s["near"], s["far"])
    observed, hits = pooled(values, observed_arr), 0
    members = []
    for c in CLASSES:
        groups = {}
        for k, place in enumerate(s["classes"][c]["places"]):
            groups.setdefault((meta[place]["quire"], meta[place]["language"]), []).append(k)
        members.append(list(groups.values()))
    for order in orders(meta):
        at = [0] * len(order)
        for place, page in enumerate(order):
            at[page] = place
        moved = []
        for c, v, groups in zip(CLASSES, values, members):
            places = s["classes"][c]["places"]
            new = v.copy()
            for group in groups:
                for target, source in zip(group, sorted(group, key=lambda k: at[places[k]])):
                    new[target] = v[source]
            moved.append(new)
        hits += pooled(moved, observed_arr) >= observed - SLACK
    return {"difference": observed, "hits": hits, "p": (1 + hits) / (1 + PERMS)}


def report(s, values, near=None, far=None):
    return judge(values, *arrangements(s, near, far), breakdown=near is not None)


def run_score(dl, name, out):
    gates(name, out)
    s = committed(dl, name, out)
    record = pages_record(s, name)
    if t1663.load_json(out, f"pages_{name}.json") != record:
        raise ValueError("page scores differ from the committed file")
    values = [[row["z"] for row in record[c]] for c in CLASSES]
    main_, null = report(s, values)
    p = main_["p"]
    split = kinds(s)
    by_kind = {kind: report(s, values, split[kind])[0] if max(counts_of(s, split[kind]).values()) >= 3
               else {"consecutive": counts_of(s, split[kind])} for kind in ("same leaf", "facing", "other")}
    by_language = {}
    for language in languages(s):
        near, far = of_language(s, language, s["near"]), of_language(s, language, s["far"])
        if max(counts_of(s, near).values()) < 3:
            by_language[language] = {"consecutive": counts_of(s, near)}
            continue
        by_language[language] = {"all": report(s, values, near, far)[0]}
        for kind in ("same leaf", "facing"):
            pairs = of_language(s, language, split[kind])
            if max(counts_of(s, pairs).values()) >= 3:
                by_language[language][kind] = report(s, values, pairs, far)[0]
    held = setup(dl, name, section_hand=True)
    held_values = [z_of(held["classes"][c], held["classes"][c]["observed"]) for c in CLASSES]
    low, high = min(null), max(null)
    width = (high - low) / 60
    bins = [0] * 60
    for v in null:
        bins[min(59, int((v - low) / width))] += 1
    t1663.dump(out, f"score_{name}.json", {
        "main": main_, "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "null_histogram": {"low": low, "width": width, "counts": bins},
        "kinds": by_kind, "languages": by_language,
        "not_deciding_fixed_pairs": fixed_pairs(s, values),
        "not_deciding_section_hand": report(held, held_values)[0],
        "not_deciding_section_hand_pages": {c: len(held["classes"][c]["places"]) for c in CLASSES}})


def check():
    """Made-up data only."""
    assert passes_at() == 100
    meta = t1674.meta_of([(f"f{i // 2 + 1}{'rv'[i % 2]}", {"Q": "A" if i < 30 else "B", "L": "A"}, [])
                          for i in range(60)])
    near, far = place_pairs(meta)
    assert len(near) == 58 and all(j - i >= 3 and (i < 30) == (j < 30) for i, j in far)
    classes = {c: {"places": list(range(k, 60)), "index": {p: n for n, p in enumerate(range(k, 60))}}
               for k, c in enumerate(CLASSES)}
    observed = arrangement(identity(meta), classes, near, far)
    for k, c in enumerate(CLASSES):
        t_near, t_far = t1674.pair_lists(t1674.current_order(meta), meta, classes[c]["index"])
        assert observed[k][:2] == (len(t_near), len(t_far))
        values = list(range(60 - k))
        assert observed[k][2](values) == tuple(a for a, _ in t_near)
        assert observed[k][5](values) == tuple(b for _, b in t_far)
    drawn = list(orders(meta))
    assert len(drawn) == PERMS and all(sorted(o[:30]) == list(range(30)) for o in drawn)
    assert abs(sum(o[0] == 0 for o in drawn) / PERMS - 1 / 30) < .01
    arrs = [arrangement(o, classes, near, far) for o in drawn]
    rng = random.Random(1)
    smooth = [[math.sin((p) / 3) + rng.gauss(0, .2) for p in classes[c]["places"]] for c in CLASSES]
    noise = [[rng.gauss(0, 1) for _ in classes[c]["places"]] for c in CLASSES]
    assert test(smooth, observed, arrs)[1] < passes_at()
    assert test(noise, observed, arrs, passes_at())[1] == passes_at()
    result = judge(noise, observed, arrs)[0]
    assert result["consecutive_pairs"] == sum(a[0] for a in observed)
    assert abs(sum(v["weight"] * v["difference"] for v in result["classes"].values()) - result["difference"]) < 1e-12
    assert pooled(noise[:1], observed[:1]) == result["classes"]["ch"]["difference"]
    short = {**classes, "i": {"places": [0, 1], "index": {0: 0, 1: 1}}}
    assert arrangement(identity(meta), short, near, far)[4] is None
    s = {"meta": meta, "near": near, "far": far,
         "classes": {c: {**v, "design": {"cells": range(60), "strata": [(list(range(60)) * 8, list(range(60)) * 8, 240)]},
                         "E": [4.0] * len(v["places"]), "V": [2.0] * len(v["places"])} for c, v in classes.items()}}
    a, b = planted_draw(s, 1)(), planted_draw(s, 1)()
    assert a == b and a[0][1:] != a[1] and [len(v) for v in a] == [60, 59, 58, 57, 56]
    assert abs(sum(redeal_draw(s, 1)()[0])) < 1e-9
    fixed = fixed_pairs(s, smooth)
    assert fixed["p"] < .01 and fixed_pairs(s, noise)["p"] > .01
    print("t1701 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1701"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"cells": run_cells, "forecast": run_forecast, "search": run_search, "control": run_control,
     "pages": run_pages, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
