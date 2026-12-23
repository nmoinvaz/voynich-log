"""T1624: is the mid-line drift carried by the previous word's ending? Method: results/t1624/plan.md.

Usage: t1624.py check | pairs DL | control DL | score DL  [--out DIR]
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
T1600_AT = "27611ce778d06510d6d4f343433f6af5a334bc8d:scripts/t1600.py"
T1600_SHA = "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237"


def load_t1600():
    """T1600's loader and twin lists, read from the commit that holds them."""
    source = subprocess.run(["git", "-C", str(ROOT), "show", T1600_AT], check=True, capture_output=True).stdout
    if hashlib.sha256(source).hexdigest() != T1600_SHA:
        raise ValueError("t1600.py differs from the plan")
    module = types.ModuleType("t1600")
    module.__file__ = str(ROOT / "scripts" / "t1600.py")
    exec(compile(source, module.__file__, "exec"), module.__dict__)
    module.FILES["IT2a"] = "IT2a-n.txt"
    return module


T = load_t1600()
PAIRS, LABEL, EPS = T.GLYPH_PAIRS, T.LABEL, T.EPS
FILES = ("IT2a", "GC2a")
ENDINGS = ("y", "n", "l", "r", "s", "m", "o", "other")
SEED, PERMUTATIONS, DRAWS, SHIFT = 1624, 10000, 20, 0.03


def ending(word):
    last = T.GLYPH.findall(word)[-1]
    return last if last in ENDINGS else "other"


def mid_words(lines):
    """Mid-line words of lines that keep dropped words as None: (word, ending before it or None, i, n)."""
    out = []
    for _, _, raw in lines:
        kept = [k for k, w in enumerate(raw) if w is not None]
        if len(kept) < 4:
            continue
        for i in range(1, len(kept) - 1):
            k = kept[i]
            before = raw[k - 1]
            out.append((raw[k], None if before is None else ending(before), i, len(kept)))
    return out


def read(dl, name):
    return mid_words(T.read(dl, name, keep_places=True))


def rightwardness(i, n):
    return i / (n - 1)


def step(i, n):
    """Gain from moving one slot right without becoming the last word."""
    return 1 / (n - 1) if i <= n - 3 else 0.0


def cells_of(words, pairs):
    """(twin pair, ending, A tokens, B tokens) for every cell that holds both twins; a token is (i, n)."""
    tokens = {w: {} for pair in pairs for w in pair}
    for word, end, i, n in words:
        if word in tokens and end is not None:
            tokens[word].setdefault(end, []).append((i, n))
    return [(pair, end, tokens[pair[0]][end], tokens[pair[1]][end])
            for pair in pairs for end in ENDINGS if end in tokens[pair[0]] and end in tokens[pair[1]]]


def values(cells):
    return [([rightwardness(*t) for t in a], [rightwardness(*t) for t in b]) for _, _, a, b in cells]


def pooled(cells):
    """The same tokens with the endings merged: one cell per twin pair."""
    out = {}
    for pair, _, a, b in cells:
        cell = out.setdefault(pair, (pair, None, [], []))
        cell[2].extend(a)
        cell[3].extend(b)
    return list(out.values())


def statistic(vals):
    num = den = 0.0
    for a, b in vals:
        w = len(a) + len(b)
        num += w * (sum(a) / len(a) - sum(b) / len(b))
        den += w
    return num / den


def null(vals, permutations=PERMUTATIONS):
    """Sorted values of D with the A/B labels permuted within cells."""
    rnd = random.Random(SEED)
    plan, weight, base = [], 0, 0.0
    for a, b in vals:
        both, na, nb = a + b, len(a), len(b)
        w, total = na + nb, math.fsum(both)
        coefficient = w / na + w / nb
        weight += w
        base -= w * total / nb
        # draw the smaller side; the A sum is then the draw or its complement
        if na <= nb:
            plan.append((both, na, coefficient))
        else:
            plan.append((both, nb, -coefficient))
            base += coefficient * total
    out = []
    sample = rnd.sample
    for _ in range(permutations):
        x = base
        for both, k, c in plan:
            x += c * sum(sample(both, k))
        out.append(x / weight)
    out.sort()
    return out


