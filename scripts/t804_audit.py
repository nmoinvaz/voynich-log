"""T804: why the undecided findings since F705 are undecided.

Records audit. Reads findings.csv, tasks.csv and result files; runs no score, gate or solver.
Usage: python3 -I -B t804_audit.py ROOT OUTDIR
"""
import csv
import math
import os
import sys
from statistics import NormalDist

ROOT, OUT = sys.argv[1], sys.argv[2]
ND = NormalDist()
Z80 = 1.645 + ND.inv_cdf(0.8)  # one-sided .05 and 80% power


def f_det(d, n=20):
    p = (d + 0.5) / (n + 1)
    z = ND.inv_cdf(p) + 1.645
    return (Z80 / z) ** 2 if z > 0.3 else None


def f_z(z_now, z_need=Z80):
    return (z_need / z_now) ** 2


def f_bar(d, bar, n=20):
    """Gate whose positive call needs z >= bar (not 1.645): mean z needed is bar + .842."""
    p = (d + 0.5) / (n + 1)
    z = ND.inv_cdf(p) + bar
    return ((bar + 0.8416) / z) ** 2 if z > 0.3 else None


def f_pow(p):
    z = ND.inv_cdf(p) + 1.645
    return (Z80 / z) ** 2


def f_se(se_now, se_need):
    return (se_now / se_need) ** 2


def f_gate(target, mean, sd):
    return (Z80 / ((target - mean) / sd)) ** 2


def fmt(x):
    if x is None:
        return ">150 (gate at floor)"
    return f"{x:.1f}x" if x < 100 else f"{x:.0f}x"


# R(fid, cause, cause2, rule_out, numbers, bars, gate, units, readings, rd_code, rd_note, mu_code, mu_note,
#   calcs, basis, klass, anchors)
ROWS = []


def R(fid, cause, cause2, rule_out, numbers, bars, gate, units, readings, rd, rd_note, mu, mu_note,
      calcs, basis, klass, anchors):
    ROWS.append(dict(fid=fid, cause=cause, cause2=cause2, rule_out=rule_out, numbers=numbers, bars=bars,
                     gate=gate, units=units, readings=readings, rd=rd, rd_note=rd_note, mu=mu,
                     mu_note=mu_note, calcs=calcs, basis=basis, klass=klass, anchors=anchors))


R("F706", "SPLIT", "BARS", "mixed (copied-words rule needs two tests; one passes)",
  "rare bands .517; common .285; partner-only types 18 vs predicted 13.26, shuffle 16.19, p .2537",
  "copied: rare >= .5 and p < .01; shared mix: 50+ band >= .5", "none; control passed (-12.12 reproduced, 4 of 5 T303 called copied)",
  "30 sheets; 18 exclusive types", "ZL3b", "N", "IT2a covers the same sheets", "N", "all 30 sheets already in",
  [("Poisson z of 18 vs 13.26 to p<.01", f_z(abs(18 - 13.26) / math.sqrt(13.26), 2.326))],
  "z = (18-13.26)/sqrt(13.26) = 1.30; sheets scale z as sqrt(n); target z 2.33 (p .01)", "C",
  [("results/t629/t629.md", "| Voynich | -12.12"), ("results/t629/t629.md", "Whole-vocabulary check")])

R("F709", "OTHER", "GATE", "refuted by the literal rule (no same-page one-edit pair); logged undecided",
  "same-page one-edit pairs 0 and 0 (of 45 and 44 same-page pairs); across pages 3 ZL, 1 IT2a; IT2a floor p .0505",
  "favored p < .01 both readings; refuted p > .2 both", "ten planted pairs 20/20; one or few pairs not covered",
  "45 / 44 same-page pairs; 1 cross-page pair (IT2a)", "ZL3b, IT2a", "P",
  "GC2a would give a third spelling set; not in the plan and untested", "N", "top 5% and 2-4-use words already beside",
  [], "not estimable: the p floor is set by the number of possible pairs (1 in IT2a gives .0505)", "C",
  [("results/t633/README.md", "unreachable here"), ("results/t633/README.md", "gives **refuted**")])

R("F710", "SPLIT", "", "partial (section A passes gallows bar, B does not)",
  "MI z 8.2 A / 11.8 B; gallows O/E inside paragraphs ZL .446 A, 1.070 B; IT2a .495 A, 1.063 B; 10 of 10 pairs > 1.3",
  "replicated: MI z >= 4 both, gallows O/E < .7 both, >= 3 of 10 pairs; not replicated: MI z < 2 both", "n/a; ZL values reproduced",
  "inside-paragraph line pairs", "IT2a (ZL beside)", "N", "B reads 1.07 in ZL and 1.06 in IT2a: stable", "N",
  "not a power problem; B is at 1", [], "no unit estimate needed", "A",
  [("results/t635/README.md", "partial"), ("results/t635/README.md", "1.063")])

R("F717", "BARS", "SPLIT", "undecided (D inside neither band)",
  "ZL D +.075, 95% +.007 to +.140, p .079; IT2a D -.083 (25 centered lines; without them +.041, p .26)",
  "leaning: D >= .10 at p < .01 both; not leaning: 95% interval below .10 both", "simulated editors 0/20 and 20/20 (passed)",
  "ZL 103 marks under full lines, 372 under short; IT2a 136 / 373", "ZL3b, IT2a", "N", "one editor marked both files", "N", "all marks in",
  [("SE .0339 to .0128 so upper < .10 at D .075", f_se(0.0339, 0.0128))],
  "SE from the 95% interval (.133 / 3.92); need upper bound < .10 at the same D", "C",
  [("results/t638/README.md", "+.075"), ("results/t638/README.md", "0/20")])

R("F722", "CONTROL", "", "model at fault by count (36 of 38 >= 2/3), but registered control failed",
  "found key beats best key by > 2% in 36 of 38 cells; margins T580 +23.7% to +37.6%, T535 +5.3% to +18.2%",
  "search at fault >= 2/3 of cells; model at fault >= 2/3; else mixed", "1% limit on reading cells failed (1.08, 1.45, 1.32%) and stays failed; 8/8 reruns match to 1e-9",
  "38 cells (own cipher text)", "own cipher texts", "N", "no manuscript reading involved", "Y", "superseded by F731 (T650)",
  [], "n/a", "A", [("results/t642/t642.md", "1.08"), ("results/t642/t642.md", "Model at fault (found wins by > 2%) | 36")])

R("F728", "BARS", "", "undecided (break point between the two bars)",
  "break point .885 on T580 B (decides), .862 on T535 B; T535 seed 2 fails at match .87",
  "worth building if <= .85; not worth if > .95", "controls passed (0% = .913 ceiling, 100% = mdl)",
  "36 cells: 5 shares x 2 draws x 3 seeds, 2 texts", "own cipher texts", "N", "no manuscript reading", "Y",
  "finer share grid (10 points) and more draws are cheap; no interval was logged", [], "not derivable: no interval on the break point", "D",
  [("results/t645/t645.md", ".885"), ("results/t645/t645.md", "break")])

