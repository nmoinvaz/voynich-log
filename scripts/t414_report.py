"""T414 report: tables per part and SUMMARY.md from results/t414/raw, boot and bh.json.
Usage: t414_report.py OUTDIR (results/t414)"""
import json, sys
from pathlib import Path

OD = Path(sys.argv[1]); RAW, BOOT = OD / "raw", OD / "boot"
VARS = ("ZL", "IT2a", "ZL-join")


def load(p):
    return json.loads(p.read_text()) if p.exists() else None


def f3(x): return f"{x:+.3f}"
def f2(x): return f"{x:.2f}"


def p12(var, null, test): return load(RAW / f"p12_{var}_{null}_{test}.json")
def p1(var, item): return load(RAW / f"p1_{var}_item{item}.json")
def boot(item, var, layout): return load(BOOT / f"boot_item{item}_{var}_{layout}.json")


def pass_word(b): return "pass" if b else "FAIL"


# ---------------------------------------------------------------- part 1 and 2 tables
def t219_row(var, null):
    d = p12(var, null, "T219")
    if not d: return None
    r = d["result"]; ok = d["rule"]
    return (f"| {var} | {null} | {r['A']['first off']:.2f} / {r['A']['both off']:.2f} | {r['B']['first off']:.2f} / {r['B']['both off']:.2f} | "
            f"{r['A']['both off'] - r['A']['first off']:+.2f} / {r['B']['both off'] - r['B']['first off']:+.2f} | {r['Latin']['both off']:.2f} | {pass_word(ok['passed'])} |")


def t225_row(var, null):
    d = p12(var, null, "T225")
    if not d: return None
    r = d["result"]; ok = d["rule"]; b = lambda k: "a{}b{}".format(*r[k]["best"])
    cell = lambda k, c: r[k]["cells"][c]
    second = lambda k: sorted(r[k]["cells"].items(), key=lambda kv: -kv[1])[1]
    return (f"| {var} | {null} | {b('Model 4')} / {b('Latin')} | {b('A')} {cell('A', b('A')):.3f} (next {second('A')[0]} {second('A')[1]:.3f}) | "
            f"{b('B')} {cell('B', b('B')):.3f} (next {second('B')[0]} {second('B')[1]:.3f}) | {pass_word(ok['passed'])} |")


def t367_row(var, null):
    d = p12(var, null, "T367")
    if not d: return None
    ok = d["rule"]; out = []
    for L in "AB":
        v = ok[L]
        out.append(" / ".join(f"{v[k]['v']:.3f} ({v[k]['lo'] / 1.5:.3f}–{v[k]['hi'] * 1.5:.2f})" for k in ("R_es", "R_ee", "R_ss")) + f": {v['call']}")
    return f"| {var} | {null} | {out[0]} | {out[1]} | {pass_word(ok['passed'])} |"


