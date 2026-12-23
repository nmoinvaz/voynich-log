"""T1690: does a page that leans to longer e runs also lean to longer i runs? Method: results/t1690/plan.md.

Cells, z and the redeal are T1679's (scripts/t1679.py over scripts/t1663.py), unedited, floor raised to 2.

Usage: t1690.py check | cells|forecast|control|score FILE DL [--out DIR]
"""
import json
import math
import random
import statistics
import sys
from collections import Counter
from operator import itemgetter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1679  # noqa: E402

T1679_SHA = "3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1"
E, I = CLASSES = t1679.CLASSES
MIN_V, SD = 2, 0.6
NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED, BOTH_SEED = 1690, 16901, 16902, 16903, 16904
PERMS, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, BOTH_COPIES, SLACK = 10000, 1000, 970, 20, 18, 200, 1e-9
MAX_HITS = 99  # (1 + 99) / 10001 is below .01, (1 + 100) / 10001 is not


def apply_rule():
    if t1663.sha(ROOT / "scripts" / "t1679.py") != T1679_SHA:
        raise SystemExit("t1679.py: unexpected SHA-256")
    t1679.apply_rule()
    t1663.MIN_V = MIN_V


def design_of(dl, name):
    design = t1679.design_of(dl, name)
    design["section"] = {page: fields.get("I", "?") for page, fields, _ in t1663.read_pages(dl, name)}
    return design


def layout(design):
    """The pages with a cell in both classes, their cell numbers, languages and permutation groups."""
    where = {(c["page"], c["pair"]): i for i, c in enumerate(design["cells"])}
    pages = sorted({page for page, _ in where if all((page, k) in where for k in CLASSES)})
    language = {c["page"]: c["language"] for c in design["cells"]}
    return {"pages": pages, "ids": {k: [where[page, k] for page in pages] for k in CLASSES},
            "language": [language[page] for page in pages],
            "group": [f"{language[page]}/{design['section'][page]}" for page in pages]}


def deals(groups):
    """Per permutation, one getter per class that shuffles that class's page scores within group."""
    rng = random.Random(NULL_SEED)
    members = {}
    for n, key in enumerate(groups):
        members.setdefault(key, []).append(n)
    blocks = [members[key] for key in sorted(members)]
    out = []
    for _ in range(PERMS):
        pair = []
        for _ in CLASSES:
            source = list(range(len(groups)))
            for block in blocks:
                moved = block[:]
                rng.shuffle(moved)
                for n, m in zip(block, moved):
                    source[n] = m
            pair.append(itemgetter(*source))
        out.append(tuple(pair))
    return out


def centered(values):
    mean = math.fsum(values) / len(values)
    return [v - mean for v in values]


def correlate(x, y, table):
    """(Pearson r, the r of every permutation, how many of them reach r)."""
    cx, cy = centered(x), centered(y)
    scale = math.sqrt(math.sumprod(cx, cx) * math.sumprod(cy, cy))
    r = math.sumprod(cx, cy) / scale
    null = [math.sumprod(a(cx), b(cy)) / scale for a, b in table]
    return r, null, sum(v >= r - SLACK for v in null)


def scores(design, lay, counts):
    """class -> signed page score (O - E) / sqrt(V), pages in layout order."""
    E_, V = design["E"], design["V"]
    return {k: [(counts[i] - E_[i]) / math.sqrt(V[i]) for i in lay["ids"][k]] for k in CLASSES}


def probabilities(weights, total):
    """Chances p with odds c * weight that sum to total.

    A common factor c leaves the draw conditional on the total unchanged, so it is set where the
    total is most likely and few draws are rejected.
    """
    low, high = -50.0, 50.0
    while high - low > 1e-9:
        mid = (low + high) / 2
        c = math.exp(mid)
        if sum(c * w / (1 + c * w) for w in weights) < total:
            low = mid
        else:
            high = mid
    c = math.exp(low)
    return [c * w / (1 + c * w) for w in weights]


def planted(design, rng, shared, separate):
    """Longer-form counts per cell after a redeal with each page's odds moved, stratum margins kept.

    `shared` is the SD of the page's lean used for both classes, `separate` of each class's own lean.
    """
    common = [rng.gauss(0, shared) for _ in range(design["pages"])]
    lean = {k: [c + (rng.gauss(0, separate) if separate else 0) for c in common] for k in CLASSES}
    out = [0] * (len(design["cells"]) + 1)
    for (ids, pages, ones), cls in zip(design["strata"], design["class_of_stratum"]):
        n = len(ids)
        if ones == 0 or ones == n:
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        probs = probabilities([math.exp(lean[cls][page]) for page in pages], ones)
        random_ = rng.random
        while True:  # rejecting draws with the wrong total keeps the stratum's margins
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def with_classes(design, dl, name):
    """Name each stratum's class, in build()'s sorted-key order."""
    lists = t1679.twin_lists(name)
    pages = t1663.read_pages(dl, name)
    keys = sorted({key for _, _, key, _ in t1663.tokens(pages, t1679.twin_index(lists))})
    if len(keys) != len(design["strata"]):
        raise ValueError("strata differ")
    design["class_of_stratum"] = [key[1] for key in keys]
    return design


