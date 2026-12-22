"""T738. Whether the line-edge word lengths appear at drawing gaps. Plan: results/t738/plan.md.
Usage: t738_gaps.py REPO BIBLES SCRIPTS DL fixture|gate|score [--mutate=]"""
from collections import Counter
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
import json
from math import isclose
from pathlib import Path
from random import Random
import re
from statistics import fmean, pstdev
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t667_length as prior
import t693_hands as by_hand
import vx
from t328_gap_junction import lines as t328_lines
from t636_roles import row, table

old = prior.old
ROOT = Path(__file__).resolve().parents[1] / "results"
READINGS, TARGETS, SCOPES = ("ZL3b", "IT2a"), ("First", "Last"), ("segment", "interior", "line")
TRIALS, NEED, DRAWS, SEED = 20, 16, 2000, 738
GAP = ".GAP."


def check(ok, message):
    if not ok:
        raise ValueError(message)


def segments(tokens, fault=""):
    """Split a line's tokens at gaps that have a readable word on both sides."""
    parts = [[]]
    for x in tokens:
        if x == GAP:
            parts.append([])
        else:
            parts[-1].append(x)
    parts = [p for p in parts if p]
    out = parts[:1]
    for i in range(1, len(parts)):
        readable = [any(w for p in side for w in p) for side in (parts[:i], parts[i:])]
        if all(readable) or fault == "segment":
            out.append(list(parts[i]))
        else:
            out[-1] = out[-1] + parts[i]
    return out


