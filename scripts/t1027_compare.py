#!/usr/bin/env python3
"""T1027: compare the recount (t1027_recount) with T861's published tables, write checks.csv and
unstated.csv.

Usage: python3 -I -B scripts/t1027_compare.py DL_IVTFF_DIR WORKTREE OUT_DIR [SECOND_RUN_DIR]
OUT_DIR must hold the output of t1027_recount.py. Reads results/t861/*.csv only after the recount.
"""
import csv
import hashlib
import os
import sys
from fractions import Fraction
from math import sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1027_recount as R  # noqa: E402


def read(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def diff_cases(mine, pub, label, fname):
    """Rows (1-based file line = index + 2) where the two row lists differ."""
    cases = []
    for i in range(max(len(mine), len(pub))):
        a = mine[i] if i < len(mine) else None
        b = pub[i] if i < len(pub) else None
        if a != b:
            cases.append(f"{fname}:{i + 2} mine={a} published={b}")
    return cases


def main():
    dl, wt, out = sys.argv[1], sys.argv[2], sys.argv[3]
    second = sys.argv[4] if len(sys.argv) > 4 else None
    R.lower_priority()
    pub = os.path.join(wt, "results", "t861")
    loci, _ = R.read_loci(os.path.join(dl, "ZL3b-n.txt"))
    conv = dict(R.BASE)
    rings = R.build_rings(loci, conv)
    st, S = R.summarize(rings)
    summ = {r["quantity"]: r["value"] for r in read(os.path.join(out, "summary.csv"))}
    sweep = read(os.path.join(out, "sweep.csv"))
    ctrl = {r["control"]: r["value"] for r in read(os.path.join(out, "controls.csv"))}
    score = read(os.path.join(pub, "score.csv"))[0]

    order = sorted(range(len(rings)), key=lambda i: (rings[i][0]["page"], i))
    rings_pub = [rings[i] for i in order]
    st_pub = [st[i] for i in order]
    moved = sum(1 for k, i in enumerate(order) if k != i)

    checks = []

    def add(cid, what, exp, obs, ok, cases=""):
        checks.append([cid, what, exp, obs, "pass" if ok else "FAIL", cases or "none"])

    add("C01", "rings", 32, S["rings"], S["rings"] == 32)
    add("C02", "label positions", 363, S["labels"], S["labels"] == 363)
    add("C03", "unreadable positions", 8, S["unreadable"], S["unreadable"] == 8)
    add("C04", "edges removed", 16, S["removed"], S["removed"] == 16)
    add("C05", "eligible edges", 347, S["edges"], S["edges"] == 347)
    add("C06", "matching edges", 108, S["matches"], S["matches"] == 108)
    E = S["E"]
    add("C07", "expectation to 1 decimal (T861 prints 105.550; exact fraction "
        f"{score['exact_mean']})", "105.6", f"{float(E):.1f} ({float(E):.6f})",
        f"{float(E):.1f}" == "105.6" and E == Fraction(score["exact_mean"]))

    n9999 = 9999
    pub_p = float(score["p"])
    se = sqrt(pub_p * (1 - pub_p) / n9999)
    p_mc = float(summ["p_mc_9999_seed1027"])
    add("C08", "p from my stdlib 9,999 draws (seed 1027) vs published .3692 within .015",
        f"{pub_p:.4f} +- .015", f"{p_mc:.4f} (diff {p_mc - pub_p:+.4f}; published SE {se:.4f})",
        abs(p_mc - pub_p) <= .015)
    p_ex = float(summ["p_exact_upper_tail_ge"])
    add("C09", "exact upper-tail P(X >= 108) vs published .3692 within .015 "
        "(exact convolution of per-ring arrangement counts, no sampling)",
        f"{pub_p:.4f} +- .015",
        f"{p_ex:.6f} (diff {p_ex - pub_p:+.4f}, {(p_ex - pub_p) / se:+.2f} published SE); "
        f"exact P(X=108) {summ['p_exact_ties']} vs published ties {int(score['ties']) / n9999:.4f}",
        abs(p_ex - pub_p) <= .015)

    # C10 published tables
    bad = []
    pr = read(os.path.join(pub, "rings.csv"))
    mine = [dict(ring=str(i), eligible=str(s["h"]), matches=str(s["O"]),
                 exact_mean=str(s["E"])) for i, s in enumerate(st_pub, 1)]
    pr_n = [dict(ring=r["ring"], eligible=r["eligible"], matches=r["matches"],
                 exact_mean=str(Fraction(r["exact_mean"]))) for r in pr]
    bad += diff_cases(mine, pr_n, "rings", "results/t861/rings.csv")
    inv = read(os.path.join(pub, "inventory.csv"))
    mine = [dict(ring=str(i), page=r[0]["page"], type=r[0]["typ"], labels=str(s["n"]),
                 readable=str(s["m"]), edges=str(s["h"]))
            for i, (r, s) in enumerate(zip(rings_pub, st_pub), 1)]
    bad += diff_cases(mine, inv, "inventory", "results/t861/inventory.csv")
    pe = read(os.path.join(pub, "edges.csv"))
    mine = []
    for i, (r, s) in enumerate(zip(rings_pub, st_pub), 1):
        for (a, b, el, mt) in s["edges"]:
            if el:
                mine.append(dict(ring=str(i), from_locus=f"{r[a]['page']}.{r[a]['num']}",
                                 to_locus=f"{r[b]['page']}.{r[b]['num']}", match=str(int(mt))))
    bad += diff_cases(mine, pe, "edges", "results/t861/edges.csv")
    ps = read(os.path.join(pub, "slots.csv"))
    mine = []
    for i, r in enumerate(rings_pub, 1):
        for j, L in enumerate(r, 1):
            mine.append(dict(ring=str(i), order=str(j), locus=f"{L['page']}.{L['num']}",
                             angle=str(L["clock"] * .5), readable=str(int(L["ok"]))))
    pn = [dict(ring=r["ring"], order=r["order"], locus=r["locus"],
               angle=str(float(r["angle"])), readable=r["readable"]) for r in ps]
    mn = [dict(m, angle=str(float(m["angle"]))) for m in mine]
    bad += diff_cases(mn, pn, "slots", "results/t861/slots.csv")
    pm = read(os.path.join(pub, "margins.csv"))
    mine = []
    for i, (r, s) in enumerate(zip(rings_pub, st_pub), 1):
        for g in sorted(s["cnt"]):
            mine.append(dict(ring=str(i), final=g, count=str(s["cnt"][g])))
    bad += diff_cases(mine, pm, "margins", "results/t861/margins.csv")
    zsha = hashlib.sha256(open(os.path.join(dl, "ZL3b-n.txt"), "rb").read()).hexdigest()
    src = read(os.path.join(pub, "source.csv"))[0]["sha256"]
    if zsha != src:
        bad.append(f"results/t861/source.csv:2 ZL3b-n.txt sha256 mine={zsha} published={src}")
    add("C10", "published rings, inventory, edges, slots, margins and source hash vs mine "
        f"({len(pr)} + {len(inv)} + {len(pe)} + {len(ps)} + {len(pm)} rows)", "no difference",
        f"{len(bad)} differing rows", not bad, "; ".join(bad[:20]))

    # draws vs exact null
    dist = []
    with open(os.path.join(out, "null_distribution.csv"), newline="") as fh:
        for r in csv.DictReader(fh):
            dist.append((int(r["matches"]), Fraction(r["arrangements_share"])))
    pe_, peq, mean, tot, N = R.exact_tail(rings, st, S["matches"])
    var = Fraction(sum(i * i * v for i, v in enumerate(tot)), N) - mean * mean
    draws = [int(r["matches"]) for r in read(os.path.join(pub, "draws.csv"))]
    dm = sum(draws) / len(draws)
    dv = sum((x - dm) ** 2 for x in draws) / len(draws)
    cdf = 0
    ks = 0.0
    cum = [0] * (max(max(draws), len(tot)) + 2)
    for x in draws:
        cum[x] += 1
    run_e = 0
    run_x = 0
    for x in range(len(cum)):
        run_x += cum[x]
        run_e += tot[x] if x < len(tot) else 0
        ks = max(ks, abs(run_x / len(draws) - float(Fraction(run_e, N))))
    lim = 1.36 / sqrt(len(draws))
    z = (dm - float(mean)) / sqrt(float(var) / len(draws))
    add("C10b", "published 9,999 draws vs exact null: mean, variance, max CDF gap "
        f"(95% KS limit {lim:.4f})", "consistent",
        f"mean {dm:.3f} vs {float(mean):.3f} (z {z:+.2f}); var {dv:.2f} vs {float(var):.2f}; "
        f"KS {ks:.4f}", abs(z) < 3 and ks < lim and abs(dv / float(var) - 1) < .1)

    # C11 brute force
    add("C11", "formula E and ring_poly vs brute force (all ordered pairs; full enumeration of "
        f"arrangements on the {ctrl['rings_enumerated_m_le_8']} rings with m <= 8)", 0,
        ctrl["brute_force_disagreements"], ctrl["brute_force_disagreements"] == "0")

    # C12 negative controls
    br, nw = int(ctrl["bridge_unreadable_matches"]), int(ctrl["no_closing_edge_matches"])
    self_bad = []
    mut = [dict(r) for r in mine[:]]
    if mut:
        mut[0] = dict(mut[0], count="999")
    inj = diff_cases(mut, pm, "margins", "x")
    ok12 = br != 108 and nw != 108 and len(inj) == 1
    add("C12", "negative controls change the numbers: bridging unreadable, dropping closing "
        "edge, one altered margin row in the comparison", "each differs from the true result",
        f"bridge {br} matches, no wrap {nw}, injected row flagged {len(inj)}", ok12)

    # final-glyph classes
    multi = sum(1 for r in rings for L in r if L["ok"] and len(L["final"]) > 1)
    ends_h = sum(1 for r in rings for L in r if L["ok"] and L["words"][-1].endswith("h"))
    add("C14", "readable labels whose final glyph spans several letters (ch sh cth ckh cph cfh)",
        "report", f"{multi} of {S['labels'] - S['unreadable']}; last words ending in h: {ends_h}",
        True)

    # C13 two runs
    if second:
        diffs = []
        for f in sorted(os.listdir(out)):
            if f.endswith(".csv") and f not in ("checks.csv", "unstated.csv"):
                a = open(os.path.join(out, f), "rb").read()
                b = open(os.path.join(second, f), "rb").read()
                if a != b:
                    diffs.append(f)
        add("C13", "second recount run byte-identical", "identical",
            "identical" if not diffs else "differs: " + " ".join(diffs), not diffs)

    with open(os.path.join(out, "checks.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["id", "check", "expected", "observed", "status", "failing_cases_file_line"])
        w.writerows(checks)

    # unstated steps
    def sw(c, v):
        for r in sweep:
            if r["convention"] == c and r["value"] == v:
                return (f"rings {r['rings']}, unreadable {r['unreadable']}, edges {r['edges']}, "
                        f"matches {r['matches']}, E {r['expected']}")
        return "n/a"

    base = sw("typekey", "type")
    rows = [
        ["ring set", "T527's 32 clocked rings (no rule given)",
         "maximal same-type run on a page, clock on every locus, >= 4, type starts L or R "
         "(from T517/T527 plans)",
         "t517.parse: new run at page or type change or '@' on an L type; ring if >= 4, every "
         "locus clocked, type L/R", "rule differs in form, same rings",
         sw("runrule", "reviewed"), "plan item 3"],
        ["marker in type key", "unstated", "ignored (@Lz and &Lz are one type)",
         "ignored except '@' on L starts a run", "none",
         "marker+type would give: " + sw("typekey", "marker+type"), "listed in plan"],
        ["clock angle", "'increasing clock angle'", "30 deg/h + .5 deg/min, 12:xx same as 00:xx",
         "(h % 12) * 30 + m * .5", "none", sw("clock12", "raw"), "listed in plan"],
        ["ring numbering", "unstated", f"file order of the ZL page ({moved} rings numbered differently)",
         "t527.get_rings sorts pages by name, then file order within a page", "labels only; "
         "compared after sorting mine the same way", base, "not in plan"],
        ["clock ties", "numeric locus number", "integer after the dot",
         "int(id.split('.')[1])", "none; string order: " + sw("tie", "str"), base, "stated"],
        ["unreadable test", "'unreadable' undefined in T861 text",
         "any character outside a-z after cleaning, empty label unreadable",
         "every word must match [a-z]+; empty -> None", "none",
         "'?' and '@' only would give: " + sw("unreadable", "qmark_at"), "listed in plan"],
        ["bracket reading", "unstated", "[a:b] takes a", "regex group 1 (first reading)", "none",
         "second reading would give: " + sw("bracket", "second"), "listed in plan"],
        ["whitespace in labels", "unstated", "splits words", "does not split (only . , <->)",
         "none", sw("space", "keep"), "not in plan"],
        ["final glyph tokenizer", "'final EVA glyph'",
         "cth ckh cph cfh ch sh are single glyphs, else one letter, left to right",
         "song_check.TOK findall of cth|ckh|cph|cfh|ch|sh|[a-z]", "none",
         f"right-to-left or last letter: {sw('tokenizer', 'letter')}; "
         f"{multi} readable labels end in a multi-letter glyph", "listed in plan"],
        ["last word", "'last word'", "last non-empty word after splitting on . , <->",
         "w[-1] of non-empty words", "none", base, "stated"],
        ["pages", "ZL3b-n.txt", "every locus line", "pages with a header line (includes fRos)",
         "none", sw("pages", "rv_only"), "listed in plan"],
        ["closing and unreadable edges", "'including last to first', 'without bridging'",
         "edge i to i+1 on original positions, eligible only if both readable",
         "same (geometry() on the mask)", "none",
         f"bridging would give {br} matches; dropping the closing edge {nw}", "stated"],
        ["expectation", "h * sum c(c-1) / (m(m-1)) per ring, summed",
         "Fraction per ring, sum", "Fraction per ring, sum", "none; identical fraction "
         f"{score['exact_mean']}", base, "stated"],
        ["null stream", "NumPy PCG64 seeded [861, 2, 0, 1]", "stdlib Random(1027), 9,999 draws, "
         "plus exact convolution", "numpy default_rng([861,2,0,1])", "p differs by sampling only",
         f"mine {summ['p_mc_9999_seed1027']}, exact {float(pe_):.6f}, published {score['p']}",
         "stated"],
    ]
    with open(os.path.join(out, "unstated.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["step", "what the plan says", "my blind reading", "reviewed code",
                    "difference", "effect on counts (or of the alternative)", "plan.md status"])
        w.writerows(rows)

    fails = [c for c in checks if c[4] != "pass"]
    print(f"{len(checks)} checks, {len(fails)} fail")
    for c in checks:
        print(c[0], c[4], c[3])


if __name__ == "__main__":
    main()