R("F731", "SPLIT", "BARS", "mixed (T580 B and T535 B point opposite ways)",
  "found key leads by > 2% in 10 of 36 cells (all T580 B, 10 of 18); pinned key wins in 17 of 18 T535 B cells",
  ">= 24 of 36 either way", "controls passed (true splits 0% gap, nothing pinned 1e-9)", "36 cells", "own cipher texts",
  "N", "no manuscript reading", "Y", "more texts would show whether the split is per text; rule pooled two texts",
  [], "n/a", "D", [("results/t650/t650.md", "10 of 36"), ("results/t650/t650.md", "| T535 B | 0 | 17 | 1 | 18 |")])

R("F734", "OTHER", "", "undecided (gap +20.84 lies outside both bands, on the side the rule did not name)",
  "first-minus-last gap +20.84 points, 95% +18.72 to +23.03; first glyph 98.32%, last word 77.48%",
  "less reliable: gap <= -5, interval off 0; as reliable: interval inside -3..+3", "self-agreement 100%, planted drops found 20/20",
  "1,905 lines", "ZL3b, IT2a, GC2a", "N", "already all three", "N", "interval is tight (+-2.2)", [],
  "answered: openings are the steady part", "A",
  [("results/t654/README.md", "20.84"), ("results/t654/README.md", "| Pooled | 1,905 | 98.32%")])

R("F738", "OTHER", "", "undecided (gap +9.19 outside both bands, other way from the worry)",
  "last-glyph agreement 98.02% vs first word's last glyph 88.83%, +9.19 points, 95% +7.86 to +10.56",
  "less reliable: gap <= -5; as reliable: inside -3..+3", "self-agreement 100%; planted found, all-position not",
  "3,687 lines in the gap table; 3,793 readable line ends, 3,719 unanimous", "ZL3b, IT2a, GC2a", "N", "already all three", "N", "interval tight", [],
  "answered: line-final m excess persists (+.142 / +.144 vs +.142 / +.152)", "A",
  [("results/t659/README.md", "9.19"), ("results/t659/README.md", "98.02")])

R("F742", "BARS", "", "partial (shares reached, A's edge MI and R just below bands)",
  "A edge MI .0887 vs floor .0890; R .0609 vs .0634; y/t/ch within 20% on every seed",
  "can: all six shares within 20% and 12 traits kept; cannot: y below half in both", "no-freedom texts equal T595 byte for byte; chooser reaches made-up targets",
  "5 seeds per section; 5 extra A seeds exploratory (p .11)", "generated text", "N", "no manuscript reading", "Y",
  "more seeds are cheap", [("p .11 to .05 on seeds", f_z(ND.inv_cdf(1 - 0.11), 1.645))],
  "seeds scale z as sqrt(n); p .11 is z 1.23", "D",
  [("results/t649/t649.md", ".0887"), ("results/t649/t649.md", "p .11")])

R("F758", "SPLIT", "BARS", "between (B unusual-leaning, A ordinary)",
  "ZL B D -.245 (-.302 to -.188) vs lowest manuscript D4 -.135 (-.216 to -.053), overlap; ZL A +.011; IT2a B -.352 (-.413 to -.289), GC2a B -.268 (-.318 to -.218)",
  "unusual: A and B both below the lowest manuscript's mean, intervals clear; ordinary: both inside the range", "exact null checked; plants 20/20",
  "ZL B 1,432 lines; D4 655 lines", "ZL3b (IT2a, GC2a beside)", "P",
  "IT2a-B and GC2a-B intervals clear D4's; A stays above D4's mean in every reading so 'unusual' can never be met",
  "N", "whole book in; D4 is fixed", [("ZL B SE .029 to .0145 to clear D4's upper bound", f_se(0.029, 0.0145))],
  "SE from interval half-width; needs B interval to clear D4's interval at the same D", "A",
  [("results/t667/README.md", "| D4 |"), ("results/t667/README.md", "IT2a-B")])

R("F761", "SPLIT", "GATE", "mixed (section side passes, hand side does not)",
  "S-H gap -.0023 vs null -.0149, p .002 (IT2a .007); S-X +.0642 vs +.0636, p .15 (IT2a .25)",
  "topic: S>H and S>X both p < .01; none: both p > .05", "shuffle control 11 and 6 of 200 at p<.05 (bar 16); planted section words 20/20; hand plant found 9/20 (T656)",
  "pairs 3,839 / 2,611 / 2,936 / 12,807; 64 pages movable in hand null", "ZL3b, IT2a", "N", "same pages", "N", "whole book in",
  [("hand plant 9 of 20", f_det(9))], "from the 9/20 hand-vocabulary plant (T656)", "C",
  [("results/t669/t669.md", "So p = .15 is weak evidence"), ("results/t669/t669.md", "only 9 of 20 runs")])

R("F765", "BARS", "", "undecided (OR between 1.2 and 1.5, p tiny)",
  "Mantel-Haenszel OR 1.33, p .0001; exchange null centers at .80; one word earlier .82",
  "replicates: OR >= 1.5 and p < .01; none: OR < 1.2 or p > .05", "planted OR 2.0 found 20/20; unplanted 0/20; F452's 2.24 reproduced",
  "2,242 gaps in GC2a", "GC2a (ZL beside)", "N", "no unused independent reading with many marks (RF1b derived, FG2a has 4)", "N",
  "p is .0001: the gap to the bar is effect size, not power", [], "needs gap widths measured from images (T682 queued)", "E",
  [("results/t680/README.md", "1.33"), ("results/t680/README.md", "| GC2a continuing | 1.335 | .797")])

R("F766", "BARS", "", "undecided (OR 1.48 just under 1.5, p .050 vs .01)",
  "OR 1.48, p .050 (exact .048); one word earlier 1.41; A 1.70, B .50",
  "crowding: OR >= 1.5 and p < .01; none: OR < 1.2 or p > .05", "planted OR 2.0 found; unplanted below false-call bar",
  "54 variable lines", "ZL3b vs GC2a (IT2a beside)", "N", "IT2a marks no uncertain spaces", "N", "lines where both give the same glyph string",
  [("p .048 to .01 at OR 1.48", f_z(ND.inv_cdf(1 - 0.048), 2.326))], "p .048 is z 1.66; target z 2.33", "C",
  [("results/t681/README.md", "1.48"), ("results/t681/README.md", "54")])

R("F783", "BARS", "SPLIT", "mixed (ZL rho interval above 0 but under .3; IT2a unlike)",
  "ZL rho .200 (.021 to .287); IT2a unlike; 1 of 7 pairs recurs in line (q>ch 1.21); 4 of 7 reverse",
  "line-like: interval > .3 and >= 5 of 7; unlike: interval includes 0 and <= 2 of 7", "synthetic 17/20 (bar 16); shuffle 20/20",
  "89 eligible pairs, page bootstrap", "ZL3b, IT2a", "N", "IT2a already unlike", "N", "classes fixed", [],
  "answered in substance: unlike (4 of 7 reverse)", "A",
  [("results/t702/t702.md", ".200"), ("results/t702/t702.md", "unlike")])

