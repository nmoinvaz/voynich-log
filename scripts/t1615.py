#!/usr/bin/env python3
"""T1615: does the line drift also run down the page? Rule and choices: results/t1615/plan.md.

usage: t1615.py check | pairs DL | control DL | score DL [--out DIR]
"""
import argparse
import ctypes
import hashlib
import json
import os
import random
import re
from bisect import bisect_right
from collections import Counter
from operator import mul
from pathlib import Path

FILES = {"IT2a": "IT2a-n.txt", "ZL3b": "ZL3b-n.txt"}
ROLE = {"IT2a": "deciding", "ZL3b": "exploratory"}
GLYPHS = {"ch_sh": "ch / sh", "o_qo": "o / qo", "t_k": "t / k"}
LOCUS = re.compile(r"^<([^.>]+)\.[^,>]*,(.)(\w+)>\s*(.*)$")
MIN_LINES, MIN_WORDS, MIN_TOKENS, MIN_PAIRS = 8, 4, 30, 5
SHUFFLES, CAL_DRAWS, GATE_DRAWS, PLANT = 1000, 200, 20, 0.05
Q95, Q99 = 949, 989  # 950th and 990th smallest of 1,000


def words(text):
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text).replace("{", "").replace("}", "")
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", text)
    return [w for w in re.split(r"[.,\s]+", text) if w and "?" not in w and "!" not in w]


def parse(lines, locators="@+"):
    """Pages of at least MIN_LINES paragraph lines, each a list of lines, each a list of words."""
    pages = {}
    for raw in lines:
        m = LOCUS.match(raw.rstrip("\r\n"))
        if m and m[2] in locators and m[3].startswith("P"):
            pages.setdefault(m[1], []).append(words(m[4]))
    return [p for p in pages.values() if len(p) >= MIN_LINES]


def load(dl, name, locators="@+"):
    with open(Path(dl) / "ivtff" / FILES[name], encoding="latin-1") as f:
        return parse(f, locators)


def mid(line):
    return line[1:-1] if len(line) >= MIN_WORDS else []


def twin_pairs(pages):
    n = Counter(w for page in pages for line in page for w in mid(line))
    out = {g: [] for g in GLYPHS}
    for a in sorted(n):
        found = []
        if a.startswith("ch"):
            found.append(("ch_sh", "sh" + a[2:]))
        if a.startswith("o"):
            found.append(("o_qo", "q" + a))
        found += [("t_k", a[:j] + "k" + a[j + 1:]) for j, c in enumerate(a) if c == "t"]
        for g, b in found:
            if n[a] >= MIN_TOKENS and n[b] >= MIN_TOKENS:
                out[g].append((a, b, n[a], n[b]))
    return out


def coefficients(pairs):
    """Per-word weights whose sum of weight times line rank is the statistic D."""
    total = sum(na + nb for _, _, na, nb in pairs)
    coef = Counter()
    for a, b, na, nb in pairs:
        coef[a] += (na + nb) / total / na
        coef[b] -= (na + nb) / total / nb
    return dict(coef)


def ranks(n):
    return [k / (n - 1) for k in range(n)]


def line_values(pages, coef):
    return [[sum(coef.get(w, 0.0) for w in mid(line)) for line in page] for page in pages]


def statistic(values):
    return sum(sum(map(mul, v, ranks(len(v)))) for v in values)


def null(values, seed):
    """Sorted D under SHUFFLES random orders of the whole lines of each page."""
    draw = random.Random(seed).random
    rs = [ranks(len(v)) for v in values]
    out = []
    for _ in range(SHUFFLES):
        d = 0.0
        for v, r in zip(values, rs):
            d += sum(map(mul, sorted(v, key=lambda _: draw()), r))
        out.append(d)
    return sorted(out)


def shuffled(pages, seed):
    rng = random.Random(seed)
    out = []
    for page in pages:
        page = page[:]
        rng.shuffle(page)
        out.append(page)
    return out


def plant(pages, a_types, twins, p, seed):
    """Swap each mid-line A token, with probability p, for a non-twin mid-line word further down."""
    rng = random.Random(seed)
    out = []
    for page in pages:
        page = [line[:] for line in page]
        movers, slots = [], []
        for k, line in enumerate(page):
            for j, w in enumerate(mid(line), 1):
                if w in a_types:
                    movers.append((k, j))
                elif w not in twins:
                    slots.append((k, j))
        for k, j in movers:
            u, v = rng.random(), rng.random()
            if u >= p:
                continue
            i = bisect_right(slots, (k, float("inf")))
            if i == len(slots):
                continue
            m, n = slots.pop(i + int(v * (len(slots) - i)))
            page[k][j], page[m][n] = page[m][n], page[k][j]
        out.append(page)
    return out


