"""T741. Whether doubtful spaces lean to the leaf's outer edge or to the line's end. Plan: results/t741/plan.md.
Usage: t741_edges.py REPO BIBLES SCRIPTS DL fixture|gate|score [--mutate=]"""
from contextlib import redirect_stdout
from functools import lru_cache
from io import StringIO
import json
from math import isclose, sqrt
from pathlib import Path
from random import Random
import re
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t735_lines as prior
from t727_joins import iv, row, table, check

ROOT = Path(__file__).resolve().parents[1] / "results/t741"
READINGS, SAMPLES, ROLES = ("ZL", "GC"), ("All", "A", "B"), ("Top", "Bottom", "Both")
SEED, EXCHANGES, DRAWS, COPIES, NEED, PLANT = 741, 10000, 2000, 20, 16, .05


def ordinary(page, fault=""):
    if not re.fullmatch(r"f\d+[rv]", page):
        return False
    return fault == "exclude" or page not in ("f101r", "f101v")


def make_page(name, lines, top, bottom, fault=""):
    """lines holds (locus, doubtful flag per eligible gap); a line with one gap has no position."""
    pos, line, last, marked, spans, role, keys = [], [], [], [], [], [], []
    for key, flags in lines:
        k = len(flags)
        if k < 2 and fault != "drop":
            continue
        start = len(pos)
        for j, flag in enumerate(flags):
            if flag:
                marked.append(len(pos))
            pos.append(j/max(k-1, 1) if fault != "position" else j/k)
            line.append(len(spans))
            last.append(j == k-1)
            role.append((key == top, key == bottom))
        spans.append((start, len(pos)))
        keys.append(key)
    if not pos:
        return None
    side = name[-1]
    if fault == "sign":
        side = "v" if side == "r" else "r"
    share = len(spans)/len(pos)
    return dict(name=name, side=side, leaf=name[:-1], pos=np.array(pos)-.5, last=np.array(last)-share,
                top=np.array([a for a, _ in role]), bottom=np.array([b for _, b in role]), line=line, spans=spans,
                keys=keys, marked=marked)


def load(repo, dl):
    headers, theirs, _ = prior.read(repo, dl)
    joins = prior.joins
    sources = {"ZL": (repo / "voynich_20261028/data/ZL3b-n.txt", None),
               "GC": (dl / "ivtff/GC2a-n.txt", joins.lines.gc.mapping.tables()["GC"])}
    frame, data = {}, {}
    for name in READINGS:
        path, mapping = sources[name]
        _, loci = iv.read(path)
        loci = [r for r in loci if r["ltype"].startswith("P")]
        seps = {(r["page"], r["num"]): r["seps"] for r in loci}
        _, words = joins.lines.read(path, mapping)
        if name == "ZL":
            for r in loci:
                frame.setdefault(r["page"], []).append((r["page"], r["num"]))
            out = {p: len(k) for p, k in frame.items() if not ordinary(p)}
            # the reader skips fRos, one of the planned 33 (11 lines)
            kept = sum(len(k) for p, k in frame.items() if ordinary(p))
            check((len(out), sum(out.values()), len(frame)-len(out), kept) == (32, 476, 174, 3643), "planned page list")
        pages = []
        for page, keys in frame.items():
            if not ordinary(page):
                continue
            lines = []
            for k in keys:
                if k not in seps:
                    continue
                flags = prior.gaps(words[k], seps[k])
                if flags:
                    mine = theirs[name][page][k]
                    check((mine.n, mine.marked) == (len(flags), sum(flags)), "gaps differ from T735")
                    lines.append((k, flags))
            check(len(lines) == sum(k in theirs[name].get(page, {}) for k in keys), "lines differ from T735")
            made = make_page(page, lines, keys[0], keys[-1])
            if made:
                made["section"] = headers[page].get("L", "?")
                pages.append(made)
        data[name] = pages
    return data


def subset(pages, sample):
    return [p for p in pages if sample == "All" or p["section"] == sample]


def totals(pages, value, marks):
    """Per page (recto sum, recto marks, verso sum, verso marks) of a per-gap value over the marks."""
    out = np.zeros((len(pages), 4))
    for i, (p, m) in enumerate(zip(pages, marks)):
        at = 0 if p["side"] == "r" else 2
        out[i, at:at+2] = p[value][list(m)].sum(), len(m)
    return out


def stats(t):
    """D and pooled excess from totals, along the last axis."""
    r, nr, v, nv = np.moveaxis(t, -1, 0)
    return r/nr - v/nv, (r+v)/(nr+nv)