R("F784", "GATE", "OTHER", "untestable for item 9 and G; item 11's F testable only",
  "gate hits of 20: plume to next word 3, 3, 5 (hands 1-3); nearby plumes 0; G 1-2; F 19, 18, 19 (ZL), 12, 17, 15 (IT2a)",
  "16 of 20 per hand; shared needs >= 2 testable hands", "pooled ZL reproduced (plume z 7.36, G -.115, F .218)",
  "three hands (hand 1 = 112 of A's 114 pages)", "ZL3b, IT2a", "N", "same pages", "N", "hands fixed",
  [("plume d=3", f_det(3)), ("plume d=5", f_det(5))], "gate detection d of 20, power model below", "C",
  [("results/t700/README.md", "| plume, next word | ZL3b | 3 / 15"), ("results/t700/README.md", "Gate, plants positive of 20")])

R("F785", "BARS", "GATE", "mixed (2 of 19 manuscripts positive: not none, not a quarter)",
  "P1 O/E 1.333 (peak .176), H2 1.143 (.117), ZL 1.098 (.053); matched gate: 0 of 21 pass, best H1 15 of 20",
  "Voynich-specific: none positive; ordinary: >= a quarter positive", "ZL reference reproduced; gate frozen at 436cef2",
  "19 gated manuscripts of 21", "21 manuscripts (T652) + ZL", "N", "not a transcription question", "N", "manuscript set fixed by T652",
  [("best manuscript H1 d=15", f_det(15))], "best manuscript only; the others fell farther below 16", "E",
  [("results/t694/README.md", "P1"), ("results/t694/README.md", "H1 came closest with 15")])

R("F788", "BARS", "SPLIT", "undecided (ZL p .16 between .05 and .2; IT2a p .034 crosses)",
  "ZL 23 vs 19.1 expected, O/E 1.20, p .16; IT2a 27 vs 19.9, O/E 1.36, p .034; first-above-second 2.23 / 2.60",
  "crosses: p < .05; stops: gate passed and p > .2", "gate 20/20 both readings, zero margin (cut +36% vs plant +37%); T743 power 53.5% (ZL)",
  "516 same-page breaks", "ZL3b, IT2a", "P", "GC2a (T658 used three readings) could be the tie-breaker", "N", "all breaks in",
  [("T743 power .535 to .80", f_pow(0.535)), ("O/E 1.20 at p .16 to p .05", f_z(ND.inv_cdf(1 - 0.16), 1.645))],
  "T743's 53.5% power (results/t743/t743.md); and p .16 is z .99", "C",
  [("results/t705/t705.md", "1.20"), ("results/t705/t705.md", "20 of 20")])

R("F789", "BARS", "", "partial (D fits, but 10 of 12 traits kept; needs all 12)",
  "q 1: D -.049 to +.069; near-repeat .359 vs band .187-.311; halves .238 vs edge .2368; q 1 + p 1 overshoots -.254",
  "fits: median D in -.089..+.111 and all 12 traits; refuted: no arm below +.15", "q 0 equals T595 byte for byte; texts read back",
  "5 seeds per arm", "generated text", "N", "no manuscript reading", "P",
  "near-repeat misses on every seed and q 0 already spreads .274-.488; more seeds will not fix it", [], "n/a", "A",
  [("results/t706/report.md", "near-repeat"), ("results/t706/report.md", ".2368")])

R("F793", "OTHER", "", "rerun allowed at line and paragraph restarts by the written rule; logged undecided",
  "tolerance k* line 20, paragraph 5, page 2 (mix 20 / 10 / 2); mdl error Naibbe 5.6% A, 8.1% B; Timm floor 5.7%; re-spelled planted texts 15-66%",
  "rerun allowed only if the segmenter error is under the tolerance in both texts", "k=0 reproduces T472: 192 of 192 identical",
  "20 draws per k", "generated text (Naibbe, Timm)", "N", "the Voynich's own segmenter error is unmeasured", "N", "not a count question",
  [], "n/a", "R",
  [("results/t494/t494.md", "Verdict: undecided"), ("results/t494/t494.md", "| line | A | 5.6 | 5.7 | 20")])

R("F795", "GATE", "BARS", "mixed (1>2 gate fails by 2; 'even' fails at testable positions)",
  "1>2 pairs 23 of 711, O/E 2.23 (1.38-3.09); 2>3 1.35; middle 1.80; last 1.61",
  "front-loaded: 1>2 testable and its interval above the middle's; even: all testable intervals overlap", "gate target 14 vs cut 16 (ZL), 12 vs 14 (IT2a), 16 vs 18 (GC2a): margin -2 in all three",
  "711 / 717 / 746 first-to-second transitions", "ZL3b, IT2a, GC2a", "N", "all three fail by 2", "N", "all first lines in",
  [("ZL", f_gate(14, 10.2836, 2.65928)), ("IT2a", f_gate(12, 8.6053, 2.43268)), ("GC2a", f_gate(16, 11.7779, 2.8539))],
  "gate.md: (target - mean)/SD = 1.40 at 711 units; need 2.49 (cut plus 80% power)", "C",
  [("results/t707/gate.md", "| ZL3b | 1→2"), ("results/t707/README.md", "| 1→2, descriptive | 23 / 711")])

R("F796", "SPLIT", "", "mixed (rho says opener habit, seven-pair total says a small excess)",
  "rho ZL .079 (-.088 to .242), IT2a .171 (-.060 to .281); seven pairs mid-line 2,492 vs 2,413 p .016 (IT2a p .002)",
  "general glance: rho > .3 and p < .05; opener habit: rho includes 0 and total p > .2", "synthetic 20/20, shuffle 19/20, plant 1.37 20/20",
  "2,492 mid-line pairs", "ZL3b, IT2a", "N", "both readings agree on mixed", "N", "excess 3-5% vs 37% planted", [],
  "answered in substance: tiny excess, not a glance", "A",
  [("results/t708/t708.md", "seven-pair total 2492 against 2412.9"), ("results/t708/t708.md", "mixed")])

R("F798", "OTHER", "", "descriptive only (items 1 and 3 have no plant, so no gate)",
  "item 3 z 6.67 / 7.61 / 8.64 (hands 1-3); item 1 gain +.55 / +.18 / +.74, hand 2 below its T219 bar",
  "shared if every testable hand positive; untestable if < 2 hands pass", "pooled ZL reproduces T389",
  "three hands", "ZL3b, IT2a", "N", "same pages", "N", "hands fixed", [], "no plant exists; T718 (F873) built one", "A",
  [("results/t689/t689.md", "| 2/B | 10773 | 9546"), ("results/t689/t689.md", "| 3/A | -0.18")])

R("F799", "GATE", "OTHER", "untestable for item 2; item 7 has no plant",
  "item 2 plant hits 1, 0, 3 of 20 (hands 1-3); same-glyph z about -3 at half plant vs bar -4; MI half 20/20 (exploratory)",
  "16 of 20 per hand", "false positives 0 of 20; T389 reproduced to 1e-9",
  "hand 2 has 9,546 pairs, hand 1 8,970, hand 3 9,793", "ZL3b, IT2a", "N", "same pages", "N", "hands fixed",
  [("hand 3 d=3 at bar z 4", f_bar(3, 4)), ("hand 1 d=1 at bar z 4", f_bar(1, 4)), ("hand 2 d=0 at bar z 4", f_bar(0, 4))],
  "gate positive needs z <= -4, so mean z must reach -4.84; detection d gives the mean z (d=3: -3.03)", "C",
  [("results/t690/t690.md", "| 3 | 1100"), ("results/t690/t690.md", "same-glyph half: **untestable**")])