def part1():
    md = ["# T414 part 1: items 1, 3, 5 and 7 on IT2a (and ZL with uncertain spaces joined)\n",
          "Original tests, original seeds and thresholds, whole-text nulls as before. ZL rows reproduce the logged results exactly. "
          "ZL-join is a robustness row and does not enter the verdict. Rule: `RULE.md`.\n",
          "## Item 1: T219 (ratio of cut-word to whole-word link) and T225 (best core)\n",
          "| Variant | Null | A first off / both off | B first off / both off | both − first (A / B; bar +.30) | Latin both off (bar ≤ 1.1) | T219 rule |",
          "|---|---|---:|---:|---:|---:|---|"]
    md += [x for v in VARS for x in [t219_row(v, "whole")] if x]
    md += ["", "| Variant | Null | Controls: model 4 / Latin best (want a1b0 / a0b0) | A best (bits) | B best (bits) | T225 rule (best a ≥ 1, b ≥ 1 in A and B) |", "|---|---|---|---|---|---|"]
    md += [x for v in VARS for x in [t225_row(v, "whole")] if x]
    md += ["", "## Item 3: T335 direction statistics (z, conditional MI against T335's null)\n",
           "No rule of its own for the Voynich (T388 1.1), so not applicable. Exploratory comparison: T335's left-to-right model (fit on ZL) "
           "gave A 5.93 / 1.65 / 2.12, B 12.36 / 3.65 / 3.37; T334's content-first model gave end -> core 9.9 (A) / 28.4 (B).\n",
           "| Variant | A: end -> F given rest | A: end -> rest given F | A: end -> core given F | B: end -> F given rest | B: end -> rest given F | B: end -> core given F |",
           "|---|---:|---:|---:|---:|---:|---:|"]
    for v in VARS:
        d = p1(v, 3)
        if d:
            r = d["result"]
            md.append(f"| {v} | " + " | ".join(f"{r[L][k]:.2f}" for L in "AB" for k in ("end -> F given rest", "end -> rest given F", "end -> next core | next F")) + " |")
    md += ["", "## Item 5: T326 opening glyph as a line key (opening -> words 3-5)\n",
           "| Variant | Planted key z A / B (≥ 3) | Negatives at z ≥ 3 (≤ 1 of 6) | Voynich z A / B | Voynich combined z (no message if < 3) | Rule |",
           "|---|---:|---:|---:|---:|---|"]
    for v in VARS:
        d = p1(v, 5)
        if d:
            r, ru = d["result"], d["rule"]; pk = r["planted line key | opening -> words 3-5"]; vo = r["Voynich | opening -> words 3-5"]
            md.append(f"| {v} | {pk['zA']:.2f} / {pk['zB']:.2f} | {ru['negatives_at_3']} | {vo['zA']:.2f} / {vo['zB']:.2f} | {vo['comb']:.2f} | {pass_word(ru['passed'])} ({ru['verdict']}) |")
    md += ["", "Context rows (not in the rule):\n", "| Variant | Test | z A | z B | combined |", "|---|---|---:|---:|---:|"]
    for v in VARS:
        d = p1(v, 5)
        if d:
            for k, x in d["result"].items():
                if k.startswith("Voynich") and not k.endswith("3-5"): md.append(f"| {v} | {k.replace(' | ', ': ')} | {x['zA']:.2f} | {x['zB']:.2f} | {x['comb']:.2f} |")
    md += ["", "## Item 7: T367 word profile (R end-start / R end-end / R start-start, natural range widened 1.5x in brackets)\n",
           "| Variant | Null | A | B | Rule (word-like in A and B) |", "|---|---|---|---|---|"]
    md += [x for v in VARS for x in [t367_row(v, "whole")] if x]
    (OD / "part1_it2a.md").write_text("\n".join(md) + "\n")


def part2():
    md = ["# T414 part 2: within-page null for T219, T225 and T367\n",
          "Whole-text rows are the old null (unchanged functions); page rows shuffle partners only among pairs of the same page "
          "(`t414_p12.pair_excess_page`, `excess_mi_page`). Same samples and seeds otherwise. Controls rebuilt in each variant.\n",
          "## T219\n", "| Variant | Null | A first off / both off | B first off / both off | both − first (A / B; bar +.30) | Latin both off (bar ≤ 1.1) | Rule |",
          "|---|---|---:|---:|---:|---:|---|"]
    md += [x for v in VARS for n in ("whole", "page") for x in [t219_row(v, n)] if x]
    md += ["", "Whole-word link (bits, the T219 denominator):\n", "| Variant | A whole / page | B whole / page | Latin whole / page |", "|---|---:|---:|---:|"]
    for v in VARS:
        a, b = p12(v, "whole", "T219"), p12(v, "page", "T219")
        if a and b:
            md.append(f"| {v} | " + " | ".join(f"{a['result'][k]['base']:.3f} / {b['result'][k]['base']:.3f}" for k in ("A", "B", "Latin")) + " |")
    md += ["", "## T225\n", "| Variant | Null | Controls: model 4 / Latin best | A best (bits) | B best (bits) | Rule |", "|---|---|---|---|---|---|"]
    md += [x for v in VARS for n in ("whole", "page") for x in [t225_row(v, n)] if x]
    md += ["", "Full grids under the within-page null (bits):\n", "| Variant | Text | " + " | ".join(f"a{a}b{b}" for a in range(3) for b in range(3)) + " |",
           "|---|---|" + "---:|" * 9]
    for v in VARS:
        d = p12(v, "page", "T225")
        if d:
            for k in ("A", "B", "Latin", "Model 4"):
                md.append(f"| {v} | {k} | " + " | ".join(f"{d['result'][k]['cells'][f'a{a}b{b}']:+.3f}" for a in range(3) for b in range(3)) + " |")
    md += ["", "## T367\n", "| Variant | Null | A | B | Rule |", "|---|---|---|---|---|"]
    md += [x for v in VARS for n in ("whole", "page") for x in [t367_row(v, n)] if x]
    (OD / "part2_within_page.md").write_text("\n".join(md) + "\n")