@lru_cache(maxsize=None)
def draws(n):
    rng = Random(SEED)
    return np.array([rng.choices(range(n), k=n) for _ in range(DRAWS)])


def intervals(t, fault=""):
    take = draws(len(t))
    if fault == "page":
        take = np.zeros_like(take)
    with np.errstate(divide="ignore", invalid="ignore"):
        boot = stats(t[take].sum(axis=1))
    out = []
    for point, values in zip(stats(t.sum(axis=0)), boot):
        check(fault == "page" or np.isfinite(values).all(), "draw without a side")
        lo, hi = np.percentile(values, [2.5, 97.5])
        out.append((float(point), float(lo), float(hi)))
    return out


def move(page, marks, i, step):
    """Move mark i to the next free gap of its line in the step's direction; return that gap and the shift."""
    start, end = page["spans"][page["line"][i]]
    j = i+step
    while start <= j < end and j in marks:
        j += step
    if not start <= j < end:
        return None
    marks.remove(i)
    marks.add(j)
    return j, float(page["pos"][j]-page["pos"][i])


def plant(pages, marks, rng, fault=""):
    for side, step in (("r", 1), ("v", -1)):
        if fault == "move":
            step = -step
        items = [[k, i] for k, p in enumerate(pages) if p["side"] == side for i in sorted(marks[k])]
        target, moved, misses = PLANT/2*len(items), 0., 0
        while moved < target:
            item = items[rng.randrange(len(items))]
            done = move(pages[item[0]], marks[item[0]], item[1], step)
            if done is None:
                misses += 1
                check(misses < 100*len(items), "no room to plant")
                continue
            item[1] = done[0]
            moved += abs(done[1])
            misses = 0


def gate_cell(pages, fault=""):
    rng = Random(SEED)
    found = noisy = within = 0
    rises = []
    for _ in range(COPIES):
        marks = [set(rng.sample(range(len(p["pos"])), len(p["marked"]))) for p in pages]
        before = totals(pages, "pos", marks)
        plant(pages, marks, rng, fault)
        after = totals(pages, "pos", marks)
        rise = stats(after.sum(axis=0))[0]-stats(before.sum(axis=0))[0]
        slack = 1/before[:, 1].sum()+1/before[:, 3].sum()
        check(PLANT-1e-9 <= rise <= PLANT+slack, "planted D")
        check(np.array_equal(before[:, [1, 3]], after[:, [1, 3]]), "plant changed a page's marks")
        rises.append(float(rise))
        _, lo, hi = intervals(before)[0]
        noisy += lo > 0
        within += -PLANT <= lo and hi <= PLANT
        found += intervals(after)[0][1] > 0
    return dict(pages=len(pages), marks=sum(len(p["marked"]) for p in pages), rise=fmean(rises), found=int(found),
                noisy=int(noisy), within=int(within), ok=bool(found >= NEED))


def verdict(cells):
    """cells holds (testable, D low, D high, pooled-excess low) for each reading."""
    if not all(c[0] for c in cells):
        return "untestable"
    if all(lo > 0 for _, lo, _, _ in cells):
        return "wear"
    if all(-PLANT <= lo and hi <= PLANT and excess > 0 for _, lo, hi, excess in cells):
        return "writing"
    return "mixed"


def gate(data):
    print("# T741 · Power gate")
    print(f"\n{COPIES} exchanged copies per cell, each moved outward to D +{PLANT}. Testable needs {NEED} detected.")
    print("Noisy and within count the unmoved copies above 0 and within -.05 to .05.")
    table("Gate", "Reading Sample Pages Marks Mean-planted-D Found Noisy Within Gate")
    out = {}
    for name in READINGS:
        for sample in SAMPLES:
            r = out[name, sample] = gate_cell(subset(data[name], sample))
            row(name, sample, r["pages"], r["marks"], f"{r['rise']:+.5f}", r["found"], r["noisy"], r["within"],
                "testable" if r["ok"] else "untestable")
    return out


def exchange(pages, fault=""):
    """Per page, over 10,000 exchanges: sums of position and last-gap excess, and marks on top and bottom lines."""
    rng = Random(SEED)
    out = []
    for p in pages:
        m, n = len(p["marked"]), len(p["pos"])
        at = np.array([rng.sample(range(n), m) if fault != "exchange" else p["marked"] for _ in range(EXCHANGES)],
                      dtype=int).reshape(EXCHANGES, m)
        sums = {v: p[v][at].sum(axis=1) for v in ("pos", "last", "top", "bottom")}
        sums["both"] = (p["top"] | p["bottom"])[at].sum(axis=1)
        out.append(sums)
    return out