R("F801", "BARS", "SPLIT", "mixed (ZL not significant; GC2a significant but point above 1.5 with interval on 1)",
  "ZL OR 1.32, p .23, interval .66-2.56; GC2a OR 1.94, one-sided p .037, interval .89-4.40",
  "gap: both readings OR > 1 and p < .05; none: every interval includes 1 and point < 1.5", "both gates passed (plant OR 2); fixture mutations caught",
  "ZL 20/248 vs 28/536; GC2a 21/227 vs 20/528; 34 and 32 informative pages", "ZL3b, GC2a", "N", "IT2a marks no uncertain spaces", "N", "all tokens in",
  [("ZL p .23 to .05", f_z(ND.inv_cdf(1 - 0.23), 1.645)), ("GC2a interval to clear 1", f_z(math.log(1.94) / ((math.log(4.40) - math.log(0.89)) / 3.92), 1.96))],
  "p .23 is z .74; GC2a SE from log interval", "C",
  [("results/t711/README.md", "1.94"), ("results/t711/README.md", "20/248")])

R("F802", "BARS", "", "partial (arm b lifts A part way)",
  "arm b A median +.093 to +.189 (bar +.23); B -.119 to -.038 (bar +.13); shuffled places +.133 / -.039",
  "favored: A >= +.23 and B >= +.13 with all traits; refuted: both <= 0", "arm a equals T595 byte for byte",
  "5 seeds per section", "generated text", "N", "no manuscript reading", "P",
  "A tops out at +.189 and shuffled closes do as well; more seeds will not reach +.23", [], "n/a", "A",
  [("results/t710/report.md", "+.189"), ("results/t710/report.md", "shuffled")])

R("F804", "GATE", "OTHER", "untestable (item 6 gate fails in every hand; item 10 has no plant)",
  "item 6 half plant found 0-1 of 20, full plant 2-4 of 20; full-plant z0 2.3-2.8 vs bar 4; observed z0 hand 1 2.6, 2 4.9, 3 4.1",
  "16 of 20; item bar z0 4", "pooled ZL item 6 (+.0529) and item 10 (.7768) reproduce T389", "a hand holds a third of the pairs",
  "ZL3b, IT2a", "N", "same pages", "N", "hands fixed",
  [("full plant, d=3 at bar z0 4", f_bar(3, 4)), ("half plant (z0 halves, about 1.4)", ((4 + 0.8416) / 1.4) ** 2)],
  "gate positive needs z0 >= 4, so mean z0 must reach 4.84; full plant gives about 2.8 (d=2-4 of 20); half plant about half that", "C",
  [("results/t692/score_tables.md", "Item 6 (positive"), ("results/t692/score_tables.md", "| 1 | 1477 | 4531")])

R("F805", "GATE", "", "untestable (< 2 hands pass; only hand 1)",
  "hand 1 16 of 20 at +.23; hand 2 8 of 20, hand 3 12 of 20 at +.13; observed D +.474 / +.207 / +.310, intervals above 0",
  "16 of 20 per hand; shared if >= 2 testable hands", "calibration passed (3,000 draws)",
  "final lines 132 / 139 / 257", "ZL3b (IT2a hand 1 only, GC2a none)", "N", "IT2a and GC2a pass fewer hands", "N", "hands fixed",
  [("hand 2 d=8", f_det(8)), ("hand 3 d=12", f_det(12))], "gate detection d of 20", "C",
  [("results/t717/notes.md", "16 of 20"), ("results/t717/notes.md", "null SD")])

R("F806", "GATE", "", "untestable (A 1 of 20, B 5 of 20)",
  "planted half D found 1 of 20 (A), 5 of 20 (B); observed terciles +.026 A, +.165 B, intervals across 0",
  "16 of 20", "gate committed before values; null range added before",
  "used paragraphs A 135, B 361", "ZL3b, IT2a", "N", "same paragraphs", "N", "all paragraphs in",
  [("report's own estimate: ~8x", 8.0), ("B d=5", f_det(5))], "the report's own '8 times the book's paragraphs'; detection-based as check", "C",
  [("results/t716/report.md", "eight times"), ("results/t716/report.md", "5 of 20")])

R("F809", "CONTROL", "", "item 4 'one hand's' by rule only because gap half fails control in hands 2 and 3",
  "gap half z 2.65 (hand 2) and -1.59 (hand 3), 161 and 17 stem splits; break half z -1.8 to 0.1 in all three hands",
  "shared if every testable hand positive; both halves needed", "gate ZL 20/20 hands 1-3; gap control failed",
  "161 and 17 stem splits (hands 2, 3)", "ZL3b, IT2a", "N", "same pages", "N", "control miss is not power (a null shows z 2.65)",
  [], "n/a", "R",
  [("results/t691/t691.md", "control"), ("results/t691/t691.md", "2.65")])

R("F812", "GATE", "", "untestable (14-22% of lines are clean; every cell gate < 16)",
  "gate hits of 20 by cell: A main 1, A first 7, A final 6; B main 10, B first 2, B final 5; clean lines A 168 / 27, B 205 / 93",
  "16 of 20 per cell", "gate committed at 8d159758; calibration passed",
  "clean fraction 14.3-23.4% (results/t723/gate.md)", "ZL3b, IT2a, GC2a", "P",
  "clean lines need all three readings to agree; a two-reading rule would keep more lines", "N", "complement lines already described",
  [("B main d=10", f_det(10)), ("A first d=7", f_det(7)), ("B first d=2", f_det(2))], "gate detection d of 20 per cell", "C",
  [("results/t723/gate.md", "| B | Main | 1.615748"), ("results/t723/gate.md", "| B | First | 1.615748")])

R("F823", "BARS", "SPLIT", "mixed (intervals touch 1 and the bar by a hair)",
  "ZL 1.169 (.998-1.326), IT2a 1.172 (.986-1.351), GC2a 1.209 (1.001-1.406)",
  "unit habit: interval above 1 in all three; first-glyph habit: every interval includes 1 and point < 1.2", "gate 18, 19, 19 of 20 (passed)",
  "610 of 1,414 ZL lines kept (those with a same-glyph line-mate)", "ZL3b, IT2a, GC2a", "N", "all three used", "N", "all lines with a line-mate in",
  [("ZL to clear 1 (z 2.02 to 1.96 already)", f_z(0.169 / ((1.326 - 0.998) / 3.92), 1.96)), ("IT2a", f_z(0.172 / ((1.351 - 0.986) / 3.92), 1.96))],
  "SE from the interval; z of the point above 1", "K",
  [("results/t733/README.md", "1.169"), ("results/t733/README.md", "610")])

R("F824", "GATE", "", "untestable (only hand 2 and the herbal section pass)",
  "hand 1 planted 17 vs cut 18; hand 2 O/E 1.47 p .011; herbal 1.57 p .0001; Currier B 1.52; small groups 1-8 pairs",
  "16 of 20 per group; shared if every testable group exceeds expectation", "plan and gates committed at 3ea834d6",
  "452 pairs; herbal 394 on 78 pages; hand 2 103 on 14 pages; hand 1 314", "ZL3b (IT2a beside)", "N", "IT2a gap marks move 149 of the 452 units (F888)", "N", "all 452 in",
  [("hand 1: 17 vs 18", 1.1)], "knife-edge: planted 17 against a cut of 18 (about 6% more pairs)", "K",
  [("results/t736/notes.md", "17"), ("results/t736/notes.md", "hand 2")])