def p_value(d, dist):
    return (1 + sum(v >= d - EPS for v in dist)) / (1 + len(dist))


def move_probability(cells):
    num = den = 0.0
    for _, _, a, b in cells:
        both = a + b
        num += sum(step(*t) for t in both)
        den += len(both)
    return SHIFT / (num / den)


def copy_of(cells, seed, p):
    """Labels permuted within cells, then each A token moved one slot right with probability p."""
    rnd = random.Random(seed)
    out = []
    for _, _, a, b in cells:
        both = a + b
        rnd.shuffle(both)
        left = [rightwardness(i, n) + (step(i, n) if rnd.random() < p else 0.0) for i, n in both[:len(a)]]
        out.append((left, [rightwardness(*t) for t in both[len(a):]]))
    return out


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def run_pairs(dl, out):
    data, md = {}, ["# T1624 twin pairs", "", "Mid-line token counts only; no position is read.", ""]
    for name in FILES:
        lines = T.read(dl, name)
        counts = T.mid_counts(lines)
        lists = T.twins(counts)
        data[name] = {"lines": len(lines), "mid_tokens": sum(counts.values()),
                      "pairs": {g: [[a, b, counts[a], counts[b]] for a, b in v] for g, v in lists.items()}}
        md += [f"## {name}" + (" (deciding)" if name == "IT2a" else " (exploratory)"), "",
               f"{len(lines):,} lines, {sum(counts.values()):,} mid-line tokens.", ""]
        for g in PAIRS:
            md += [f"### {LABEL[g]}: {len(lists[g])} twin pairs", "", "| A | B | A tokens | B tokens |",
                   "|---|---|---:|---:|"]
            md += [f"| `{a}` | `{b}` | {counts[a]} | {counts[b]} |" for a, b in lists[g]]
            md.append("")
    dump(out, "pairs.json", data)
    (out / "pairs.md").write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def stored_pairs(out, dl, name):
    stored = json.loads((out / "pairs.json").read_text())[name]["pairs"]
    lists = {g: [(a, b) for a, b, _, _ in stored[g]] for g in PAIRS}
    if lists != T.twins(T.mid_counts(T.read(dl, name))):
        raise ValueError(f"{name}: committed pair lists differ from the loader")
    return lists