# ---------------------------------------------------------------- part 3
def iv(s, k, nd=3):
    x = s[k]; fmt = (lambda y: f"{y:.{nd}f}")
    return x, f"{fmt(x['est'])} [{fmt(x['basic'][0])}, {fmt(x['basic'][1])}]", f"[{fmt(x['pct'][0])}, {fmt(x['pct'][1])}]", f"{fmt(x['loqo_min'])}–{fmt(x['loqo_max'])}"


def flips(b, test):
    return [q for q, v in b["loqo"].items() if not test(v)]


STATS = [  # item, layouts, key, label, decimals, rule (lo, hi) -> pass, point test for LOQO flips
    ("1", "AB", "t219_diff", "T219 both off − first off (ratio units; bar .30)", 2, lambda lo, hi: lo > .3, lambda v: v["t219_diff"] > .3),
    ("1", "AB", "a1b1", "T225 core a1b1 excess (bits)", 3, lambda lo, hi: lo > 0, lambda v: v["a1b1"] > 0),
    ("1", "AB", "a2b1", "T225 core a2b1 excess (bits)", 3, None, None),
    ("1", "AB", "a1b0", "T225 core a1b0 excess (bits)", 3, None, None),
    ("1", "AB", "a0b0", "T225 whole-word excess a0b0 (bits)", 3, None, None),
    ("2", "AB", "excess", "In-line junction excess (bits)", 3, lambda lo, hi: lo > 0, lambda v: v["excess"] > 0),
    ("2", "AB", "same_oe", "Same glyph across the space (O/E; avoidance if < 1)", 3, lambda lo, hi: hi < 1, lambda v: v["same_oe"] < 1),
    ("3", "AB", "end_F_given_rest", "End -> first glyph given rest (bits excess)", 4, None, None),
    ("3", "AB", "end_rest_given_F", "End -> rest given first glyph (bits excess)", 4, None, None),
    ("4", "AB", "break_excess", "Junction across line breaks (bits excess)", 3, None, None),
    ("4", "AB", "inline_excess_same_n", "In-line junction at the break sample size (bits excess)", 3, None, None),
    ("4", "AB", "retention", "Break / in-line excess", 2, None, None),
    ("4", "AB", "opening_above_oe", "Same opening glyph as the line above (O/E; avoidance if < 1)", 3, lambda lo, hi: hi < 1, lambda v: v["opening_above_oe"] < 1),
    ("5", "AB", "excess", "Opening -> words 3-5 (bits excess)", 4, None, None),
    ("6", "AB_all", "peak", "Echo peak: O/E(d = 0) − mean O/E(d = ±2) (bar .05)", 3, lambda lo, hi: lo >= .05, lambda v: v["peak"] >= .05),
    ("6", "AB_all", "oe0", "Echo O/E at d = 0", 3, lambda lo, hi: lo > 1, lambda v: v["oe0"] > 1),
    ("7", "AB", "R_es", "R end-start", 3, "range", None),
    ("7", "AB", "R_ee", "R end-end", 3, "range", None),
    ("7", "AB", "R_ss", "R start-start", 3, "range", None),
    ("8", "AB_all", "m_line", "Line-final m, centered excess share (bar .02)", 3, lambda lo, hi: lo >= .02, lambda v: v["m_line"] >= .02),
    ("8", "AB_all", "r_line", "Line-final r, centered excess share", 3, None, None),
    ("8", "AB_all", "m_gap", "m before a stem, centered excess share", 3, None, None),
]


