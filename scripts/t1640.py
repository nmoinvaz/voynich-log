#!/usr/bin/env python3
"""T1640: do paragraph-opening lines make the down-page drift? Rule: results/t1640/plan.md.

usage: t1640.py check | pairs DL | control DL | score DL [--out DIR]
"""
import argparse
import ctypes
import hashlib
import json
import os
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402
import t1615  # noqa: E402

FILES = {"GC2a": "GC2a-n.txt", "IT2a": "IT2a-n.txt"}
ROLE = {"GC2a": "deciding", "IT2a": "exploratory"}
SIGN = {"ch_sh": 1, "o_qo": 1, "t_k": -1}  # -1: the A form is expected higher on the page
SEED, BINS = 1640, 5
GALLOWS = "ktpf"


def gc_words(text, table, keep_bang=False):
    """T1600's GC2a words: v101 units rendered in EVA, unreadable words dropped."""
    out = []
    for units in iv.tokens(text)[0]:
        native = re.sub(r"@\d{3};", "@", "".join(units))
        word = iv.eva_word(units, table).replace("'", "")
        if word and "?" not in word and "?" not in native and (keep_bang or "!" not in native):
            out.append(word)
    return out


def parse(lines, convert):
    """{page: [paragraph line]} in file order, with the marks that can open a paragraph."""
    pages = {}
    for raw in lines:
        m = t1615.LOCUS.match(raw.rstrip("\r\n"))
        if not (m and m[2] in "@+" and m[3].startswith("P")):
            continue
        page = pages.setdefault(m[1], [])
        page.append({"words": convert(m[4]), "tag": "<%>" in m[4], "new": m[2] == "@", "top": not page,
                     "after_end": bool(page) and page[-1]["end"], "end": "<$>" in m[4]})
    return pages


def read(dl, name, keep_bang=False):
    path = Path(dl) / "ivtff" / FILES[name]
    if name == "GC2a":
        table = t442_load.tables()["GC"]
        with open(path, encoding="utf-8") as f:
            return parse(f, lambda text: gc_words(text, table, keep_bang))
    with open(path, encoding="latin-1") as f:
        return parse(f, t1615.words)


def opens(line, rule):
    if rule == "tag":
        return line["tag"]
    marked = line["tag"] or line["new"]
    return marked if rule == "main" else marked or line["top"] or line["after_end"]


def select(pages, rule=None, min_kept=2):
    """Word lists of the pages with 8 paragraph lines; with a rule, the opening lines are left out."""
    out = []
    for page in pages.values():
        if len(page) < t1615.MIN_LINES:
            continue
        kept = [line["words"] for line in page if not (rule and opens(line, rule))]
        if len(kept) >= min_kept:
            out.append(kept)
    return out


def orient(pages, glyph):
    """Reversed lines where the tested direction is upward, so that D above 0 is always the tested one."""
    return [page[::-1] for page in pages] if SIGN[glyph] < 0 else pages


def recount(pages, pairs):
    n = Counter(w for page in pages for line in page for w in t1615.mid(line))
    return [(a, b, n[a], n[b]) for a, b, _, _ in pairs if n[a] and n[b]]


def score_one(pages, pairs, glyph):
    """t1615.score_one on the oriented pages, with means and D given back in page order."""
    r = t1615.score_one(orient(pages, glyph), pairs, SEED)
    if SIGN[glyph] < 0:
        r["A"], r["B"], r["D"] = 1 - r["A"], 1 - r["B"], -r["D"]
    r["bar95"], r["bar99"] = SIGN[glyph] * r.pop("q95"), SIGN[glyph] * r.pop("q99")
    r["result"] = "above q99" if r["above_q99"] else "above q95" if r["above_q95"] else "below q95"
    return r


