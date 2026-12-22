"""T586: tables for results/t586/t586.md from t586_{A,B}.json, explore_{A,B}.json and controls.json.
Usage: python3 -I -B t586_report.py RESULTS_DIR"""
import json, sys
from pathlib import Path

R = Path(sys.argv[1])
J = {L: json.loads((R / f"t586_{L}.json").read_text()) for L in "AB"}
X = {L: json.loads((R / f"explore_{L}.json").read_text()) for L in "AB"}
C = json.loads((R / "controls.json").read_text())
out = []
w = out.append
NAME = {"all": "all pairs", "diff": "same-glyph pairs removed", "within": "inside a paragraph", "within_diff": "inside a paragraph, same-glyph removed",
        "across": "across a paragraph start", "across_diff": "across a start, same-glyph removed", "l1": "line 1 above, later line below",
        "later": "later line above, later line below", "nogal": "no gallows-initial line in the pair", "nogal_diff": "no gallows-initial, same-glyph removed"}
w("## T586: what ties a line's opening to the line above?\n")
w("Plan: `plan.md`. Controls: `controls.md` (pass: %s). Null: line order shuffled within page, 2,000 draws, seed 586. Pairs are consecutive running-text lines on one page (A %d, B %d).\n"
  % (C["pass"], J["A"]["pairs"], J["B"]["pairs"]))
for kind, title in (("F", "Opening against the opening above (first glyph x first glyph)"), ("L", "Last glyph of the line above against the opening below")):
    w(f"### {title}\n")
    w("| Subset | A pairs | A MI z | A same-glyph O/E | B pairs | B MI z | B same-glyph O/E |\n|---|---:|---:|---:|---:|---:|---:|")
    for v, n in NAME.items():
        row = [n]
        for L in "AB":
            x = J[L][kind][v]
            row += [x["N"], f"{x['mi_z']:.1f}", f"{x['same_O'] / x['same_E']:.2f}" if x["same_E"] else "-"]
        w("| " + " | ".join(map(str, row)) + " |")
    w("")
w("### The ten cells that carry most of the opening MI\n")
w("Excess = a cell's MI term in the data minus its mean term in the null. Share = excess over total excess (MI minus null mean MI); the ten can sum past 100% because avoided cells, chiefly the diagonal, carry negative terms.\n")
for L in "AB":
    a = J[L]["F"]["all"]
    w(f"**{L}**: total excess {a['total_excess']:.3f} bits (MI {a['mi']:.3f}, null {a['mi_null']:.3f}); top ten share {a['top10_share']:.0%}; diagonal share {a['diag_share']:.0%}.\n")
    w("| Above | Below | O | E | O/E | z | Share of excess | Reverse cell O/E |\n|---|---|---:|---:|---:|---:|---:|---:|")
    rev = {(t["x"], t["y"]): t for t in X[L]["F"]["top"]}
    for c in a["top10"]:
        t = rev.get((c["x"], c["y"])); r = f"{t['rev_oe']:.2f}" if t and t["rev_oe"] is not None else ""
        w(f"| {c['x']} | {c['y']} | {c['O']} | {c['E']:.1f} | {c['oe']:.2f} | {c['z']:.1f} | {c['share']:.1%} | {r} |")
    w("")
w("### Concentration\n")
w("| | A | B |\n|---|---:|---:|")
for lab, f in (("Concentration (ten largest absolute excesses over all absolute excesses), data", lambda L: f"{J[L]['F']['all']['conc']:.2f}"),
               ("Same, 95th percentile of 200 shuffled datasets", lambda L: f"{J[L]['F']['all']['conc_ctl']['p95']:.2f}"),
               ("Exploratory: top ten share of the summed positive excess, data", lambda L: f"{X[L]['F']['top10_pos_share']:.2f}"),
               ("Same, 95th percentile of 200 shuffled datasets", lambda L: f"{X[L]['F']['ctl_top10_p95']:.2f}"),
               ("Exploratory: cells needed for half of the positive excess, data (shuffled median)", lambda L: f"{X[L]['F']['cells_to_half']} ({X[L]['F']['ctl_half_p50']:.0f})"),
               ("Top-successor share, data (null mean)", lambda L: f"{X[L]['F']['succ_obs']:.2f} ({X[L]['F']['succ_null']:.2f})"),
               ("Top-successor share z, all pairs / same-glyph removed", lambda L: f"{J[L]['F']['all']['succ_z']:.1f} / {J[L]['F']['diff']['succ_z']:.1f}")):
    w(f"| {lab} | {f('A')} | {f('B')} |")
w("\n### Gallows (opening glyph k t p f and the bench forms), above x below\n")
w("| Cell | A O | A E | A O/E | A z | B O | B E | B O/E | B z |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
for k in ("gal>gal", "gal>not", "not>gal", "not>not", "same_gallows", "other_gallows"):
    r = [k]
    for L in "AB":
        g = J[L]["F"]["all"]["gallows"][k]; r += [g["O"], f"{g['E']:.1f}", f"{g['oe']:.2f}", f"{g['z']:.1f}"]
    w("| " + " | ".join(map(str, r)) + " |")
w("\n### Cells with E >= 5 and |z| >= 4 (opening table)\n")
for L in "AB":
    w(f"**{L}**: " + "; ".join(f"{c['x']}>{c['y']} {c['O']}/{c['E']:.1f} (z {c['z']:.1f})" for c in J[L]["F"]["all"]["sig"]) + "\n")
w("Closing > opening: " + "; ".join(f"{L}: " + ("; ".join(f"{c['x']}>{c['y']} {c['O']}/{c['E']:.1f} (z {c['z']:.1f})" for c in J[L]["L"]["all"]["sig"]) or "none") for L in "AB") + "\n")
w("### Power of the across-start comparison\n")
w("| Lang | Measure | Across-start pairs | Median z of inside-paragraph pairs subsampled to that size | Across-start z |\n|---|---|---:|---:|---:|")
for L in "AB":
    for kind, n in (("F", "opening"), ("L", "closing > opening")):
        p = J[L][kind]["power_across"]; w(f"| {L} | {n} | {p['n']} | {p['median_z']:.1f} | {J[L][kind]['across']['mi_z']:.1f} |")
(R / "t586.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
