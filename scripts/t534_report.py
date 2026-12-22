"""T534 report: tables from results/t534/t534.json. Usage: python3 -I -B t534_report.py RESULTS_DIR"""
import json, statistics, sys
from pathlib import Path

D = Path(sys.argv[1]); J = json.loads((D / "t534.json").read_text())
ARMS, NAMES = ("r0", "t522", "t530"), {"r0": "r 0", "t522": "T522 strict", "t530": "T530 edge-keeping"}
seeds = range(590, 595)
run = lambda a, L, s: J["runs"][f"{a}|{L}|{s}"]
med = lambda xs: statistics.median(xs)
out = ["## T534: word types that change spelling per quire", "", "Medians over seeds 590-594. Per transition q-1 -> q; mean over transitions in the per-text columns.",
       "Share = of non-fused tokens of the quire. Top-50 = the 50 most frequent plaintext units.", ""]
out += ["### Per text (median of 5 seeds)", "",
        "| Layout | Arm | Quires | Edits, all | Edits / transition | Types changed | Tokens on changed types | Tokens new-spelling, expected | Top-50 tokens on changed types | Top-50 new-spelling, expected | New-spelling, observed | Expected new vs quire 0 | Drift rho |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
for L in "AB":
    for a in ARMS:
        S = [run(a, L, s)["summary"] for s in seeds]; n = J["quires"][L] - 1
        m = lambda k: med(x[k] for x in S)
        out.append(f"| {L} | {NAMES[a]} | {J['quires'][L]} | {m('edits'):.0f} | {m('edits') / n:.1f} | {m('prev_all_types'):.1%} | {m('prev_all_tokens'):.1%} | {m('prev_all_expected'):.1%} | "
                   f"{m('prev_top_tokens'):.1%} | {m('prev_top_expected'):.1%} | {m('prev_all_observed'):.1%} | {m('base_all_expected'):.1%} | {m('rho'):+.3f} |")
out += ["", "### Per quire (median of 5 seeds)", "",
        "Quire 1 is the first revision. Types = distinct non-fused units in the quire; changed = producible spellings differ from the previous quire's.", "",
        "| Layout | Arm | Quire | Edits | Unigram / prefix / suffix | Types | Types changed | Tokens | Tokens on changed types | New-spelling expected | New-spelling observed | Top-50 changed types | Top-50 expected new |",
        "|---|---|---:|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|"]
for L in "AB":
    for a in ("t522", "t530"):
        for q in range(1, J["quires"][L]):
            rows = [run(a, L, s)["rows"][q - 1] for s in seeds]
            c = lambda col: med(r["by_col"].get(col, 0) for r in rows)
            out.append(f"| {L} | {NAMES[a]} | {q} | {med(r['edits'] for r in rows):.0f} | {c('unigram'):.0f} / {c('prefix'):.0f} / {c('suffix'):.0f} | "
                       f"{med(r['prev_all']['types'] for r in rows):.0f} | {med(r['prev_all']['types_changed'] for r in rows):.0f} | {med(r['tokens'] for r in rows):.0f} | "
                       f"{med(r['prev_all']['tokens_changed'] / r['prev_all']['tokens'] for r in rows):.1%} | {med(r['prev_all']['expected_new'] / r['prev_all']['tokens'] for r in rows):.1%} | "
                       f"{med(r['prev_all']['observed_new'] / r['prev_all']['tokens'] for r in rows):.1%} | {med(r['prev_top']['types_changed'] for r in rows):.0f} of {med(r['prev_top']['types'] for r in rows):.0f} | "
                       f"{med(r['prev_top']['expected_new'] / r['prev_top']['tokens'] for r in rows):.1%} |")
out += ["", "### Each text", "", "| Layout | Arm | Seed | Edits | Tokens on changed types | Top-50 expected new | Observed new | Drift rho | p |", "|---|---|---:|---:|---:|---:|---:|---:|---:|"]
for L in "AB":
    for a in ARMS:
        for s in seeds:
            x = run(a, L, s)["summary"]
            out.append(f"| {L} | {NAMES[a]} | {s} | {x['edits']} | {x['prev_all_tokens']:.1%} | {x['prev_top_expected']:.1%} | {x['prev_all_observed']:.1%} | {x['rho']:+.3f} | {x['p']:.3f} |")
C = J["correlations"]; ms = ["edits", "prev_top_expected", "prev_all_expected", "prev_all_tokens", "prev_top_tokens", "prev_all_observed", "base_top_expected"]
out += ["", "### Spearman of drift rho against each measure", "",
        "Revised = T522 and T530 together (10 texts per layout); pooled adds r 0 (15); single arms have 5 texts, so read them as noise.", "",
        "| Layout | Texts | " + " | ".join(ms) + " |", "|---|---|" + "---:|" * len(ms)]
for L in "AB":
    for lab in ("revised", "pooled", "t522", "t530"):
        out.append(f"| {L} | {lab} | " + " | ".join(f"{C[f'{L}|{lab}'][m]:+.2f}" for m in ms) + " |")
R = J["ratio_t530_over_t522"]
out += ["", "### T530 over T522 (ratio of medians)", "", "| Layout | Edits | Tokens on changed types | Top-50 expected new | All expected new | Observed new | Drift rho |", "|---|---:|---:|---:|---:|---:|---:|"]
for L in "AB":
    out.append(f"| {L} | {R[L]['edits'] - 1:+.1%} | {R[L]['prev_all_tokens'] - 1:+.1%} | {R[L]['prev_top_expected'] - 1:+.1%} | {R[L]['prev_all_expected'] - 1:+.1%} | {R[L]['prev_all_observed'] - 1:+.1%} | {R[L]['rho'] - 1:+.1%} |")
out += ["", f"Rule (plan.md): Spearman difference (top-50 expected new minus edits) {J['rule']['spearman_difference_token_minus_edits']}; token ratio closer to rho ratio than edit ratio: {J['rule']['token_ratio_closer_to_rho_ratio']}.",
        f"Verdict: **{J['verdict']}**."]
(D / "t534.md").write_text("\n".join(out) + "\n"); print("\n".join(out))
