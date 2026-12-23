#!/usr/bin/env python3
"""Recount of the T132/T133 table: odd against even words and lines in ZL3b."""
import csv
import hashlib
import json
import math
import random
import re
import statistics
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
DRAWS = 200
SEEDS = {("words", "A"): 1369001, ("words", "B"): 1369002,
         ("lines", "A"): 1369003, ("lines", "B"): 1369004}

PAGE = re.compile(r"^<([^.>]+)>\s*(?:<!(.*)>)?\s*$")
LOCUS = re.compile(r"^<([^.>]+)\.[^,>]+,.([A-Z])[^>]*>\s+(\S.*)$")


def words_of(text, braces):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[^>]*>", "", text.replace("<->", "."))
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"@\d+;", "", text)
    if braces == "delete":
        text = re.sub(r"\{[^}]*\}", "", text)
    words = (re.sub("[^a-z]", "", w.lower()) for w in re.split(r"[.,]", text))
    return [w for w in words if w]


def load(path, braces):
    """Return {lang: {page: [(starts_paragraph, words)]}} for the P loci."""
    out = {"A": {}, "B": {}}
    lang = page = None
    for raw in path.read_text(encoding="latin-1").splitlines():
        if not raw.startswith("<"):
            continue
        head = PAGE.match(raw)
        if head:
            page = head.group(1)
            found = re.search(r"\$L=(\w)", head.group(2) or "")
            lang = found.group(1) if found else None
            continue
        locus = LOCUS.match(raw)
        if not locus:
            sys.exit(f"unparsed line: {raw}")
        assert locus.group(1) == page, raw
        if locus.group(2) != "P" or lang not in out:
            continue
        text = locus.group(3).rstrip()
        out[lang].setdefault(page, []).append(("<%>" in text, words_of(text, braces)))
    return out


def jsd(a, b):
    na, nb = sum(a.values()), sum(b.values())
    total = 0.0
    for g in sorted(set(a) | set(b)):
        p, q = a[g] / na, b[g] / nb
        m = (p + q) / 2
        if p:
            total += p * math.log2(p / m) / 2
        if q:
            total += q * math.log2(q / m) / 2
    return total


def split_js(blocks, first, rng=None):
    """JS between the units `first` picks in each block and the rest; rng shuffles each block."""
    one, two = Counter(), Counter()
    n_one = n_two = 0
    for block, picks in zip(blocks, first):
        units = list(block)
        if rng:
            rng.shuffle(units)
        for unit, pick in zip(units, picks):
            (one if pick else two).update(unit)
            n_one += pick
            n_two += not pick
    return jsd(one, two), n_one, n_two, sum(one.values()), sum(two.values())


def measure(blocks, first, seed):
    real, n_one, n_two, g_one, g_two = split_js(blocks, first)
    rng = random.Random(seed)
    draws = [split_js(blocks, first, rng)[0] for _ in range(DRAWS)]
    mean = statistics.fmean(draws)
    below = sum(d < real for d in draws)
    return {"blocks": len(blocks), "units": [n_one, n_two], "glyphs": [g_one, g_two],
            "real": real, "mean": mean, "sd": statistics.stdev(draws), "ratio": real / mean,
            "below": below, "share": below / DRAWS, "max": max(draws)}


def word_blocks(pages):
    blocks = [words[1:-1] for lines in pages.values() for _, words in lines if len(words) >= 3]
    return blocks, [[i % 2 == 0 for i in range(len(b))] for b in blocks]


def line_blocks(pages):
    blocks, first = [], []
    for lines in pages.values():
        kept = [(n, words) for n, (start, words) in enumerate(lines, 1) if not start]
        if kept:
            blocks.append([[g for w in words for g in w] for _, words in kept])
            first.append([n % 2 == 1 for n, _ in kept])
    return blocks, first