R("F828", "GATE", "", "untestable (every gate cell 0-13 of 20)",
  "registered comparison gate hits: first A 5 / B 2 (ZL), last A 0 / B 7 (ZL), IT2a first 2 / 5, last 2 / 12",
  "16 of 20 per cell", "gate committed at b02d5ed9", "segments: words before a gap A 407, B 176; after A 197, B 160",
  "ZL3b, IT2a", "N", "same pages", "N", "all gaps in",
  [("IT2a B last d=12", f_det(12)), ("ZL B last d=7", f_det(7)), ("ZL A last d=0", f_det(0))], "gate detection d of 20 per cell", "C",
  [("results/t738/README.md", "| Last | IT2a-B | -.176 | 12"), ("results/t738/README.md", "0 to 13 of 20")])

R("F838", "GATE", "", "untestable (13 of 20 at 1.3), observed ratio 4.37",
  "GC-marked gaps 278, ZL marks 261 (93.9% vs 21.5% expected, ratio 4.37, 4.10-4.70)",
  "16 of 20 at a plant of 1.3 times the exchange expectation", "gate and recovery committed before any share",
  "227 lines", "ZL3b, GC2a (IT2a beside)", "N", "all aligned lines in", "N", "lines where both readers mark a gap",
  [("d=13", f_det(13))], "gate detection d of 20; observed ratio is 3.4 times the plant", "K",
  [("results/t744/README.md", "13 of 20"), ("results/t744/README.md", "4.37")])

R("F839", "GATE", "", "untestable (4 and 5 of 20 at odds 1.5)",
  "B full final lines with a readable last word: 51 ZL, 64 IT2a; A gates 2 of 20; false alarms 0-2 of 20",
  "16 of 20", "plan and gates hashed before scoring", "51 / 64 lines", "ZL3b, IT2a", "N", "same lines", "N", "the book's own count of full final lines",
  [("ZL d=4", f_det(4)), ("IT2a d=5", f_det(5))], "gate detection d of 20", "C",
  [("results/t747/README.md", "51"), ("results/t747/README.md", "detected it in 4 of 20")])

R("F840", "GATE", "", "untestable (plant completes 0 of 20)",
  "47 restarts on 46 pages (44 on 42 in IT2a); observed equals expectation by construction (3 vs 3.0, 9 vs 9.0)",
  "16 of 20 per partner", "plan and gate committed before values", "47 / 44 restarts, one per page", "ZL3b, IT2a", "N", "same units", "N",
  "one unit per page: a same-page exchange cannot move it", [], "structural: a stratum wider than a page needs its own null and plan", "R",
  [("results/t730/t730.md", "47"), ("results/t730/t730.md", "0 of 20")])

R("F841", "GATE", "", "untestable (15 of 20, needs 16)",
  "IT2a joins 467 of 14,574 ZL gaps; Spearman +.889 vs exchange mean +.520, p .0001; GC2a +.878",
  "16 of 20 for a 2:1 plant", "plan and gate committed before scores", "46 glyph-class pairs; 2,069 matched lines", "ZL3b, IT2a (GC2a beside)", "N", "same lines", "N", "all matched lines in",
  [("d=15", f_det(15))], "gate detection d of 20; plant weaker than the real spread of rates", "K",
  [("results/t751/README.md", "15 of 20"), ("results/t751/README.md", ".889")])

R("F843", "GATE", "", "untestable (14 of 20 in both readings)",
  "1.3 raise found 14 of 20 in ZL and GC2a; 200 synthetic copies put 80% detection at a 1.45 raise",
  "16 of 20", "plan and gate committed before any ratio", "long final lines", "ZL3b, GC2a", "N", "both already used", "N", "all lines in",
  [("raise .45 vs .30", f_z(0.30, 0.45))], "the report's own 80% point: excess .45 against the planted .30, squared", "C",
  [("results/t750/README.md", "14 of 20"), ("results/t750/README.md", "1.45")])

R("F844", "OTHER", "", "undetermined (source files missing, not a score)",
  "9 of 261 shared marks documented before Claston (1998 files); earliest public ZL (1b, 2017) carries 258 of 258 matchable",
  "copied: >= 90% appear first in Claston's file and in no earlier ZL-line file; separate: >= 50% in an earlier edition", "edition list and offset gate frozen",
  "261 marks; 379 ZL commas", "ZL editions, Claston, 1998 interlinear", "N", "needs the unpublished original LZ files", "N", "all marks in",
  [], "n/a", "E",
  [("results/t748/README.md", "| 1998 interlinear union | 9/261"), ("results/t748/README.md", "never published")])

R("F845", "GATE", "", "untestable (length-strata gates 9 and 11 of 20)",
  "IT2a-lexicon variant gates 19 and 20: ZL odds 4.65 (3.69-6.01), GC2a 6.43 (5.19-8.16); length variants unscored (combined 8 and 11)",
  "16 of 20 on each variant; survives if both variants hold", "gates committed before odds", "85 and 126 informative strata",
  "ZL3b, GC2a (IT2a lexicon)", "N", "IT2a already used as lexicon", "N", "all gaps in",
  [("d=9", f_det(9)), ("d=11", f_det(11))], "gate detection d of 20", "C",
  [("results/t753/README.md", "| Length | 85 | 126 | 9 | 11"), ("results/t753/README.md", "4.65")])

R("F846", "GATE", "", "untestable (8 and 6 of 20)",
  "FG2a no cut at 67 of 118 doubted gaps (57%), CD2a 46 of 71 (65%), against about 1% at gaps neither doubts",
  "16 of 20 for odds 2", "alignment rate and gate committed before odds", "32 and 22 informative strata",
  "FG2a, CD2a, ZL3b, GC2a", "N", "FG2a (202 pages) and CD2a (131 pages) are the only older readings", "N", "all aligned lines in",
  [("FG2a d=8", f_det(8)), ("CD2a d=6", f_det(6))], "gate detection d of 20; observed crude odds far above the plant of 2", "C",
  [("results/t755/README.md", "| First Study Group (FG2a) | 8/20"), ("results/t755/README.md", "| FG2a | 67/118")])

R("F850", "BARS", "", "mixed (same-glyph half moves 1.7-1.8 paired SE, between 1 and 2)",
  "ZL MI z 67.8 to 53.6 (-0.77 SE); same-glyph z -6.77 to -4.23 (+1.78 SE); GC2a -1.26 and +1.74 SE; random joins move them half to two thirds as much",
  "writing: both halves <= 1 SE both readings; readers' choice: either half > 2 SE both readings", "gate 20, 20, 19, 20 of 20 passed",
  "whole text, paired page jackknife", "ZL3b, GC2a", "N", "IT2a marks no doubtful spaces", "N", "all pages in",
  [("same-glyph half 1.78 SE to 2 SE", f_z(1.78, 2.0))], "if the shift is real, z grows as sqrt(n); needs > 2 SE", "K",
  [("results/t754/README.md", "1.78"), ("results/t754/README.md", "20/20, 20/20, 19/20, 20/20")])