def null(obs, values):
    mean = values.mean()
    far = np.count_nonzero(np.abs(values-mean) >= abs(obs-mean)-1e-12)
    return dict(mean=float(mean), sd=float(values.std()), p=float((1+far)/(len(values)+1)))


def lean(pages, sims, value):
    marks = [p["marked"] for p in pages]
    t = totals(pages, value, marks)
    d, pooled = intervals(t)
    drawn = np.array([s[value] for s in sims])
    sides = np.array([p["side"] == "r" for p in pages])
    r, v = drawn[sides].sum(axis=0), drawn[~sides].sum(axis=0)
    nr, nv = t[:, 1].sum(), t[:, 3].sum()
    out = {}
    for name, obs, values in (("D", d, r/nr - v/nv), ("Pooled", pooled, (r+v)/(nr+nv))):
        check(abs(values.mean()) <= 6*values.std()/sqrt(EXCHANGES), "exchange mean")
        out[name] = dict(point=obs[0], lo=obs[1], hi=obs[2], **null(obs[0], values))
    out["sides"] = dict(recto=float(t[:, 0].sum()/nr), verso=float(t[:, 2].sum()/nv), recto_marks=int(nr),
                        verso_marks=int(nv))
    leaves = {}
    for p, record in zip(pages, t):
        leaves[p["leaf"]] = leaves.get(p["leaf"], 0)+record
    _, lo, hi = intervals(np.array(list(leaves.values())))[0]
    out["leaf"] = dict(leaves=len(leaves), lo=lo, hi=hi)
    return out


def edges(pages, sims, role):
    keep = [(p, s) for p, s in zip(pages, sims) if len(p["spans"]) >= 3]
    records = []
    for p, _ in keep:
        on = p["top"] | p["bottom"] if role == "Both" else p[role.lower()]
        records.append((int(on[p["marked"]].sum()), len(p["marked"])*on.mean()))
    t = np.array(records, dtype=float)
    observed, expected = t.sum(axis=0)
    boot = t[draws(len(t))].sum(axis=1)
    lo, hi = np.percentile(boot[:, 0]/boot[:, 1], [2.5, 97.5])
    values = sum(s[role.lower()] for _, s in keep)
    check(abs(values.mean()-expected) <= 6*values.std()/sqrt(EXCHANGES), "edge exchange mean")
    return dict(pages=len(keep), observed=int(observed), expected=float(expected), ratio=float(observed/expected),
                lo=float(lo), hi=float(hi), p=null(observed, values)["p"])


def score(data, gates):
    result = {}
    for name in READINGS:
        sims = exchange(data[name])
        for sample in SAMPLES:
            chosen = [(p, s) for p, s in zip(data[name], sims) if sample == "All" or p["section"] == sample]
            pages, drawn = [p for p, _ in chosen], [s for _, s in chosen]
            cell = dict(position=lean(pages, drawn, "pos"), last=lean(pages, drawn, "last"),
                        edges={role: edges(pages, drawn, role) for role in ROLES},
                        counts={side: [sum(p["side"] == side for p in pages),
                                       sum(len(p["spans"]) for p in pages if p["side"] == side),
                                       sum(len(p["pos"]) for p in pages if p["side"] == side),
                                       sum(len(p["marked"]) for p in pages if p["side"] == side)] for side in "rv"})
            result[f"{name} {sample}"] = cell
    call = verdict([(gates[n, "All"]["ok"], result[f"{n} All"]["position"]["D"]["lo"],
                     result[f"{n} All"]["position"]["D"]["hi"],
                     result[f"{n} All"]["position"]["Pooled"]["lo"]) for n in READINGS])
    return result, call


def ci(r):
    return f"{r['point']:+.4f}", f"{r['lo']:+.4f}", f"{r['hi']:+.4f}"