def part3():
    md = ["# T414 part 3: quire bootstrap and leave-one-quire-out\n",
          "Quires drawn with replacement within A or B (A+B items from all quires); 1,000 draws for glyph-level statistics (items 2, 4, 6, 8), "
          "200 for word-level ones and the descriptive items (1, 3, 5, 7). Nulls inside a draw: 20 shuffles. Interval: basic bootstrap 95% "
          "(judged); percentile 95% beside it (duplicated quires inflate plug-in MI, so the percentile interval sits high). "
          "LOQO: the statistic with each quire left out. Rule: `RULE.md`.\n",
          "| Item | Statistic | Variant | Layout | Estimate [basic 95%] | Percentile 95% | Leave one quire out | Rule under the interval | Quires whose removal flips it |",
          "|---|---|---|---|---|---|---|---|---|"]
    res = {}
    for item, scope, key, label, nd, rule, pt in STATS:
        for var in ("ZL", "IT2a"):
            for L in (("A", "B") if scope == "AB" else ("AB",)):
                b = boot(item, var, L)
                if not b or key not in b["summary"]: continue
                x, est, pct, lo = iv(b["summary"], key, nd); verdict = "descriptive"; fl = ""
                if rule == "range":
                    d = p12(var, "whole", "T367")["rule"][L][key]; a, z = d["lo"] / 1.5, d["hi"] * 1.5
                    ok = a <= x["basic"][0] and x["basic"][1] <= z; verdict = f"{'pass' if ok else 'FAIL'} (inside {a:.3f}–{z:.3f})"
                    fl = ", ".join(q for q, v in b["loqo"].items() if not a <= v[key] <= z)
                elif rule:
                    ok = rule(*x["basic"]); verdict = "pass" if ok else "FAIL"; fl = ", ".join(flips(b, pt))
                else: ok = None
                res[(item, key, var, L)] = ok
                md.append(f"| {item} | {label} | {var} | {L} | {est} | {pct} | {lo} | {verdict} | {fl or '—'} |")
    md += ["", "## Item 1: T225 pick across draws\n", "| Variant | Layout | Best cell has a ≥ 1 and b ≥ 1 (share of draws; bar .95) | Best cell counts | Rule |", "|---|---|---:|---|---|"]
    for var in ("ZL", "IT2a"):
        for L in "AB":
            b = boot("1", var, L)
            if not b: continue
            share = sum(d["pick_both"] for d in b["draws"]) / len(b["draws"])
            cells = [k for k in b["est"] if k.startswith("a") and len(k) == 4]
            from collections import Counter
            cnt = Counter(max(cells, key=lambda c: d[c]) for d in b["draws"])
            res[("1", "pick", var, L)] = share >= .95
            md.append(f"| {var} | {L} | {share:.2f} | {', '.join(f'{k} {v}' for k, v in cnt.most_common())} | {'pass' if share >= .95 else 'FAIL'} |")
    (OD / "part3_intervals.md").write_text("\n".join(md) + "\n")
    return res


# ---------------------------------------------------------------- part 4
def part4():
    d = load(OD / "bh.json")
    if not d: return None
    md = ["# T414 part 4: Benjamini–Hochberg within families\n", "q = .05, step-up. p from the logged z (normal, one-sided upper) unless stated.\n",
          "## Item 6: every Voynich look at the line-to-line first-glyph question\n",
          "| Task | Transcription | Look | z | p | BH-adjusted p | Passes BH |", "|---|---|---|---:|---:|---:|---|"]
    for x in d["item6"]:
        md.append(f"| {x['task']} | {x['trans']} | {x['look']} | {x['z']:.2f} | {x['p']:.2g} | {x['p_adj']:.2g} | {'yes' if x['bh_pass'] else 'no'} |")
    md += ["", "## Item 8, stem part: every glyph's excess before a plant stem (T375 end side, recomputed with its own seed and 500 draws)\n"]
    for var, v in d["item8"].items():
        md += [f"### {var} ({v['stem_tokens']} stem tokens, {len(v['rows'])} glyphs)\n",
               "| Glyph | Stem excess | z | p one-sided (rise) | BH adj | Passes | p two-sided | BH adj | Passes |", "|---|---:|---:|---:|---:|---|---:|---:|---|"]
        for x in sorted(v["rows"], key=lambda x: x["p_two"]):
            md.append(f"| `{x['glyph']}` | {x['excess']:+.3f} | {x['z']:.1f} | {x['p_up']:.2g} | {x['adj_up']:.2g} | {'yes' if x['bh_up'] else 'no'} | "
                      f"{x['p_two']:.2g} | {x['adj_two']:.2g} | {'yes' if x['bh_two'] else 'no'} |")
        md.append("")
    (OD / "part4_bh.md").write_text("\n".join(md) + "\n")
    return d


if __name__ == "__main__":
    part1(); part2(); r3 = part3(); r4 = part4()
    json.dump({"|".join(k): v for k, v in r3.items()}, open(OD / "part3_rules.json", "w"), indent=1)
    print("written")