def gate(pages, pairs, tag):
    coef = coefficients(pairs)
    a_types = {a for a, _, _, _ in pairs}
    twins = a_types | {b for _, b, _, _ in pairs}
    cal = [shuffled(pages, f"{tag}:cal:{k}:base") for k in range(CAL_DRAWS)]

    def cal_mean(p):
        return sum(statistic(line_values(plant(c, a_types, twins, p, f"{tag}:cal:{k}:plant"), coef))
                   for k, c in enumerate(cal)) / CAL_DRAWS

    low, high = 0.0, 1.0
    top = cal_mean(high)
    if top < PLANT:
        return {"passes": False, "reason": "the plant cannot reach its target", "mean_at_p1": top}
    for _ in range(12):
        half = (low + high) / 2
        low, high = (half, high) if cal_mean(half) < PLANT else (low, half)
    p = (low + high) / 2
    draws = []
    for k in range(GATE_DRAWS):
        base = shuffled(pages, f"{tag}:gate:{k}:base")
        row = {}
        for arm, copy in (("planted", plant(base, a_types, twins, p, f"{tag}:gate:{k}:plant")),
                          ("unplanted", base)):
            values = line_values(copy, coef)
            d, q99 = statistic(values), null(values, f"{tag}:gate:{k}:{arm}:null")[Q99]
            row[arm] = {"D": d, "q99": q99, "passes": d > q99}
        draws.append(row)
    planted = sum(r["planted"]["passes"] for r in draws)
    unplanted = sum(r["unplanted"]["passes"] for r in draws)
    return {"p": p, "calibration_mean": cal_mean(p), "planted_pass": planted,
            "unplanted_pass": unplanted, "passes": planted >= 18 and unplanted <= 1,
            "mean_planted_D": sum(r["planted"]["D"] for r in draws) / GATE_DRAWS,
            "draws": draws}


def per_pair(pages, pairs, select, position):
    """Weighted A mean, B mean, difference and pair count of position(k, n, j, len) over twins."""
    sums, counts = Counter(), Counter()
    wanted = {w for a, b, _, _ in pairs for w in (a, b)}
    for page in pages:
        for k, line in enumerate(page):
            if not select(k, len(page)):
                continue
            for j, w in enumerate(mid(line), 1):
                if w in wanted:
                    sums[w] += position(k, len(page), j, len(line))
                    counts[w] += 1
    total = mean_a = mean_b = ahead = used = 0
    for a, b, _, _ in pairs:
        if not counts[a] or not counts[b]:
            continue
        weight = counts[a] + counts[b]
        ma, mb = sums[a] / counts[a], sums[b] / counts[b]
        total += weight
        mean_a += weight * ma
        mean_b += weight * mb
        ahead += ma > mb
        used += 1
    if not total:
        return {"pairs": 0}
    return {"pairs": used, "ahead": ahead, "A": mean_a / total, "B": mean_b / total,
            "D": (mean_a - mean_b) / total}


def score_one(pages, pairs, seed):
    values = line_values(pages, coefficients(pairs))
    d = statistic(values)
    n = null(values, seed)
    by_pair = per_pair(pages, pairs, lambda k, n: True, lambda k, n, j, m: k / (n - 1))
    assert abs(by_pair["D"] - d) < 1e-9
    return {"A": by_pair["A"], "B": by_pair["B"], "D": d, "q95": n[Q95], "q99": n[Q99],
            "p": (1 + sum(x >= d for x in n)) / (1 + SHUFFLES), "ahead": by_pair["ahead"],
            "pairs": len(pairs), "above_q95": d > n[Q95], "above_q99": d > n[Q99]}


def halves(pages, pairs):
    def rightwardness(k, n, j, m):
        return j / (m - 1)

    return {"top": per_pair(pages, pairs, lambda k, n: k / (n - 1) < 0.5, rightwardness),
            "bottom": per_pair(pages, pairs, lambda k, n: k / (n - 1) > 0.5, rightwardness)}