def report(result, call):
    print("# T741 · Doubtful spaces, outer edge or line end")
    print(f"\nVerdict: **{call}**.")
    for value, title in (("position", "Position"), ("last", "Last gap alone")):
        table(title, "Reading Sample Statistic Value Low High Null-mean Null-SD p")
        for key, cell in result.items():
            for stat in ("D", "Pooled"):
                r = cell[value][stat]
                row(*key.split(), stat, *ci(r), f"{r['mean']:+.5f}", f"{r['sd']:.5f}", f"{r['p']:.4f}")
        table(f"{title}: sides and leaves", "Reading Sample Recto-excess Verso-excess Leaves Leaf-low Leaf-high")
        for key, cell in result.items():
            s, leaf = cell[value]["sides"], cell[value]["leaf"]
            row(*key.split(), f"{s['recto']:+.4f}", f"{s['verso']:+.4f}", leaf["leaves"], f"{leaf['lo']:+.4f}",
                f"{leaf['hi']:+.4f}")
    table("Top and bottom lines", "Reading Sample Lines Pages Marks Expected Ratio Low High p")
    for key, cell in result.items():
        for role, r in cell["edges"].items():
            row(*key.split(), role, r["pages"], r["observed"], f"{r['expected']:.1f}", f"{r['ratio']:.3f}",
                f"{r['lo']:.3f}", f"{r['hi']:.3f}", f"{r['p']:.4f}")
    table("Counts", "Reading Sample Side Pages Lines Gaps Marks")
    for key, cell in result.items():
        for side, values in cell["counts"].items():
            row(*key.split(), side, *values)


def fixture(fault):
    check([ordinary(p, fault) for p in ("f67r1", "fRos", "f101r", "f101v", "f69r", "f1v")]
          == [False, False, False, False, True, True], "page list")
    pg = make_page("f1r", [("a", [True, False, False]), ("b", [True]), ("c", [False, True])], "a", "c", fault)
    check(len(pg["spans"]) == 2, "one-gap line")
    check(np.allclose(pg["pos"], [-.5, 0, .5, -.5, .5]), "position")
    check(pg["marked"] == [0, 4] and list(pg["top"]) == [True]*3+[False]*2 and pg["bottom"].sum() == 2, "roles")
    check(np.allclose(pg["last"], np.array([0, 0, 1, 0, 1])-.4), "last gap")

    wear = [make_page("f1r", [("a", [False, True])], "a", "a", fault),
            make_page("f1v", [("a", [True, False])], "a", "a", fault)]
    d, pooled = stats(totals(wear, "pos", [p["marked"] for p in wear]).sum(axis=0))
    check(isclose(d, 1) and isclose(pooled, 0, abs_tol=1e-12), "D sign")

    drawn = exchange([make_page("f1r", [("a", [False, True, False])], "a", "a")], fault)[0]["pos"]
    check(set(drawn.tolist()) == {-.5, 0, .5} and abs(drawn.mean()) < .03, "exchange")

    toy = np.array([(0, 1, 0, 1)]*2+[(3, 1, 0, 1)], dtype=float)
    point, lo, hi = intervals(toy, fault)[0]
    check(isclose(point, 1) and lo == 0 and hi == 3, "page draws")

    five = make_page("f1r", [("a", [True, True, False, False, False])], "a", "a")
    marks = set(five["marked"])
    check(move(five, marks, 0, 1) == (2, .5) and marks == {1, 2}, "move past a mark")
    check(move(five, marks, 1, -1) == (0, -.25) and move(five, marks, 0, -1) is None, "move bounds")
    many = [make_page(f"f{i}{s}", [("a", [True]+[False]*6+[True])], "a", "a") for i in range(20) for s in "rv"]
    check(gate_cell(many, fault)["rise"] >= PLANT, "planted direction")

    good, near, wide = (True, .01, .09, -.1), (True, -.02, .02, .01), (True, -.02, .08, .01)
    weak = (fault == "verdict", .01, .09, .01)
    for cells, expected in (([good, good], "wear"), ([near, near], "writing"), ([good, near], "mixed"),
                            ([near, wide], "mixed"), ([(True, -.05, .05, 0.)]*2, "mixed"),
                            ([(True, -.05, .05, .001)]*2, "writing"), ([good, weak], "untestable")):
        check(verdict(cells) == expected, "verdict")


def main(argv):
    repo, dl, mode = Path(argv[1]), Path(argv[4]), argv[5]
    fault = next((v[9:] for v in argv if v.startswith("--mutate=")), "")
    fixture(fault)
    if mode == "fixture":
        print("fixtures pass")
        return
    data = load(repo, dl)
    output = StringIO()
    with redirect_stdout(output):
        gates = gate(data)
    if mode == "gate":
        print(output.getvalue(), end="")
        return
    check(mode == "score", "unknown mode")
    check(output.getvalue() == (ROOT / "gate.md").read_text(), "committed gate differs")
    result, call = score(data, gates)
    report(result, call)
    saved = dict(verdict=call, cells=result, gate={" ".join(k): v for k, v in gates.items()})
    (ROOT / "observed.json").write_text(json.dumps(saved, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main(sys.argv)
