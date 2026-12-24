"""T1731: do medieval scribes lean by page between a word's abbreviated and full form?

Method: results/t1731/plan.md.

Usage: t1731.py check
       t1731.py counts|control DL OUT
       t1731.py forecast|score DL OUT PART SCRATCH
       t1731.py merge forecast|score OUT SCRATCH
"""
import json
import math
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1663  # noqa: E402
import t1731_load  # noqa: E402

PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED = 10000, 1731, 17311, 17312
SD, COPIES, NEED_COPIES, DRAWS, NEED_DRAWS = 0.6, 1000, 970, 20, 18
MIN_EACH, MIN_WORDS, MIN_PASSING, PARTS, SLACK = 5, 4, 5, 2, 1e-9
VOYNICH = 3.54
t1663.PERMS, t1663.NULL_SEED = PERMS, NULL_SEED


def mid_line(ms):
    """(line, word index, fifth of the line, word) for every mid-line word."""
    for line in ms["lines"]:
        words = line[1]
        n = len(words)
        if n >= MIN_WORDS:
            for i in range(1, n - 1):
                yield line, i, 5 * i // (n - 1), words[i]


def type_of(word):
    """The full word a token stands for and 1 if it is abbreviated, or None."""
    form, abbreviated, expansion = word
    if form is None or (abbreviated and expansion is None):
        return None
    return (expansion, 1) if abbreviated else (form, 0)


def twins_of(ms):
    counts = [Counter(), Counter()]
    for _, _, _, word in mid_line(ms):
        kind = type_of(word)
        if kind:
            counts[kind[1]][kind[0]] += 1
    full, short = counts
    return {w: (full[w], short[w]) for w in sorted(full) if full[w] >= MIN_EACH and short[w] >= MIN_EACH}


def stream(ms, twins, pooled=False, context=False, gt_only=False):
    for line, _, fifth, word in mid_line(ms):
        kind = type_of(word)
        if not kind or kind[0] not in twins or (gt_only and not ms["pages"][line[0]]["gt"]):
            continue
        twin, label = kind
        group = line[2] if context else ()
        yield line[0], "all" if pooled else twin, (*group, twin, fifth), label


def build(ms, twins, pooled=False, **options):
    t1663.GLYPHS = ("all",) if pooled else tuple(twins)
    pages = [(page["id"], {}, None) for page in ms["pages"]]
    return t1663.build(pages, stream(ms, twins, pooled, **options))


def whole(design):
    return {"all": list(range(len(design["cells"])))}


def record(ms, twins):
    words = list(mid_line(ms))
    design = build(ms, twins)
    return {"language": ms["language"], "pages": len(ms["pages"]), "lines": len(ms["lines"]),
            "mid_line_words": len(words),
            "mid_line_abbreviated": sum(w[1] for *_, w in words),
            "mid_line_abbreviated_with_expansion": sum(w[1] and w[2] is not None for *_, w in words),
            "loader": dict(sorted(ms["stats"].items())),
            "twins": [{"word": w, "full": f, "abbreviated": a} for w, (f, a) in twins.items()],
            "tokens_in_strata": design["tokens"],
            "tokens_in_cells": sum(c["tokens"] for c in design["cells"]),
            "pages_with_cells": len({c["page"] for c in design["cells"]}),
            "cells": [[c["page"], c["pair"], c["tokens"], c["V"]] for c in design["cells"]]}


def committed_design(ms, key, out):
    twins = twins_of(ms)
    if record(ms, twins) != load_json(out, "counts.json")[key]:
        raise ValueError(f"{key}: counts differ from the committed file")
    return twins, build(ms, twins)


def tilt(groups, total, leans):
    """Page chances with a common odds factor that makes `total` the expected count.

    The factor does not change the distribution once the count is fixed at `total`."""
    size = sum(n for _, n, _ in groups)
    shift = math.log(total / (size - total))
    for _ in range(50):
        chances = [1 / (1 + math.exp(-(leans[page] + shift))) for page, _, _ in groups]
        excess = math.fsum(n * q for (_, n, _), q in zip(groups, chances)) - total
        spread = math.fsum(n * q * (1 - q) for (_, n, _), q in zip(groups, chances))
        if abs(excess) <= 0.1 * math.sqrt(spread):
            break
        shift -= max(-2.0, min(2.0, excess / spread))
    return chances