def read(path):
    """(section, page, segments) per paragraph line, T328's reading with unreadable words kept as None."""
    lang = {}
    for raw in open(path, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", GAP)
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        tokens = []
        for x in t.split("."):
            if x == "GAP":
                tokens.append(GAP)
            elif x:
                tokens.append(vx.glyphs(x) if re.fullmatch(r"[a-z]+", x) else None)
        if any(w and w != GAP for w in tokens) and lang.get(m[1]):
            yield lang[m[1]], m[1], segments(tokens)


def flags(segs):
    words, gaps, pending = [], [], False
    for i, seg in enumerate(segs):
        pending = pending or i > 0
        for w in seg:
            if w:
                words.append(w)
                gaps.append(pending and len(words) > 1)
                pending = False
    return words, gaps


def targets(segs, fault=""):
    """(target name, {scope: [target length, *other lengths]}) for each target of a line."""
    line = [w for seg in segs for w in seg]
    start = 0
    for i, seg in enumerate(segs):
        at = range(start, start+len(seg))
        start += len(seg)
        words = [(j, w) for j, w in zip(at, seg) if w]
        if len(words) < 3:
            continue
        for name, k, use in (("First", 0, i > 0), ("Last", -1, i < len(segs)-1)):
            if fault == "target":
                use = True
            if not use or not seg[k]:
                continue
            j = at[k]
            own = len(line[j])
            found = {"segment": [own] + [len(w) for q, w in words if q != j],
                     "interior": [own] + [len(w) for q, w in words
                                          if q != j and (0 < q < len(line)-1 or fault == "interior")],
                     "line": [own] + [len(w) for q, w in enumerate(line) if w and q != j]}
            if len(found["interior"]) < 3:
                del found["interior"]
            yield name, found


@lru_cache(maxsize=None)
def draws(n):
    rng = Random(SEED)
    return np.array([rng.choices(range(n), k=n) for _ in range(DRAWS)])


def page_ci(pages, values, fault=""):
    ids = {}
    group = [ids.setdefault(p, len(ids)) for p in pages]
    totals = np.bincount(group, weights=values)
    counts = np.bincount(group)
    take = draws(len(ids))
    if fault == "page":
        take = np.zeros_like(take)
    lo, hi = np.percentile(totals[take].sum(axis=1)/counts[take].sum(axis=1), [2.5, 97.5])
    return fmean(values), float(lo), float(hi)


def beyond(lo, hi, side, fault=""):
    """Whether an interval excludes 0 on the side of a trait."""
    if fault == "side":
        side = -side
    return lo > 0 if side > 0 else hi < 0


def gate_cell(rows, sd, trait, fault=""):
    pages = [p for p, _ in rows]
    base = [sorted(w) for _, w in rows]
    shift, side = trait/2, 1 if trait > 0 else -1
    rng = Random(SEED)
    found = noisy = 0
    points = []
    for _ in range(TRIALS):
        shuffled = [w.copy() for w in base]
        for w in shuffled:
            rng.shuffle(w)
        before = [old.d(w, sd, 0) for w in shuffled]
        after = [old.d([w[0]+shift*sd, *w[1:]], sd, 0) for w in shuffled]
        check(isclose(fmean(after)-fmean(before), shift, abs_tol=1e-12), "planted D shift failed")
        noisy += beyond(*page_ci(pages, before)[1:], side)
        point, lo, hi = page_ci(pages, after)
        points.append(point)
        found += beyond(lo, hi, side, fault)
    return dict(targets=len(rows), pages=len(set(pages)), shift=shift, found=found, noisy=noisy,
                mean=fmean(points), ok=found >= NEED)


def verdict(cells):
    """cells holds (testable, trait, point, low, high) for A and B."""
    live = [c for c in cells if c[0]]
    if not live:
        return "no verdict"
    if all(beyond(lo, hi, 1 if trait > 0 else -1) for _, trait, _, lo, hi in live):
        return "run trait"
    if all(lo <= 0 <= hi and abs(point) < abs(trait)/2 for _, trait, point, lo, hi in live):
        return "margin trait"
    return "mixed"


def keys():
    return [f"{name}-{section}" for name in READINGS for section in "AB"]


def traits(repo, dl):
    """T667's continuing-line SD and line traits, checked against its published rows."""
    published = (ROOT / "t667/tables.md").read_text().splitlines()
    out = {}
    for key, blocks in old.lines.voynich(repo, dl):
        if key not in keys():
            continue
        main = old.lines.collect(blocks, False)[0]
        sd = pstdev(x for r in main for x in r[1])
        out[key] = dict(sd=sd)
        for target, label, pos, sample in (("First", "First", 0, [r for r in main if r[2]]),
                                           ("Last", "Main", -1, main)):
            avg, lo, hi = old.page_ci([r[0] for r in sample], [old.d(r[1], sd, pos) for r in sample])
            check(f"| {key} | {label} | {len(sample)} | {avg:+.5f} | {lo:+.5f} | {hi:+.5f} |" in published,
                  f"T667 {label} row changed for {key}")
            out[key][target] = avg
    check(sorted(out) == sorted(keys()), "reading set changed")
    return out


def load(dl):
    cells = {(k, t, s): [] for k in keys() for t in TARGETS for s in SCOPES}
    kept = {}
    for name in READINGS:
        path = dl / "ivtff" / f"{name}-n.txt"
        rows = list(read(path))
        theirs = [(lg, page, words, gaps) for lg, page, words, gaps, _, _ in t328_lines(path)]
        check([(lg, page, *flags(segs)) for lg, page, segs in rows] == theirs, "segments differ from T328")
        check(all(len(old.lines.glyphs("".join(w))) == len(w) for _, _, words, _ in theirs for w in words),
              "glyph lengths differ from T667's")
        for section, page, segs in rows:
            for target, found in targets(segs):
                for scope, words in found.items():
                    cells[f"{name}-{section}", target, scope].append((page, words))
        kept[name] = rows
    return cells, kept


def gate(cells, trait):
    print("# T738 · Power gate")
    print(f"\nHalf the line trait planted in shuffled sorted segments, {TRIALS} trials per cell. Testable needs {NEED}.")
    print("Noisy counts unplanted trials found the same way.")
    table("Line traits", "Cell Word-SD First-D Last-D")
    for k in keys():
        row(k, f"{trait[k]['sd']:.5f}", f"{trait[k]['First']:+.5f}", f"{trait[k]['Last']:+.5f}")
    out = {}
    for scope in SCOPES:
        table(f"Gate: {scope}", "Cell Target Targets Pages Planted Mean-planted-D Found Noisy Gate")
        for k in keys():
            for target in TARGETS:
                r = out[k, target, scope] = gate_cell(cells[k, target, scope], trait[k]["sd"], trait[k][target])
                row(k, target, r["targets"], r["pages"], f"{r['shift']:+.5f}", f"{r['mean']:+.5f}", r["found"],
                    r["noisy"], "testable" if r["ok"] else "untestable")
    return out


def counts(dl, kept):
    """Lines with a gap, usable segments and targets by section and hand."""
    path = dl / "ivtff/ZL3b-n.txt"
    hands = {page: hand or "?" for _, page, hand, _ in by_hand.hands.paragraphs(path)}
    total = {}
    for name, rows in kept.items():
        for section, page, segs in rows:
            c = total.setdefault((name, section, hands.get(page, "?")), Counter())
            c["lines"] += 1
            c["gapped"] += len(segs) > 1
            c["segments"] += len(segs) if len(segs) > 1 else 0
            c["usable"] += sum(sum(bool(w) for w in s) >= 3 for s in segs) if len(segs) > 1 else 0
            for target, _ in targets(segs):
                c[target] += 1
    return total


def score(cells, trait, gates):
    observed = {}
    for key, sample in cells.items():
        k, target, scope = key
        sd = trait[k]["sd"]
        point, lo, hi = page_ci([p for p, _ in sample], [old.d(w, sd, 0) for _, w in sample])
        opening = fmean(w[0] for _, w in sample)
        others = fmean(fmean(w[1:]) for _, w in sample)
        check(isclose(point*sd, opening-others, abs_tol=1e-9), "raw length contrast failed")
        observed[key] = dict(targets=len(sample), point=point, lo=lo, hi=hi, target_length=opening,
                             other_length=others, group=fmean(len(w) for _, w in sample))
    calls = {(name, target, scope): verdict(
                [(gates[f"{name}-{s}", target, scope]["ok"], trait[f"{name}-{s}"][target],
                  *[observed[f"{name}-{s}", target, scope][x] for x in ("point", "lo", "hi")]) for s in "AB"])
             for name in READINGS for target in TARGETS for scope in SCOPES}
    return observed, calls


def report(trait, gates, observed, calls, total):
    print("# T738 · Line-edge word lengths at drawing gaps")
    for target in TARGETS:
        print(f"\nVerdict, {target.lower()} word, ZL3b: **{calls['ZL3b', target, 'segment']}** "
              f"(IT2a: {calls['IT2a', target, 'segment']}).")
    table("Verdicts", "Reading Target Segment Interior Whole-line")
    for name in READINGS:
        for target in TARGETS:
            row(name, target, *[calls[name, target, s] for s in SCOPES])
    for scope in SCOPES:
        table(f"D: {scope}", "Cell Target Targets Group Target-length Other-length D Low High Line-trait Gate")
        for k in keys():
            for target in TARGETS:
                r = observed[k, target, scope]
                row(k, target, r["targets"], f"{r['group']:.2f}", f"{r['target_length']:.3f}",
                    f"{r['other_length']:.3f}", f"{r['point']:+.4f}", f"{r['lo']:+.4f}", f"{r['hi']:+.4f}",
                    f"{trait[k][target]:+.4f}",
                    f"{gates[k, target, scope]['found']} {'testable' if gates[k, target, scope]['ok'] else 'untestable'}")
    table("Counts by section and hand", "Reading Section Hand Lines Lines-with-gap Segments Usable First Last")
    for (name, section, hand), c in sorted(total.items()):
        row(name, section, hand, c["lines"], c["gapped"], c["segments"], c["usable"], c["First"], c["Last"])


def fixture(fault):
    prior.fixtures("")
    a, b, c = ["a"], ["b", "b"], ["c", "c", "c"]
    check(segments([None, GAP, a, b, GAP, c, None, GAP, None], fault) == [[None, a, b], [c, None, None]],
          "gap rule")
    check(flags([[a], [None], [b, c]]) == ([a, b, c], [False, True, False]), "gap flags")

    d, e = ["d"]*4, ["e"]*5
    found = list(targets([[e, b, a], [c, b, d]], fault))
    check([t for t, _ in found] == ["Last", "First"], "target sides")
    check(found[0][1] == {"segment": [1, 5, 2], "line": [1, 5, 2, 3, 2, 4]}, "last target")
    check(found[1][1]["segment"] == [3, 2, 4] and found[1][1]["line"] == [3, 5, 2, 1, 2, 4], "first target")
    check("interior" not in found[1][1], "interior floor")
    inside = list(targets([[e, b, c, a], [c, b, d, e]], fault))
    check([f["interior"] for _, f in inside] == [[1, 2, 3], [3, 2, 4]], "interior others")
    check([t for t, _ in targets([[a, b, c], [a, b]], fault)] == ["Last"], "short segment")
    check([t for t, _ in targets([[a, b, None], [None, b, c, d]], fault)] == [], "unreadable target")

    check(page_ci(["p", "p", "r"], [0, 0, 3], fault) == (1., 0., 3.), "page weighting")
    flat = [(str(i), [3, 3, 3]) for i in range(6)]
    for trait in (.4, -.4):
        check(gate_cell(flat, 1, trait, fault)["found"] == TRIALS, "gate direction")

    run, edge = (True, .2, .15, .05, .3), (True, .2, .02, -.1, .1)
    down, weak = (True, -.2, -.15, -.3, -.05), (fault == "verdict", .2, -.5, -.9, -.1)
    for cells, expected in (([run, run], "run trait"), ([down, down], "run trait"), ([edge, edge], "margin trait"),
                            ([run, edge], "mixed"), ([edge, (True, .2, .1, -.01, .2)], "mixed"),
                            ([edge, weak], "margin trait"), ([(False, .2, .5, .4, .6)]*2, "no verdict")):
        check(verdict(cells) == expected, "verdict fixture")


def main(argv):
    repo, dl, mode = Path(argv[1]), Path(argv[4]), argv[5]
    fault = next((v[9:] for v in argv if v.startswith("--mutate=")), "")
    fixture(fault)
    if mode == "fixture":
        print("fixtures pass")
        return
    trait = traits(repo, dl)
    cells, kept = load(dl)
    output = StringIO()
    with redirect_stdout(output):
        gates = gate(cells, trait)
    if mode == "gate":
        print(output.getvalue(), end="")
        return
    check(mode == "score", "unknown mode")
    check(output.getvalue() == (ROOT / "t738/gate.md").read_text(), "committed gate differs")
    observed, calls = score(cells, trait, gates)
    total = counts(dl, kept)
    report(trait, gates, observed, calls, total)
    saved = dict(traits=trait, verdicts={" ".join(k): v for k, v in calls.items()},
                 observed={" ".join(k): v for k, v in observed.items()},
                 gate={" ".join(k): v for k, v in gates.items()},
                 counts={" ".join(k): dict(v) for k, v in total.items()})
    (ROOT / "t738/observed.json").write_text(json.dumps(saved, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv)