R("F854", "GATE", "", "untestable (6 and 2 of 20)",
  "1.37 tie in the nearest bin caught 6 (ZL) and 2 (IT2a) of 20; graded plant 8 and 7; observed bin 3-5 O/E 1.18 p .036; Spearman -.50",
  "16 of 20", "plan, script, fixture committed before the gate", "five distance bins", "ZL3b, IT2a", "N", "same lines", "N", "all line pairs in",
  [("d=6", f_det(6)), ("d=2", f_det(2))], "gate detection d of 20; five bins split the pairs thinly", "C",
  [("results/t761/README.md", "caught by the trend test in 6 of 20"), ("results/t761/README.md", "Spearman -0.50")])

R("F858", "GATE", "OTHER", "untestable as designed (pooled y, t, ch)",
  "planted odds 1.26 found 4 and 5 of 20; post hoc y odds 2.01, ch .19 with gates passing",
  "16 of 20", "plan, script, fixture committed before the gate", "ring and circle starts", "ZL3b, IT2a", "N", "same loci", "N",
  "design error: y and ch move opposite ways, so the pooled share barely differs",
  [("d=4", f_det(4)), ("d=5", f_det(5))], "gate detection; fix is a per-glyph rule, not units", "R",
  [("results/t766/README.md", "only 4 of 20 copies"), ("results/t766/README.md", "2.01")])

R("F859", "GATE", "SPLIT", "untestable in ZL; IT2a passes its gate and the second word carries",
  "ZL: seven pairs hold about 28 of 620 paragraphs, gates 15 (second word) and 10 (after gallows) of 20; second word O/E 1.31 p .0097; IT2a 1.29 p .022, gate 16",
  "16 of 20 per candidate; carries if p < .05 and O/E > 1", "plan and gate committed before totals", "about 620 paragraphs; 53 of 194 pages hold one",
  "ZL3b, IT2a", "P", "IT2a already passes for the second-word candidate", "N", "all paragraphs in",
  [("ZL second word d=15", f_det(15)), ("after gallows d=10", f_det(10))], "gate detection d of 20", "C",
  [("results/t767/README.md", "with 15 of 20"), ("results/t767/README.md", "1.31")])

R("F860", "BARS", "", "neither by the literal rule, logged undecided (interval holds 0 and the plant)",
  "offset minus index +.053 (-.009 to +.113); offset O/E 1.106, index 1.053; IT2a +.049",
  "glance: interval above 0; index: below 0; neither: includes 0 with the gate passed", "gate 19 of 20 (IT2a 17)",
  "7,989 ZL B words whose partners differ", "ZL3b, IT2a", "N", "IT2a agrees", "N", "all words in",
  [("to exclude 0 at +.053", f_se(0.0306, 0.027)), ("to exclude plant +.10", f_se(0.0306, 0.0129)), ("A cell d=10", f_det(10)), ("A cell d=6", f_det(6))],
  "SE = interval/3.92 = .0306; need 1.96 SE below +.053 or below the +.10 plant; A cells by gate", "K",
  [("results/t768/README.md", "| ZL3b B | 7989 | 1.106 | 1.053 | +0.053"), ("results/t768/README.md", "19 of 20")])

R("F867", "GATE", "", "untestable (3 and 0 of 20)",
  "line 2 opens on q 6.1% vs 17.6% later; class-matched O/E .37, p .046, rests on 34 later lines under p or f",
  "16 of 20 for a halved q share", "plan and script committed before ratios", "62 of 664 line-2 units can move",
  "ZL3b, IT2a", "N", "same lines", "N", "structural: only 62 units can move",
  [("d=3", f_det(3))], "gate detection d of 20; the limit is the 62 movable units", "R",
  [("results/t775/notes.md", "moves only 62 of 664"), ("results/t775/README.md", "3 of 20 planted")])

R("F869", "GATE", "", "untestable (at most 1 of 20)",
  "ending shares the two models predict differ by at most .21 points; SE of the share 1.6 to 2.6; none under .58 (about .29 needed)",
  "16 of 20 to tell the models apart", "rule amended before any first-line ending was read", "3,000-4,000 usable pairs",
  "ZL3b, IT2a", "N", "same lines", "N", "first lines only",
  [("SE 1.6 to .29", f_se(1.6, 0.29)), ("SE 2.6 to .29", f_se(2.6, 0.29))], "SE ratio squared (report's own numbers)", "C",
  [("results/t777/README.md", ".21"), ("results/t777/README.md", ".58")])

R("F873", "GATE", "", "untestable (item 1 cannot calibrate; IT2a gates fail)",
  "ZL item 3 shared by hands 1-3; item 1 no half plant calibrates within 10% in A or B; IT2a item 1 hands 2 and 3 detect 3 and 1 of 20; IT2a item 3 gates 19 (hand 2), 15 (hand 1), 14 (hand 3)",
  "16 of 20 per hand; calibration within 10%", "addendum 2 committed before any IT2a gate", "three hands", "ZL3b, IT2a", "N", "same pages", "N", "hands fixed",
  [("hand 1 d=15", f_det(15)), ("hand 3 d=14", f_det(14))], "gate detection (item 3, IT2a); item 1 is a calibration failure, not units", "R",
  [("results/t718/REPORT.md", "| ZL3b | untestable (no calibrated plant"), ("results/t718/REPORT.md", "| IT2a | untestable (no plant for hand 1")])

R("F874", "BARS", "GATE", "undecided (ZL p .043 vs bar .0125; IT2a gate fails)",
  "ZL +.028 over matched pairs, p .043; IT2a +.033, p .025 but gate called 4 of 20 random pair sets (limit 2); after audit +.023 p .088; without arum +.015 p .20",
  "supported: ZL p <= .0125 and IT2a p <= .05; refuted: gate passed and neither", "ZL gate passed (3% of a page's words); IT2a false calls 4 of 20",
  "14 scored pairs in 9 genus groups (of 18 pairs in 10 groups)", "ZL3b, IT2a", "N", "same pages", "N", "four candidate pairs too close in page order",
  [("p .043 to .0125", f_z(ND.inv_cdf(1 - 0.043), ND.inv_cdf(1 - 0.0125))), ("corrected p .088 to .0125", f_z(ND.inv_cdf(1 - 0.088), ND.inv_cdf(1 - 0.0125)))],
  "p to z; pairs scale z as sqrt(n)", "C",
  [("results/t782/README.md", ".043"), ("results/t782/README.md", "4 of 20")])

R("F893", "GATE", "", "untestable (all four gates fail)",
  "local plant ZL 15 of 20, IT2a 5 of 20; book-wide plant 5 and 8 of 20; observed excess ZL +26.0 same quire, other quire -3.8",
  "16 of 20 per gate in both readings", "plan hashed; gates committed before class counts", "T790's B cell: 59 pages, 9,425 slots (ZL)",
  "ZL3b, IT2a", "N", "IT2a fails worse", "N", "75% of null recurrences already fall in the same-quire class: structural",
  [("ZL local d=15", f_det(15)), ("IT2a local d=5", f_det(5)), ("book-wide d=5", f_det(5)), ("book-wide d=8", f_det(8))],
  "gate detection d of 20; the limit is the class structure, not slots", "R",
  [("results/t799/REPORT.md", "15 of 20"), ("results/t799/REPORT.md", "75%")])