def cells_record(design, lay):
    per_class = {k: sum(c["pair"] == k for c in design["cells"]) for k in CLASSES}
    pages = [{"page": page, "language": language, "group": group,
              **{k: {f: design["cells"][lay["ids"][k][n]][f] for f in ("tokens", "V")} for k in CLASSES}}
             for n, (page, language, group) in enumerate(zip(lay["pages"], lay["language"], lay["group"]))]
    groups = Counter(lay["group"])
    return {"pages": pages, "page_count": len(pages), "pages_by_language": dict(Counter(lay["language"])),
            "groups": dict(groups), "pages_alone_in_group": sum(v == 1 for v in groups.values()),
            "cells_at_floor_per_class": per_class, "tokens_in_strata": design["tokens"],
            "tokens_on_pages": {k: sum(p[k]["tokens"] for p in pages) for k in CLASSES}}


def shared_tokens(dl, name):
    """Mid-line tokens whose word sits in a twin of both classes."""
    lists = t1679.used(t1679.twin_lists(name))
    words = {k: {w for pair in lists[k] for w in pair} for k in CLASSES}
    both = words[E] & words[I]
    return {"words": sorted(both), "tokens": sum(w in both for _, _, lines in t1663.read_pages(dl, name)
                                                 for _, _, row in lines for w in row[1:-1])}


def run_cells(dl, name, out):
    design = design_of(dl, name)
    record = cells_record(design, layout(design))
    record["in_both_classes"] = shared_tokens(dl, name)
    t1663.dump(out, f"cells_{name}.json", record)


def committed(dl, name, out):
    design = design_of(dl, name)
    lay = layout(design)
    stored = t1663.load_json(out, f"cells_{name}.json")
    stored.pop("in_both_classes")
    if stored != json.loads(json.dumps(cells_record(design, lay))):
        raise ValueError("cells differ from the committed file")
    return with_classes(design, dl, name), lay


def copies(design, lay, table, seed, number, draw):
    rng = random.Random(seed)
    rows = []
    for _ in range(number):
        z = scores(design, lay, draw(design, rng))
        r, _, hits = correlate(z[E], z[I], table)
        rows.append({"r": r, "p": (1 + hits) / (1 + PERMS), "below_01": hits <= MAX_HITS})
    return rows


def summary(rows):
    values = sorted(row["r"] for row in rows)
    return {"copies": len(rows), "p_below_01": sum(row["below_01"] for row in rows),
            "p_at_or_below_05": sum(row["p"] <= .05 for row in rows),
            "r_min": values[0], "r_median": t1663.quantile(values, 50), "r_max": values[-1]}


def lean(design, rng):
    return planted(design, rng, SD, 0)


def run_forecast(dl, name, out):
    design, lay = committed(dl, name, out)
    record = summary(copies(design, lay, deals(lay["group"]), FORECAST_SEED, COPIES, lean))
    record.update(need=NEED_COPIES, **{"pass": record["p_below_01"] >= NEED_COPIES})
    t1663.dump(out, f"forecast_{name}.json", record)


def run_control(dl, name, out):
    for gate in {"IT2a", name}:
        if not t1663.load_json(out, f"forecast_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the forecast failed, so nothing more is run")
    design, lay = committed(dl, name, out)
    table = deals(lay["group"])
    positive = copies(design, lay, table, CONTROL_SEED, DRAWS, lean)
    count = sum(row["below_01"] for row in positive)
    t1663.dump(out, f"control_{name}.json",
               {**summary(positive), "draws": positive, "need": NEED_DRAWS, "pass": count >= NEED_DRAWS})
    unplanted = copies(design, lay, table, NULL_ARM_SEED, DRAWS, t1663.redeal)
    t1663.dump(out, f"null_arm_{name}.json", {**summary(unplanted), "draws": unplanted})
    both = copies(design, lay, table, BOTH_SEED, BOTH_COPIES, lambda d, rng: planted(d, rng, SD, SD))
    t1663.dump(out, f"both_arm_{name}.json", summary(both))


def agreement(x, y, table):
    """Pages whose two scores have one sign, with the same count under the permutations."""
    count = lambda a, b: sum(p * q > 0 for p, q in zip(a, b))
    agree = count(x, y)
    null = [count(a(x), b(y)) for a, b in table]
    return {"pages": len(x), "agree": agree, "share": agree / len(x), "zero_scores": sum(p * q == 0 for p, q in zip(x, y)),
            "null_mean_share": sum(null) / len(null) / len(x), "p": (1 + sum(v >= agree for v in null)) / (1 + len(null))}