def run_control(dl, out):
    words, lists = read(dl, "IT2a"), stored_pairs(out, dl, "IT2a")
    data = {}
    for g in PAIRS:
        cells = cells_of(words, lists[g])
        row = {"twins": len(lists[g]), "cells": len(cells), "tokens": sum(len(c[2]) + len(c[3]) for c in cells)}
        data[g] = row
        if not cells:
            row["gate"] = False
            continue
        row["move_probability"] = p = move_probability(cells)
        if p > 1:
            row["gate"] = False
            continue
        # unplanted copies keep each cell's positions, so they share the manuscript's null
        shared = null(values(cells))
        for arm, q in (("planted", p), ("unplanted", 0.0)):
            draws = []
            for k in range(DRAWS):
                vals = copy_of(cells, f"{SEED}:{arm}:{g}:{k}", q)
                d = statistic(vals)
                draws.append({"D": d, "p": p_value(d, null(vals) if q else shared)})
                print(g, arm, k, f"{d:+.4f}", f"{draws[-1]['p']:.4f}", flush=True)
            row[arm] = {"draws": draws, "passes": sum(r["p"] < 0.01 for r in draws),
                        "mean_D": sum(r["D"] for r in draws) / DRAWS}
        row["gate"] = row["planted"]["passes"] >= 18 and row["unplanted"]["passes"] <= 1
    dump(out, "control.json", data)
    md = ["# T1624 control (IT2a)", "",
          "Copies with labels permuted within cells; planted copies shift A tokens. A copy passes at p below .01.",
          "Bars: 18 or more of 20 planted pass, 1 or fewer of 20 unplanted.", "",
          "| Pair | Twins | Cells | Tokens | Move probability | Mean planted D | Mean unplanted D | Planted pass "
          "| Unplanted pass | Gate |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for g, r in data.items():
        md.append(f"| {LABEL[g]} | {r['twins']} | {r['cells']} | {r['tokens']} | {r['move_probability']:.4f} | "
                  f"{r['planted']['mean_D']:+.4f} | {r['unplanted']['mean_D']:+.4f} | {r['planted']['passes']}/20 | "
                  f"{r['unplanted']['passes']}/20 | {'passes' if r['gate'] else '**fails**'} |")
    (out / "control.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def score_pair(words, pairs):
    cells = cells_of(words, pairs)
    vals, merged = values(cells), values(pooled(cells))
    d, u = statistic(vals), statistic(merged)
    dist, udist = null(vals), null(merged)
    every = {}
    for word, _, i, n in words:
        cell = every.setdefault(word, [0, 0.0])
        cell[0] += 1
        cell[1] += rightwardness(i, n)
    full, _, ahead, _ = T.statistic(pairs, every)
    return {"twins": len(pairs), "twins_used": len({c[0] for c in cells}), "cells": len(cells),
            "tokens": sum(len(a) + len(b) for a, b in vals), "D_stratified": d, "p": p_value(d, dist),
            "q99": T.percentile99(dist), "D_unstratified": u, "p_unstratified": p_value(u, udist),
            "share": d / u if u > 0 else None, "D_all_tokens": full, "twins_ahead_all_tokens": ahead,
            "by_ending": by_ending(cells)}


def by_ending(cells):
    out = {}
    for end in ENDINGS:
        part = [c for c in cells if c[1] == end]
        if part:
            out[end] = {"cells": len(part), "tokens": sum(len(c[2]) + len(c[3]) for c in part),
                        "D": statistic(values(part))}
    return out


def outcome(row):
    if row is None:
        return "undecided"
    if row["D_unstratified"] <= 0 or row["p_unstratified"] >= 0.05:
        return "undecided"
    if row["p"] < 0.01 and row["share"] >= 0.5:
        return "place"
    if row["share"] < 0.25 or row["p"] > 0.05:
        return "junction"
    return "neither"


def verdict(outcomes, control_failed):
    got = list(outcomes.values())
    if got.count("place") >= 2:
        return "supported"
    if got.count("junction") >= 2:
        return "refuted"
    if len(got) - got.count("undecided") < 2:
        return "control-failed" if control_failed >= 2 else "undecided"
    return "mixed"


def thirds(words):
    """Previous endings of mid-line words by third of the line."""
    counts = [[0] * len(ENDINGS) for _ in range(3)]
    for _, end, i, n in words:
        if end is not None:
            counts[min(2, 3 * i // (n - 1))][ENDINGS.index(end)] += 1
    return {"tokens": [sum(c) for c in counts],
            "shares": {e: [c[k] / sum(c) for c in counts] for k, e in enumerate(ENDINGS)}}


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    data = {}
    for name in FILES:
        words, lists = read(dl, name), stored_pairs(out, dl, name)
        graded = [g for g in PAIRS if name != "IT2a" or control[g]["gate"]]
        data[name] = {"pairs": {g: score_pair(words, lists[g]) for g in graded}, "endings": thirds(words),
                      "mid_tokens": len(words), "no_previous": sum(w[1] is None for w in words)}
    outcomes = {g: outcome(data["IT2a"]["pairs"].get(g)) for g in PAIRS}
    failed = sum(not control[g]["gate"] for g in PAIRS)
    data["outcomes"], data["verdict"] = outcomes, verdict(outcomes, failed)
    dump(out, "score.json", data)
    words = {"place": "habit of place", "junction": "carried by the junction", "neither": "neither",
             "undecided": "undecided"}
    md = ["# T1624 score", "", f"Verdict: **{data['verdict']}**. " +
          ", ".join(f"{LABEL[g]}: {words[v]}" for g, v in outcomes.items()) + "."]
    for name in FILES:
        block = data[name]
        md += ["", f"## {name}" + (" (deciding)" if name == "IT2a" else " (exploratory, no control)"), "",
               f"{block['mid_tokens']:,} mid-line words, {block['no_previous']} with an unreadable previous word.", "",
               "| Pair | Twins used | Cells | Tokens | Stratified D | p | Null q99 | Unstratified D | p | Share "
               "| T1607-style D, all tokens | Twins ahead |",
               "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
        for g, r in block["pairs"].items():
            share = "-" if r["share"] is None else f"{r['share']:.3f}"
            md.append(f"| {LABEL[g]} | {r['twins_used']}/{r['twins']} | {r['cells']} | {r['tokens']} | "
                      f"{r['D_stratified']:+.4f} | {r['p']:.4f} | {r['q99']:+.4f} | {r['D_unstratified']:+.4f} | "
                      f"{r['p_unstratified']:.4f} | {share} | {r['D_all_tokens']:+.4f} | "
                      f"{r['twins_ahead_all_tokens']}/{r['twins']} |")
        md += ["", "Stratified D within one previous ending (tokens in brackets), not deciding:", "",
               "| Pair | " + " | ".join(ENDINGS) + " |", "|---|" + "---:|" * len(ENDINGS)]
        for g, r in block["pairs"].items():
            md.append(f"| {LABEL[g]} | " + " | ".join(
                f"{r['by_ending'][e]['D']:+.3f} ({r['by_ending'][e]['tokens']})" if e in r["by_ending"] else "-"
                for e in ENDINGS) + " |")
        e = block["endings"]
        md += ["", "Previous word's last glyph, as a share of mid-line words, by third of the line:", "",
               "| Ending | first third | middle third | last third |", "|---|---:|---:|---:|"]
        md += [f"| {end} | " + " | ".join(f"{100 * v:.1f}%" for v in e["shares"][end]) + " |" for end in ENDINGS]
        md.append("| words | " + " | ".join(f"{v:,}" for v in e["tokens"]) + " |")
    (out / "score.md").write_text("\n".join(md) + "\n", encoding="utf-8")


def check():
    assert [ending(w) for w in ("daiin", "chy", "okch", "qo", "chee")] == ["n", "y", "other", "o", "other"]
    lines = [("A", "1", ["ol", None, "chy", "shy", "dar", "am"])]
    got = mid_words(lines)
    assert got == [("chy", None, 1, 5), ("shy", "y", 2, 5), ("dar", "y", 3, 5)], got
    assert mid_words([("A", "1", ["a", "b", None, "c"])]) == []
    assert step(2, 5) == 0.25 and step(3, 5) == 0.0
    words = [("chy", "y", 3, 5), ("shy", "y", 1, 5), ("chy", "n", 2, 5), ("shy", "l", 1, 5)]
    cells = cells_of(words, [("chy", "shy")])
    assert [c[1] for c in cells] == ["y"]
    assert statistic(values(cells)) == 0.5 and len(pooled(cells)) == 1
    dist = null(values(cells), 200)
    assert set(dist) == {-0.5, 0.5} and p_value(0.5, dist) < 0.7
    vals = [([0.1, 0.2, 0.9], [0.4]), ([0.3], [0.5, 0.6])]
    seen = sorted({round(v, 9) for v in null(vals, 2000)})
    exact = set()
    one, two = vals[0][0] + vals[0][1], vals[1][0] + vals[1][1]
    for i in range(4):
        for j in range(3):
            exact.add(round(statistic([([v for k, v in enumerate(one) if k != i], [one[i]]),
                                       ([two[j]], [v for k, v in enumerate(two) if k != j])]), 9))
    assert seen == sorted(exact), (seen, sorted(exact))
    moved = copy_of(cells, "s", 1.0)
    assert moved[0][0][0] in (0.5, 0.75)
    base = {"D_unstratified": 0.04, "p_unstratified": 0.001, "p": 0.001, "share": 0.9}
    assert outcome(base) == "place" and outcome(dict(base, share=0.2)) == "junction"
    assert outcome(dict(base, share=0.4)) == "neither" and outcome(dict(base, p=0.02)) == "neither"
    assert outcome(dict(base, p=0.06)) == "junction" and outcome(dict(base, p_unstratified=0.2)) == "undecided"
    assert verdict({"ch": "place", "o": "place", "t": "junction"}, 0) == "supported"
    assert verdict({"ch": "place", "o": "junction", "t": "neither"}, 0) == "mixed"
    assert verdict({"ch": "place", "o": "undecided", "t": "undecided"}, 2) == "control-failed"
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1624"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"pairs": run_pairs, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