R("F894", "SPLIT", "BARS", "undecided (B fires in both readings, A does not)",
  "B +7.5 points ZL, +7.4 IT2a, p .0002; A ZL +0.3 p .37, IT2a +1.5 p .061; matched to word count B +3.2 (SE 2.8) and +3.7 (2.7)",
  "supported: A and B p <= .05 in both; refuted: B p > .05 in both", "gate from chance rates passed; false rate 6.5-7.5% at nominal 5%",
  "414 B paragraphs; 331 last lines long enough for B", "ZL3b, IT2a", "P", "GC2a would add a third reading of the same paragraphs", "N", "all paragraphs in",
  [("matched +3.2 from SE 2.8 to 1.63", f_se(2.8, 1.63))], "SE needed to separate +3.2 from 0", "C",
  [("results/t800/README.md", "+7.5"), ("results/t800/README.md", "+3.2")])


DEC = {
    "F784": (13.5, "second-best hand at d=3 (critical value 1.645 assumed)"),
    "F795": (3.2, "same at all three readings"),
    "F799": (3.7, "two hands must pass; best two are hands 3 and 1"),
    "F804": (10.4, "gate is the half plant"),
    "F805": (1.7, "hand 3 is the second hand needed"),
    "F806": (8.0, "T716's own estimate"),
    "F812": (2.3, "B continuing-line last word only; other cells 3.8 to over 150"),
    "F824": (1.1, "hand 1 is the second group needed"),
    "F828": (1.7, "best cell (IT2a B last word); other cells 3.8 to over 150"),
    "F838": (1.5, "at a plant of 1.3; observed ratio is 4.37"),
    "F839": (8.5, "ZL B decides"),
    "F841": (1.2, "knife-edge: 15 of 20"),
    "F843": (2.2, "T750's own 80% point"),
    "F845": (2.7, "both length variants must pass; worse one is d=9"),
    "F846": (4.7, "both older readings must pass; worse is d=6"),
    "F854": (28.6, "both readings must pass; IT2a is d=2"),
    "F858": (8.5, "ZL decides; the fix is a per-glyph rule"),
    "F859": (2.3, "both candidates must pass in ZL; second word alone 1.2"),
    "F869": (30.4, "best case SE 1.6 to .29"),
    "F873": (1.2, "item 3 in IT2a needs hand 1 as the second hand; item 1 is a calibration failure"),
    "F893": (6.1, "all four gates must pass; local plant ZL is 1.2 but the class structure caps it"),
}


def read_lines(path):
    with open(path, encoding="utf-8", errors="replace") as f:
        return f.read().split("\n")


def find_line(path, needle):
    for i, ln in enumerate(read_lines(path), 1):
        if needle in ln:
            return i
    return None


def csv_line(path, key):
    with open(path, encoding="utf-8") as f:
        for i, ln in enumerate(f, 1):
            if ln.startswith(key + ","):
                return i
    return None