def run(path, braces, bump):
    data = load(path, braces)
    out = {}
    for test, make in (("lines", line_blocks), ("words", word_blocks)):
        for lang in "AB":
            blocks, first = make(data[lang])
            out[f"{lang} {test}"] = measure(blocks, first, SEEDS[test, lang] + bump)
    return out


# name, printed real, mean, ratio, percentile, line in results/t130_133.md
TABLE = [("A lines", .00047, .00066, .71, .18, 19), ("A words", .00125, .00066, 1.89, 1.0, 20),
         ("B lines", .00022, .00031, .72, .17, 21), ("B words", .00060, .00025, 2.38, 1.0, 22)]
F131 = {"A words": 1.89, "B words": 2.38}


def share_tol(target, own):
    if own in (0, 1) or target in (0, 1):
        bar = (round(target * DRAWS) + round(own * DRAWS) + 1) / (2 * DRAWS + 2)
        var = 2 * bar * (1 - bar) / DRAWS
    else:
        var = (target * (1 - target) + own * (1 - own)) / DRAWS
    return 4 * math.sqrt(var) + .005


def checks(res):
    rows = []
    for name, real, mean, ratio, share, line in TABLE:
        r = res[name]
        se = r["sd"] / math.sqrt(DRAWS)
        ratio_tol = 4 * math.sqrt(2) * r["ratio"] * se / r["mean"] + .005
        where = f"results/t130_133.md:{line}"
        rows += [(f"{name} real JS", where, real, r["real"], .000005),
                 (f"{name} split mean", where, mean, r["mean"], 4 * math.sqrt(2) * se + .000005),
                 (f"{name} ratio", where, ratio, r["ratio"], ratio_tol),
                 (f"{name} percentile", where, share, r["share"], share_tol(share, r["share"]))]
    for name, ratio in F131.items():
        r = res[name]
        ratio_tol = 4 * math.sqrt(2) * r["ratio"] * r["sd"] / math.sqrt(DRAWS) / r["mean"] + .005
        rows += [(f"F131 {name} ratio", "findings.csv:132", ratio, r["ratio"], ratio_tol),
                 (f"F131 {name} share of splits below", "findings.csv:132", 1.0, r["share"],
                  share_tol(1.0, r["share"]))]
    return [(n, w, t, o, tol, abs(o - t) <= tol) for n, w, t, o, tol in rows]


def call(res):
    words = [res["A words"], res["B words"]]
    if any(r["share"] > .99 and r["ratio"] >= 1.5 for r in words):
        return "interleaving-like"
    if all(r["share"] < .90 for r in words):
        return "refuted"
    return "neither"


def main():
    path = Path(sys.argv[1])
    out_dir = ROOT / "results" / "t1369"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SHA, "input differs from the plan"
    keep, delete = run(path, "keep", 0), run(path, "delete", 100)
    (out_dir / "counts.json").write_text(json.dumps(
        {"braces_kept": keep, "braces_deleted": delete,
         "call": {"braces_kept": call(keep), "braces_deleted": call(delete)}}, indent=1) + "\n")
    with (out_dir / "checks.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "source", "T133", "recount", "tolerance", "pass",
                    "recount_braces_deleted", "pass_braces_deleted"])
        for a, b in zip(checks(keep), checks(delete)):
            name, where, target, own, tol, ok = a
            w.writerow([name, where, target, f"{own:.6g}", f"{tol:.3g}", ok, f"{b[3]:.6g}", b[5]])
        w.writerow(["call", "tasks.csv:134", "interleaving-like", call(keep), "exact",
                    call(keep) == "interleaving-like", call(delete),
                    call(delete) == "interleaving-like"])
    for label, res in (("kept", keep), ("deleted", delete)):
        for name, r in res.items():
            print(f"{label:8}{name:8} units {r['units']} glyphs {r['glyphs']} "
                  f"real {r['real']:.5f} mean {r['mean']:.5f} ratio {r['ratio']:.2f} "
                  f"share {r['share']:.3f}")
        print(label, "failing:", [c[0] for c in checks(res) if not c[5]], "call:", call(res))


main()