def judge(x, y, groups):
    table = deals(groups)
    r, null, hits = correlate(x, y, table)
    ordered = sorted(null)
    return {"pages": len(x), "r": r, "hits": hits, "p": (1 + hits) / (1 + PERMS),
            "null_mean": math.fsum(null) / len(null), "null_q95": t1663.quantile(ordered, 95),
            "null_q99": t1663.quantile(ordered, 99), "null_max": ordered[-1],
            "agreement": agreement(x, y, table)}, ordered


def check_against_t1679(design, lay, z, name):
    stored = json.loads((ROOT / "results" / "t1679" / f"score_{name}.json").read_text())["cells"]
    theirs = {(c["page"], c["pair"]): c["z"] for c in stored}
    for k in CLASSES:
        for page, value in zip(lay["pages"], z[k]):
            if abs(theirs[page, k] - value) > 1e-12:
                raise ValueError(f"{page} {k}: the page score differs from T1679's")


def run_score(dl, name, out):
    for gate in {"IT2a", name}:
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    design, lay = committed(dl, name, out)
    z = scores(design, lay, design["observed"])
    check_against_t1679(design, lay, z, name)
    everything, null = judge(z[E], z[I], lay["group"])
    p = everything["p"]
    languages = {}
    for language in sorted(set(lay["language"])):
        keep = [n for n, v in enumerate(lay["language"]) if v == language]
        if len(keep) < 3:
            languages[language] = {"pages": len(keep), "too_few_pages": True}
            continue
        languages[language] = judge([z[E][n] for n in keep], [z[I][n] for n in keep],
                                    [lay["group"][n] for n in keep])[0]
    low, high = null[0], null[-1]
    width = (high - low) / 60
    bins = [0] * 60
    for v in null:
        bins[min(59, int((v - low) / width))] += 1
    t1663.dump(out, f"score_{name}.json", {
        "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "all": everything, "languages": languages,
        "null_histogram": {"low": low, "width": width, "counts": bins},
        "pages": [{"page": page, "language": language, "group": group, "z_e": a, "z_i": b}
                  for page, language, group, a, b in zip(lay["pages"], lay["language"], lay["group"], z[E], z[I])]})


def check():
    t1679.check()
    apply_rule()
    assert t1663.MIN_V == 2 and MAX_HITS == max(h for h in range(PERMS) if (1 + h) / (1 + PERMS) < .01)
    # 60 made-up pages, two groups, one twin per class, 40 tokens a page and class, half of them longer
    pages = [(f"p{n:02}", {"L": "AB"[n % 2]}, []) for n in range(60)]
    stream = [(n, k, ("AB"[n % 2], k, 0, 0), t % 2) for n in range(60) for k in CLASSES for t in range(40)]
    design = t1663.build(pages, iter(stream))
    design["section"] = {page: "H" for page, _, _ in pages}
    design["class_of_stratum"] = [key[1] for key in sorted({s[2] for s in stream})]
    lay = layout(design)
    assert len(lay["pages"]) == 60 and Counter(lay["group"]) == {"A/H": 30, "B/H": 30}
    table = deals(lay["group"])
    indices = list(range(60))
    for a, b in table[:20]:
        for got in (a(indices), b(indices)):
            assert sorted(got) == indices and all(n % 2 == m % 2 for n, m in enumerate(got))
    assert any(a(indices) != b(indices) for a, b in table[:20])
    rng = random.Random(1)
    for draw in (lean, t1663.redeal, lambda d, r: planted(d, r, SD, SD)):
        counts = draw(design, rng)
        for ids, _, ones in design["strata"]:
            assert sum(counts[i] for i in set(ids)) == ones
    z = scores(design, lay, lean(design, rng))
    r, null, hits = correlate(z[E], z[I], table)
    assert abs(r - statistics.correlation(z[E], z[I])) < 1e-12 and r > .5 and hits <= MAX_HITS, (r, hits)
    a, b = table[0]
    assert abs(null[0] - statistics.correlation(a(z[E]), b(z[I]))) < 1e-12
    apart = copies(design, lay, table, 2, 20, lambda d, r: planted(d, r, 0, SD))
    assert summary(apart)["p_below_01"] <= 2
    got = agreement([1.0, -1.0, 1.0], [2.0, -2.0, -1.0], [(itemgetter(0, 1, 2), itemgetter(0, 1, 2))])
    assert got["agree"] == 2 and got["null_mean_share"] == 2 / 3 and got["p"] == 1
    print("t1690 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1690"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    apply_rule()
    {"cells": run_cells, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