def write_readme(rows):
    from collections import Counter
    n = len(rows)
    prim = Counter(r["cause"] for r in rows)
    anyc = Counter()
    for r in rows:
        for c in {r["cause"], r["cause2"]} - {""}:
            anyc[c] += 1
    cls = Counter(r["rerun_class"] for r in rows)
    rd = Counter(r["other_reading"] for r in rows)
    mu = Counter(r["more_units"] for r in rows)
    names = {"GATE": "Gate failed (untestable)", "BARS": "Score between the bars, or a hair short of one",
             "SPLIT": "Tests, readings or sections split", "CONTROL": "Control failed", "OTHER": "Other"}
    cnames = {"A": "A  answered in substance; the bar or the rule is the obstacle, no rerun",
              "K": "K  knife-edge (<= 1.5x units), no spare units in the book; needs a re-gate or a new null",
              "R": "R  redesign on the existing files (different plant, stratum, null or rule)",
              "C": "C  needs more units than the book holds (>= 1.5x)",
              "D": "D  generated text: more seeds or a finer grid is cheap",
              "E": "E  needs outside data or a new measurement"}
    ids = lambda f: ", ".join(r["finding"] for r in rows if f(r))
    g = [r for r in rows if r["cause"] == "GATE"]
    gm = [r for r in g if r["factor_min"]]
    def best(r):
        return float(r["factor_min"])
    gbins = Counter()
    for r in g:
        if not r["decisive_factor"]:
            gbins["no unit estimate (structural)"] += 1
        elif float(r["decisive_factor"]) <= 1.5:
            gbins["<= 1.5x"] += 1
        elif float(r["decisive_factor"]) <= 3:
            gbins["1.5x to 3x"] += 1
        elif float(r["decisive_factor"]) <= 10:
            gbins["3x to 10x"] += 1
        else:
            gbins["> 10x"] += 1
    L = []
    L.append("# T804 · Why are the undecided findings since F705 undecided?\n")
    L.append("Records audit. Nothing was rerun. `findings.csv` and `tasks.csv` were read, not edited. "
             "Rows: [items.csv](items.csv). Plan: [plan.md](plan.md). Script: `scripts/t804_audit.py`.\n")
    L.append(f"{n} findings from F705 on carry the verdict `undecided` (of 190 in that range). "
             f"{prim['GATE']} are undecided because a power gate failed. "
             f"{prim['BARS']} sit between the bars, {prim['SPLIT']} split between tests or readings, "
             f"{prim['CONTROL']} lost a control and {prim['OTHER']} have another cause.\n")
    L.append("## Counts\n")
    L.append("| Cause | Primary | Primary or secondary |\n|---|---:|---:|")
    for k in ["GATE", "BARS", "SPLIT", "CONTROL", "OTHER"]:
        L.append(f"| {names[k]} | {prim[k]} | {anyc[k]} |")
    L.append(f"| Total | {n} | |\n")
    L.append("| Could it be decided by | Yes | Partly | No |\n|---|---:|---:|---:|")
    L.append(f"| Another available reading | {rd['Y']} | {rd['P']} | {rd['N']} |")
    L.append(f"| More units in the existing files | {mu['Y']} | {mu['P']} | {mu['N']} |\n")
    L.append("Every manuscript rule already takes all pages, lines or paragraphs its filter leaves. "
             "More units in the existing files help only for generated text (more seeds or cells). "
             "A second reading adds no units, since ZL3b, IT2a and GC2a cover the same 225-226 pages; "
             "VT0e is Takahashi again and RF1b is built from GC and ZL (F520). "
             "FG2a (202 pages) and CD2a (131) are older partial readings, used only in F846.\n")
    L.append("| Rerun class | Items |\n|---|---:|")
    for k in "AKRCDE":
        L.append(f"| {cnames[k]} | {cls[k]} |")
    L.append("")
    for k in "AKRCDE":
        L.append(f"- **{k}** ({cls[k]}): " + ids(lambda r, k=k: r["rerun_class"] == k))
    L.append("")
    L.append("## Gate failures: how far from 16 of 20\n")
    L.append("| Units needed for the rule to give a call, at the gate's own plant | Items |\n|---|---:|")
    for k in ["<= 1.5x", "1.5x to 3x", "3x to 10x", "> 10x", "no unit estimate (structural)"]:
        L.append(f"| {k} | {gbins[k]} |")
    L.append("")
    L.append("The factor is the one that lets the rule give a call (the second hand, the worse reading, every gate it requires); "
             "per item in the `decisive_factor` and `decisive_note` columns. The book has no spare units for any manuscript item, "
             "so a factor above 1.0 means the question cannot be decided from the files at hand.\n")
    L.append("## Patterns worth knowing\n")
    L.append("- **The plant was smaller than the effect seen.** F838 (plant 1.3, seen 4.37), F846 (plant 2, seen about 57-65% "
             "against 1%), F841 (plant 2:1, seen rho .889 against .520) failed the gate "
             "while the observed effect is far above the plant. A gate sized to the observed effect passes, but it would be chosen after the values were seen, "
             "so it is exploratory.\n")
    L.append("- **A registered bar the data could not reach.** F804 and F784 (half plant gated at a bar near the pooled value), F858 (pooled glyphs "
             "that move in opposite directions) and F709 (p floor .0505 in IT2a) were unreachable by design; the findings say so in their caveats.\n")
    L.append("- **Structure, not unit count.** F840 (one unit per page), F867 (62 of 664 units can move), F893 (75% of null recurrences already in the "
             "same-quire class) and F873 (no plant calibrates) need a different null or plant, so a unit estimate does not apply.\n")
    L.append("- **Logged verdict differs from the rule's literal output.** F709 (rule: refuted), F793 (rule: rerun allowed at line and "
             "paragraph restarts) and F860 (rule: neither). All three are listed under OTHER or BARS with both shown in the `rule_output` column.\n")
    L.append("- **One-sided bands.** F734 and F738 gaps (+20.8, +9.2 points) lie on the side the rule had no band for; the answer is clear "
             "(openings and line ends are the steady part) and no rerun is needed.\n")
    L.append("- **No plant exists** for items 1, 3, 7 and 10 (F798, F799, F804); T718 (F873) built one for items 1 and 3 and item 1 still could not calibrate.\n")
    L.append("## Unit estimate\n")
    L.append("Rough guide for choosing reruns, not a claim. Detection d of 20 is turned into power p = (d + .5)/21. "
             "Effect size in standard errors at the plant is z = Phi^-1(p) + 1.645 (one-sided p < .05). "
             "z grows as the square root of the units, so reaching 80% power needs (2.487 / z)^2 times the units. "
             "Where a result file gives a better number it is used instead: the gate's own (target - mean)/SD (F795), "
             "T716's own 'eight times' (F806), the 80% point of T750's 200 synthetic copies (F843), "
             "an SE ratio (F717, F758, F860, F869, F894), a p-value to z (F706, F742, F766, F788, F801, F874) "
             "or T743's measured power (F788). "
             "Check on F806: the formula gives 6.1x for B (d = 5) against the report's 8x. "
             "Check on F843: the formula gives 1.4x for d = 14, the report's 80% point implies 2.2x, so the formula tends to run low. "
             "Where d is 0 or 1 the formula gives no usable number (power at the false-positive floor) and the table says so. "
             "A factor under 1.0 means the point is already at the edge.\n")
    L.append("## Per item\n")
    L.append("Full columns in [items.csv](items.csv). Refs are `file:line` (findings.csv and tasks.csv rows, then result-file lines).\n")
    L.append("| Finding | Cause | Deciding numbers | Gate | Units | Another reading | More units | Unit factor | Class | Refs |")
    L.append("|---|---|---|---|---|---|---|---|---|---|")
    esc = lambda t: t.replace("|", "/")
    for r in rows:
        c = r["cause"] + ("+" + r["cause2"] if r["cause2"] else "")
        L.append("| " + " | ".join([
            f"{r['finding']} ({r['task']})", c, esc(r["deciding_numbers"]), esc(r["gate"]), esc(r["units"]),
            r["other_reading"] + ": " + esc(r["other_reading_note"]), r["more_units"] + ": " + esc(r["more_units_note"]),
            esc(r["units_needed_factor"]), r["rerun_class"], r["refs"].replace(" | ", "; ")]) + " |")
    L.append("")
    L.append("## Limits\n")
    L.append("- Cause classes were assigned by reading the finding row, the task rule and the result file. Where two apply the "
             "first listed is the one that blocked the call. Items with two causes are counted twice in the right-hand column only.\n")
    L.append("- Unit factors assume the effect keeps its size as units grow. They say nothing about whether the effect is real.\n")
    L.append("- Not rerun: no score, gate or solver. Deciding numbers are copied from the findings and result files cited.\n")
    with open(os.path.join(OUT, "README.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("README written")


def main():
    findings = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "findings.csv"), encoding="utf-8"))}
    tasks = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "tasks.csv"), encoding="utf-8"))}
    want = sorted(k for k, v in findings.items() if int(k[1:]) >= 705 and v["verdict"] == "undecided")
    have = sorted(r["fid"] for r in ROWS)
    assert want == have, (set(want) ^ set(have))
    out = []
    missing = []
    for r in sorted(ROWS, key=lambda r: r["fid"]):
        fd = findings[r["fid"]]
        tk = tasks[fd["task_id"]]
        refs = [f"findings.csv:{csv_line(os.path.join(ROOT, 'findings.csv'), r['fid'])}",
                f"tasks.csv:{csv_line(os.path.join(ROOT, 'tasks.csv'), fd['task_id'])}"]
        for path, needle in r["anchors"]:
            ln = find_line(os.path.join(ROOT, path), needle)
            if ln is None:
                missing.append((r["fid"], path, needle))
            else:
                refs.append(f"{path}:{ln}")
        calcs = "; ".join(f"{lab} {fmt(v)}" for lab, v in r["calcs"])
        nums = [v if v is not None else float("inf") for _, v in r["calcs"]]
        fmin = f"{min(nums):.1f}" if nums and min(nums) != float("inf") else ""
        fmax = (f"{max(nums):.1f}" if max(nums) != float("inf") else "inf") if nums else ""
        out.append(dict(
            finding=r["fid"], task=fd["task_id"], title=tk["title"], cause=r["cause"], cause2=r["cause2"],
            rule_output=r["rule_out"], deciding_numbers=r["numbers"], bars=r["bars"], gate=r["gate"],
            units=r["units"], readings_used=r["readings"], other_reading=r["rd"], other_reading_note=r["rd_note"],
            more_units=r["mu"], more_units_note=r["mu_note"], units_needed_factor=calcs or "n/a",
            factor_min=fmin, factor_max=fmax,
            decisive_factor=(f"{DEC[r['fid']][0]:.1f}" if r["fid"] in DEC else ""),
            decisive_note=(DEC[r["fid"]][1] if r["fid"] in DEC else ""), estimate_basis=r["basis"], rerun_class=r["klass"], refs=" | ".join(refs)))
    if missing:
        for m in missing:
            print("MISSING ANCHOR", m)
        sys.exit(1)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "items.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    print(len(out), "rows written")
    write_readme(out)


main()