def gallows(pages, rule=None):
    """p and f against all gallows letters by line rank, ranks over the lines that the rule keeps."""
    bins = [Counter() for _ in range(BINS)]
    for page in select(pages, rule):
        for k, line in enumerate(page):
            bins[min(BINS - 1, BINS * k // (len(page) - 1))].update(c for w in line for c in w if c in GALLOWS)
    return [share(b) for b in bins]


def share(counts):
    total = sum(counts.values())
    pf = counts["p"] + counts["f"]
    return {"pf": pf, "gallows": total, "share": pf / total if total else None}


def opening_share(pages, rule="main"):
    groups = {"opening": Counter(), "other": Counter()}
    for page in pages.values():
        if len(page) < t1615.MIN_LINES:
            continue
        for line in page:
            group = "opening" if opens(line, rule) else "other"
            groups[group].update(c for w in line["words"] for c in w if c in GALLOWS)
    return {g: share(c) for g, c in groups.items()}


def run_pairs(dl, out):
    data, table = {}, ["# T1640 twin pairs, from type counts only", ""]
    for name in FILES:
        pages = read(dl, name)
        entering = [p for p in pages.values() if len(p) >= t1615.MIN_LINES]
        data[name] = {"sha256": hashlib.sha256((Path(dl) / "ivtff" / FILES[name]).read_bytes()).hexdigest()}
        for key, rule in (("dropped", "main"), ("kept", None)):
            used = select(pages, rule)
            pairs = t1615.twin_pairs(used)
            n_lines = sum(map(len, used))
            sigma = (sum(len(p) * (len(p) + 1) / (12 * (len(p) - 1)) for p in used) / n_lines) ** 0.5
            data[name][key] = {"pages": len(used), "lines": n_lines, "rank_sd": sigma, "pairs": pairs,
                               "expected": {}}
            title = "first lines dropped" if rule else "first lines kept"
            table += [f"## {name} ({ROLE[name]}), {title}", "",
                      f"{len(used)} pages, {n_lines} paragraph lines.", "",
                      "| Pair | Twin pairs | A tokens | B tokens | Null SD (approx) | q99 (approx) | +.05 minus q99 |",
                      "|---|---:|---:|---:|---:|---:|---:|"]
            for g, label in t1615.GLYPHS.items():
                rows = pairs[g]
                total = sum(na + nb for _, _, na, nb in rows)
                sd = sigma * sum((na + nb) ** 2 * (1 / na + 1 / nb) for _, _, na, nb in rows) ** 0.5 / total
                data[name][key]["expected"][g] = {"null_sd": sd, "q99": 2.326 * sd}
                table.append(f"| {label} | {len(rows)} | {sum(r[2] for r in rows)} | {sum(r[3] for r in rows)} | "
                             f"{sd:.4f} | {2.326 * sd:.4f} | {t1615.PLANT - 2.326 * sd:+.4f} |")
            table.append("")
            for g, label in t1615.GLYPHS.items():
                table.append(f"- {label}: " + ", ".join(f"{a}/{b} {na}/{nb}" for a, b, na, nb in pairs[g]))
            table.append("")
        data[name]["pages_entering"] = len(entering)
        data[name]["opening_lines"] = sum(opens(line, "main") for p in entering for line in p)
        table += [f"{name}: {data[name]['opening_lines']} paragraph-opening lines on the "
                  f"{len(entering)} entering pages.", ""]
    t1615.write(out, "pairs", data, table)


def run_control(dl, out):
    data, table = {}, ["# T1640 controls", "",
                       "First lines dropped. D is taken in the tested direction. Bar: planted at least 18 of 20,",
                       "unplanted at most 1 of 20.", "",
                       "| File | Pair | Twin pairs | Move probability | Mean planted D | Mean q99 | "
                       "Planted pass | Unplanted pass | Gate |",
                       "|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for name in FILES:
        pages = select(read(dl, name), "main")
        data[name] = {}
        for g, pairs in t1615.twin_pairs(pages).items():
            label = t1615.GLYPHS[g]
            if len(pairs) < t1615.MIN_PAIRS:
                data[name][g] = {"passes": False, "reason": "fewer than 5 twin pairs"}
                table.append(f"| {name} | {label} | {len(pairs)} | | | | | | undecided |")
                continue
            r = t1615.gate(orient(pages, g), pairs, f"{SEED}:{name}:{g}")
            data[name][g] = r
            if "draws" not in r:
                table.append(f"| {name} | {label} | {len(pairs)} | | | | | | control-failed |")
                continue
            q99 = sum(x["planted"]["q99"] for x in r["draws"]) / t1615.GATE_DRAWS
            table.append(f"| {name} | {label} | {len(pairs)} | {r['p']:.4f} | {r['mean_planted_D']:+.4f} | "
                         f"{q99:+.4f} | {r['planted_pass']} | {r['unplanted_pass']} | "
                         f"{'passes' if r['passes'] else 'control-failed'} |")
            print(table[-1], flush=True)
    t1615.write(out, "control", data, table)


def variants(dl, name, pages, lists):
    """Label, pages and pair list of each reported run that decides nothing."""
    main = lists["dropped"]
    rows = [("kept, own pair list", select(pages), lists["kept"]),
            ("kept, deciding pair list", select(pages), main),
            ("dropped, `<%>` lines only", select(pages, "tag"), main),
            ("dropped, also page top and after `<$>`", select(pages, "wide"), main),
            ("dropped, pages with 8 lines left", select(pages, "main", t1615.MIN_LINES), main)]
    if name == "GC2a":
        rows.append(("dropped, `!` words kept", select(read(dl, name, keep_bang=True), "main"), main))
    return rows


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text(encoding="utf-8"))
    listed = json.loads((out / "pairs.json").read_text(encoding="utf-8"))
    data, table = {}, ["# T1640 score"]
    for name in FILES:
        pages = read(dl, name)
        used = select(pages, "main")
        lists = {"dropped": t1615.twin_pairs(used), "kept": t1615.twin_pairs(select(pages))}
        for key, pairs in lists.items():
            assert json.loads(json.dumps(pairs)) == listed[name][key]["pairs"], (name, key)
        table += ["", f"## {name} ({ROLE[name]}), first lines dropped", "",
                  "D is the A-form mean line rank minus the B-form mean (0 top, 1 bottom). `ch` and `o` pass",
                  "with D above the bar. `t` passes with D below it.", "",
                  "| Pair | A | B | D | Bar q95 | Bar q99 | p | Twins in the direction | Result |",
                  "|---|---:|---:|---:|---:|---:|---:|---:|---|"]
        rows, data[name] = [], {"pairs": {}, "reported": {}}
        for g, label in t1615.GLYPHS.items():
            if not control[name][g]["passes"]:
                rows.append(None)
                table.append(f"| {label} | | | | | | | | not scored |")
                continue
            r = score_one(used, lists["dropped"][g], g)
            rows.append(r)
            data[name]["pairs"][g] = r
            table.append(f"| {label} | {r['A']:.4f} | {r['B']:.4f} | {r['D']:+.4f} | {r['bar95']:+.4f} | "
                         f"{r['bar99']:+.4f} | {r['p']:.3f} | {r['ahead']}/{r['pairs']} | {r['result']} |")
        data[name]["verdict"] = t1615.verdict(rows)
        table += ["", f"Verdict under the rule: **{data[name]['verdict']}** ({ROLE[name]}).", "",
                  "Not deciding (no gate):", "",
                  "| First lines | Pages | Pair | D | Bar q95 | Bar q99 | Result |",
                  "|---|---:|---|---:|---:|---:|---|"]
        for tag, kept, pairs in variants(dl, name, pages, lists):
            data[name]["reported"][tag] = {"pages": len(kept)}
            for g in data[name]["pairs"]:
                r = score_one(kept, recount(kept, pairs[g]), g)
                data[name]["reported"][tag][g] = r
                table.append(f"| {tag} | {len(kept)} | {t1615.GLYPHS[g]} | {r['D']:+.4f} | {r['bar95']:+.4f} | "
                             f"{r['bar99']:+.4f} | {r['result']} |")
        shares = {"kept": gallows(pages), "dropped": gallows(pages, "main")}
        data[name]["gallows"] = shares
        data[name]["gallows_by_group"] = opening_share(pages)
        table += ["", "Not deciding: share of `p` and `f` among gallows letters (`k t p f`) by line rank.", "",
                  "| Line rank | With first lines: p+f / gallows | Share | Without: p+f / gallows | Share |",
                  "|---|---:|---:|---:|---:|"]
        for i, (a, b) in enumerate(zip(shares["kept"], shares["dropped"])):
            table.append(f"| {i / BINS:.1f} to {(i + 1) / BINS:.1f} | {a['pf']}/{a['gallows']} | {a['share']:.4f} | "
                         f"{b['pf']}/{b['gallows']} | {b['share']:.4f} |")
        groups = data[name]["gallows_by_group"]
        table += ["", "Opening lines: {pf}/{gallows} = {share:.4f}. ".format(**groups["opening"])
                  + "Other lines: {pf}/{gallows} = {share:.4f}.".format(**groups["other"])]
    t1615.write(out, "score", data, table)


def check():
    t1615.check()
    table = t442_load.tables()["GC"]
    assert gc_words("<%>1o89.!oy9,2c89?<->@253;scs.9<$>", table) == ["chody", "y"]
    assert gc_words("!oy9", table, keep_bang=True) == ["shory"]
    sample = ["<f1r.1,@P0>   <%>1o89", "<f1r.2,+P0>   am<$>", "<f1r.3,+P0>   am", "<f1r.4,@P0>   am",
              "<f1r.5,+P0>   <%>am", "<f1r.6,*P0>   <%>am"] + [f"<f1r.{i},+P0>   o.o.o.o" for i in range(7, 11)]
    pages = parse(sample, lambda t: gc_words(t, table))
    assert len(pages["f1r"]) == 9
    assert [len(select(pages, r, 0)[0]) for r in (None, "tag", "main", "wide")] == [9, 7, 6, 5]
    pages = [[["x", "ty", "x", "x"], ["x", "ky", "x", "x"], ["x", "ky", "x", "x"]]]
    pairs = [("ty", "ky", 1, 2)]
    assert orient(pages, "t_k") == [pages[0][::-1]] and orient(pages, "ch_sh") is pages
    d = [t1615.statistic(t1615.line_values(p, t1615.coefficients(pairs))) for p in (pages, orient(pages, "t_k"))]
    assert abs(d[0] + 0.75) < 1e-12 and abs(d[1] - 0.75) < 1e-12, d
    assert share(Counter("kkpf"))["share"] == 0.5
    print("t1640 check: ok")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("command", choices=["check", "pairs", "control", "score"])
    ap.add_argument("dl", nargs="?")
    ap.add_argument("--out", default=str(ROOT / "results" / "t1640"))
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