def stratum_groups(design):
    """[(page, tokens, cell)] and the A total, for each stratum that reaches a cell and has both forms."""
    none, out = len(design["cells"]), []
    for ids, pages, ones in design["strata"]:
        if ones in (0, len(ids)) or all(c == none for c in ids):
            continue
        counts = Counter(zip(pages, ids))
        out.append(([(page, n, cell) for (page, cell), n in sorted(counts.items())], ones))
    return out


def planted(design, strata, leans, rng):
    """A counts per cell, each page's odds of the abbreviated form moved by exp(lean).

    Exact noncentral hypergeometric with every stratum's total kept: one binomial per page,
    redrawn until they add up."""
    out = [0] * (len(design["cells"]) + 1)
    for groups, ones in strata:
        chances = tilt(groups, ones, leans)
        draw = rng.binomialvariate
        while True:
            hits = [draw(n, q) for (_, n, _), q in zip(groups, chances)]
            if sum(hits) == ones:
                break
        for (_, _, cell), h in zip(groups, hits):
            out[cell] += h
    # a stratum of one form only is the same in every redeal
    for ids, _, ones in design["strata"]:
        if ones == len(ids):
            for c in ids:
                out[c] += 1
    return out


def planted_values(design, copies, seed):
    rng = random.Random(seed)
    strata, groups = stratum_groups(design), whole(design)
    out = []
    for _ in range(copies):
        leans = [rng.gauss(0, SD) for _ in range(design["pages"])]
        out.append(t1663.statistics(design, groups, planted(design, strata, leans, rng))["all"])
    return out


def null_of(design):
    return t1663.null_values(design, whole(design))["all"]


def forecast_one(ms, key, out):
    _, design = committed_design(ms, key, out)
    if not design["cells"]:
        return {"cells": 0, "pass": False}
    null = null_of(design)
    q99 = t1663.quantile(null, 99)
    values = sorted(planted_values(design, COPIES, FORECAST_SEED))
    above = sum(v - SLACK > q99 for v in values)
    return {"cells": len(design["cells"]), "null_median": t1663.quantile(null, 50), "null_q99": q99,
            "null_max": null[-1], "copies": COPIES, "above_q99": above, "need": NEED_COPIES,
            "pass": above >= NEED_COPIES, "planted_min": values[0],
            "planted_median": t1663.quantile(values, 50), "planted_max": values[-1]}


def qualifying(out):
    forecast = load_json(out, "forecast.json")
    order = load_json(out, "order.json")
    return [key for key in order if forecast[key]["pass"]], forecast


def run_control(corpus, out):
    passed, forecast = qualifying(out)
    if len(passed) < MIN_PASSING:
        raise SystemExit(f"{len(passed)} manuscripts qualify, so nothing more is run")
    key = passed[0]
    _, design = committed_design(corpus[key], key, out)
    values = planted_values(design, DRAWS, CONTROL_SEED)
    above = sum(v - SLACK > forecast[key]["null_q99"] for v in values)
    dump(out, "control.json", {"manuscript": key, "null_q99": forecast[key]["null_q99"], "draws": values,
                               "above_q99": above, "need": NEED_DRAWS, "pass": above >= NEED_DRAWS})


def reading(design):
    """The observed mean z squared against its own null, or None without cells."""
    if not design["cells"]:
        return None
    observed = t1663.statistics(design, whole(design), design["observed"])["all"]
    null = null_of(design)
    result = t1663.judge(observed, null)
    result.update(cells=len(design["cells"]), above_q99=observed - SLACK > result["null_q99"])
    return result


def score_one(ms, key, out):
    twins, design = committed_design(ms, key, out)
    deciding = reading(design)
    if deciding["null_q99"] != load_json(out, "forecast.json")[key]["null_q99"]:
        raise ValueError(f"{key}: null differs from the forecast's")
    side = {"one_cell_per_page": reading(build(ms, twins, pooled=True))}
    if ms["language"] == "Middle Dutch":
        side["scribe_and_work_held"] = reading(build(ms, twins, context=True))
        side["ground_truth_pages_only"] = reading(build(ms, twins, gt_only=True))
        labels = [ms["pages"][p]["gt"] for p, *_ in stream(ms, twins)]
        side["ground_truth_token_share"] = sum(labels) / len(labels)
    return {"language": ms["language"], **deciding, "not_deciding": side}