def verdict(rows):
    """The rule over three pairs; a pair not scored may have shown anything."""
    outcomes = [[(r["above_q95"], r["above_q99"])] if r else [(False, False), (True, False), (True, True)]
                for r in rows]
    seen = set()
    for x in outcomes[0]:
        for y in outcomes[1]:
            for z in outcomes[2]:
                if x[1] + y[1] + z[1] >= 2:
                    seen.add("supported")
                elif not (x[0] or y[0] or z[0]):
                    seen.add("refuted")
                else:
                    seen.add("mixed")
    if len(seen) == 1:
        return seen.pop()
    return "control-failed" if not any(rows) else "undecided"


def write(out, name, data, table):
    out.mkdir(parents=True, exist_ok=True)
    with open(out / f"{name}.json", "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(data, indent=1, sort_keys=True) + "\n")
    with open(out / f"{name}.md", "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(table) + "\n")


def run_pairs(dl, out):
    data, table = {}, ["# T1615 twin pairs, from type counts only", ""]
    for name in FILES:
        pages = load(dl, name)
        pairs = twin_pairs(pages)
        n_lines = sum(map(len, pages))
        sigma = (sum(len(p) * (len(p) + 1) / (12 * (len(p) - 1)) for p in pages) / n_lines) ** 0.5
        digest = hashlib.sha256((Path(dl) / "ivtff" / FILES[name]).read_bytes()).hexdigest()
        data[name] = {"sha256": digest, "pages": len(pages), "lines": n_lines,
                      "rank_sd": sigma, "pairs": pairs, "expected": {}}
        table += [f"## {name} ({ROLE[name]})", "",
                  f"{len(pages)} pages, {n_lines} paragraph lines.", "",
                  "| Pair | Twin pairs | A tokens | B tokens | Null SD (approx) | q99 (approx) | +.05 minus q99 |",
                  "|---|---:|---:|---:|---:|---:|---:|"]
        for g, label in GLYPHS.items():
            rows = pairs[g]
            total = sum(na + nb for _, _, na, nb in rows)
            sd = sigma * sum((na + nb) ** 2 * (1 / na + 1 / nb) for _, _, na, nb in rows) ** 0.5 / total
            data[name]["expected"][g] = {"null_sd": sd, "q99": 2.326 * sd, "margin": PLANT - 2.326 * sd}
            table.append(f"| {label} | {len(rows)} | {sum(r[2] for r in rows)} | "
                         f"{sum(r[3] for r in rows)} | {sd:.4f} | {2.326 * sd:+.4f} | "
                         f"{PLANT - 2.326 * sd:+.4f} |")
        table.append("")
        for g, label in GLYPHS.items():
            table.append(f"- {label}: " + ", ".join(f"{a}/{b} {na}/{nb}" for a, b, na, nb in pairs[g]))
        table.append("")
    write(out, "pairs", data, table)


def run_control(dl, out):
    data, table = {}, ["# T1615 controls", "", "Bar: planted at least 18 of 20, unplanted at most 1 of 20.", "",
                       "| File | Pair | Twin pairs | Move probability | Mean planted D | Mean q99 | "
                       "Planted pass | Unplanted pass | Gate |",
                       "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for name in FILES:
        pages = load(dl, name)
        data[name] = {}
        for g, pairs in twin_pairs(pages).items():
            if len(pairs) < MIN_PAIRS:
                data[name][g] = {"passes": False, "reason": "fewer than 5 twin pairs"}
                table.append(f"| {name} | {GLYPHS[g]} | {len(pairs)} | | | | | | undecided |")
                continue
            r = gate(pages, pairs, f"1615:{name}:{g}")
            data[name][g] = r
            if "draws" not in r:
                table.append(f"| {name} | {GLYPHS[g]} | {len(pairs)} | | | | | | control-failed |")
                continue
            q99 = sum(x["planted"]["q99"] for x in r["draws"]) / GATE_DRAWS
            table.append(f"| {name} | {GLYPHS[g]} | {len(pairs)} | {r['p']:.4f} | "
                         f"{r['mean_planted_D']:+.4f} | {q99:+.4f} | {r['planted_pass']} | "
                         f"{r['unplanted_pass']} | {'passes' if r['passes'] else 'control-failed'} |")
            print(table[-1], flush=True)
    write(out, "control", data, table)


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text(encoding="utf-8"))
    data, table = {}, ["# T1615 score"]
    for name in FILES:
        pages = load(dl, name)
        every_p = load(dl, name, "@+*")
        pairs = twin_pairs(pages)
        data[name] = {"pairs": {}}
        table += ["", f"## {name} ({ROLE[name]})", "",
                  "D is the A-form mean line rank minus the B-form mean (0 top, 1 bottom).", "",
                  "| Pair | A | B | D | Null q95 | Null q99 | p | Twins with A lower | Result |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        rows = []
        for g, label in GLYPHS.items():
            if not control[name][g]["passes"]:
                rows.append(None)
                table.append(f"| {label} | | | | | | | | not scored |")
                continue
            r = score_one(pages, pairs[g], 1615)
            rows.append(r)
            data[name]["pairs"][g] = {"score": r, "halves": halves(pages, pairs[g])}
            result = "above q99" if r["above_q99"] else "above q95" if r["above_q95"] else "below q95"
            table.append(f"| {label} | {r['A']:.4f} | {r['B']:.4f} | {r['D']:+.4f} | {r['q95']:+.4f} | "
                         f"{r['q99']:+.4f} | {r['p']:.3f} | {r['ahead']}/{r['pairs']} | {result} |")
        data[name]["verdict"] = verdict(rows)
        table += ["", f"Verdict under the rule: **{data[name]['verdict']}** ({ROLE[name]}).", "",
                  "Not deciding: in-line drift (mid-line rightwardness, A minus B) by page half.", "",
                  "| Pair | Top D | Top twins ahead | Bottom D | Bottom twins ahead | Bottom minus top |",
                  "|---|---:|---:|---:|---:|---:|"]
        for g, r in data[name]["pairs"].items():
            top, bot = r["halves"]["top"], r["halves"]["bottom"]
            table.append(f"| {GLYPHS[g]} | {top['D']:+.4f} | {top['ahead']}/{top['pairs']} | {bot['D']:+.4f} | "
                         f"{bot['ahead']}/{bot['pairs']} | {bot['D'] - top['D']:+.4f} |")
        table += ["", "Not deciding: down-page D with `*P` lines also counted (same pair list, no gate).", "",
                  "| Pair | D | Null q95 | Null q99 |", "|---|---:|---:|---:|"]
        for g, r in data[name]["pairs"].items():
            recount = Counter(w for page in every_p for line in page for w in mid(line))
            listed = [(a, b, recount[a], recount[b]) for a, b, _, _ in pairs[g]]
            alt = score_one(every_p, listed, 1615)
            r["with_star_P"] = alt
            table.append(f"| {GLYPHS[g]} | {alt['D']:+.4f} | {alt['q95']:+.4f} | {alt['q99']:+.4f} |")
    write(out, "score", data, table)


def check():
    sample = ["<f1r>      <! $Q=A>", "<f1r.1,@P0>   <%>aa.bb<->[c:d]d,e?.{ck}h<!x>.f<$>",
              "<f1r.2,*P0>   aa", "<f1r.3,@L0>   aa"] + [f"<f1r.{i},+P0>   a.b.c.d" for i in range(4, 11)]
    pages = parse(sample)
    assert len(pages) == 1 and len(pages[0]) == 8, pages
    assert pages[0][0] == ["aa", "bb", "cd", "ckh", "f"], pages[0][0]
    assert len(parse(sample, "@+*")[0]) == 9
    pages = [[["x", "chy", "z", "z", "x"] for _ in range(10)] for _ in range(4)]
    moved = plant(pages, {"chy"}, {"chy", "shy"}, 1.0, 1)
    flat = lambda ps: Counter(w for p in ps for line in p for w in line)
    assert flat(moved) == flat(pages)
    assert all(a[0] == b[0] and a[-1] == b[-1] for p, q in zip(moved, pages) for a, b in zip(p, q))
    pages = [[["x", "chy", "x", "x"]] + [["x", "shy", "x", "x"]] * 9]
    pairs = [("chy", "shy", 1, 9)]
    assert abs(statistic(line_values(pages, coefficients(pairs))) - (0 - 5 / 9)) < 1e-12
    hit, miss = {"above_q95": True, "above_q99": True}, {"above_q95": False, "above_q99": False}
    assert verdict([hit, hit, None]) == "supported" and verdict([miss, miss, None]) == "undecided"
    assert verdict([None, None, None]) == "control-failed" and verdict([hit, miss, miss]) == "mixed"
    print("check: ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "pairs", "control", "score"])
    ap.add_argument("dl", nargs="?")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[1] / "results" / "t1615"))
    args = ap.parse_args()
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)  # below normal
    if args.command == "check":
        check()
    else:
        {"pairs": run_pairs, "control": run_control, "score": run_score}[args.command](args.dl, Path(args.out))


if __name__ == "__main__":
    main()