def verdict(passes, total):
    if total < MIN_PASSING:
        return "undecided"
    return "supported" if 2 * passes >= total else "refuted" if passes == 0 else "mixed"


def merge(phase, out, scratch):
    merged = {}
    for part in range(PARTS):
        merged.update(load_json(scratch, f"{phase}_{part}.json"))
    if phase == "score":
        passes = sum(m["above_q99"] for m in merged.values())
        merged = {"manuscripts": merged, "qualifying": len(merged), "above_own_q99": passes,
                  "verdict": verdict(passes, len(merged)), "voynich_mean_z2": VOYNICH}
    dump(out, f"{phase}.json", merged)


def dump(out, name, data):
    Path(out).mkdir(parents=True, exist_ok=True)
    (Path(out) / name).write_text(json.dumps(data, indent=1, sort_keys=True, ensure_ascii=False) + "\n",
                                  encoding="utf-8")


def load_json(out, name):
    return json.loads((Path(out) / name).read_text(encoding="utf-8"))


def check():
    load = t1731_load
    written = [("dē", True), ("e\ue5dc", True), ("maer", False), ("mes-", False), ("dꝫ", True)]
    full = ["den", "ende", "maer", "meshaghen", "dat"]
    assert load.align(written, full) == [(0, 0), (1, 1), (2, 2), (4, 4)], load.align(written, full)
    assert load.align([("a", False), ("b", False)], ["b"]) == [(1, 0)]
    stats = Counter()
    assert load.german_line("vechn̄ ſol fu\u0364r", "vechen sol fu\u0364r", stats) == [
        ("vechn̄", True, "vechen"), ("sol", False, None), (load.fold("fu\u0364r"), False, None)]
    assert load.german_line("a b", "a", stats) == [(None, False, None)] * 2
    words = [("x", False, None)] + [("de", False, None), ("dē", True, "de")] * 5 + [("x", False, None)]
    ms = {"language": "German", "pages": [{"id": "p"}], "lines": [(0, words)], "stats": stats}
    assert twins_of(ms) == {"de": (5, 5)}
    got = list(stream(ms, twins_of(ms)))
    assert len(got) == 10 and got[0] == (0, "de", ("de", 0), 0) and got[-1] == (0, "de", ("de", 4), 1)
    # planted draws against the exact distribution of two pages
    design = {"cells": [0, 1], "strata": [([0] * 6 + [1] * 4, [0] * 6 + [1] * 4, 5)]}
    leans, rng = [0.8, -0.8], random.Random(1)
    weight = {x: math.comb(6, x) * math.comb(4, 5 - x) * math.exp(0.8 * x - 0.8 * (5 - x)) for x in range(1, 6)}
    mean = sum(x * w for x, w in weight.items()) / sum(weight.values())
    strata = stratum_groups({**design, "cells": [0, 1]})
    draws = [planted(design, strata, leans, rng) for _ in range(40000)]
    assert all(d[0] + d[1] == 5 for d in draws)
    assert abs(sum(d[0] for d in draws) / len(draws) - mean) < 0.02, mean
    assert verdict(0, 4) == "undecided" and verdict(3, 6) == "supported"
    assert verdict(0, 5) == "refuted" and verdict(2, 5) == "mixed"
    print("check passed")


def main():
    phase, *args = sys.argv[1:]
    if phase == "check":
        return check()
    if phase == "merge":
        return merge(args[0], args[1], args[2])
    dl, out = args[0], args[1]
    corpus = t1731_load.corpus(dl)
    if phase == "counts":
        dump(out, "order.json", list(corpus))
        dump(out, "counts.json", {key: record(ms, twins_of(ms)) for key, ms in corpus.items()})
    elif phase == "control":
        run_control(corpus, out)
    else:
        part, scratch = int(args[2]), args[3]
        if phase == "forecast":
            keys, one = list(corpus), forecast_one
        else:
            if not load_json(out, "control.json")["pass"]:
                raise SystemExit("the positive control failed, so nothing is scored")
            keys, one = qualifying(out)[0], score_one
        results = {}
        for key in keys[part::PARTS]:
            results[key] = one(corpus[key], key, out)
            print(key, "done", flush=True)
        dump(scratch, f"{phase}_{part}.json", results)


if __name__ == "__main__":
    main()
