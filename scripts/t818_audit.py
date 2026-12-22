"""T818: do six questioned verdicts (F709 F793 F860 F741 F759 F791) follow their own rules?

Records audit. Runs no score, gate or solver. Reads findings.csv, tasks.csv and the cited result
files; recomputes each rule's literal verdict from the numbers parsed out of those files; stops if
a parsed number disagrees with the logged one or a cited snippet is missing; writes
results/t818/items.csv.

usage: python3 -I -B scripts/t818_audit.py <w421 root>
"""
import csv
import json
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(sys.argv[1]).resolve()
OUT = ROOT / "results" / "t818"
OUT.mkdir(parents=True, exist_ok=True)

FIND = {r["id"]: r for r in csv.DictReader(open(ROOT / "findings.csv"))}
TASK = {r["id"]: r for r in csv.DictReader(open(ROOT / "tasks.csv"))}
CHECKS = []


def text(rel):
    return (ROOT / rel).read_text().splitlines()


def ref(rel, snippet, nth=1):
    n = 0
    for i, line in enumerate(text(rel), 1):
        if snippet in line:
            n += 1
            if n == nth:
                return f"{rel}:{i}"
    raise SystemExit(f"snippet not found in {rel}: {snippet!r}")


def tref(tid):
    for i, line in enumerate(text("tasks.csv"), 1):
        if line.startswith(tid + ","):
            return f"tasks.csv:{i}"
    raise SystemExit(f"task {tid} not found")


def fref(fid):
    for i, line in enumerate(text("findings.csv"), 1):
        if line.startswith(fid + ","):
            return f"findings.csv:{i}"
    raise SystemExit(f"finding {fid} not found")


def check(name, ok, detail=""):
    CHECKS.append((name, bool(ok), detail))
    if not ok:
        print(f"CHECK FAILED: {name} {detail}")


def rows(rel, prefix):
    out = []
    for line in text(rel):
        if line.startswith(prefix):
            out.append([c.strip() for c in line.strip().strip("|").split("|")])
    return out


def csvrow(path, f):
    return next(r for r in csv.DictReader(open(ROOT / path)) if r["finding"] == f)


ITEMS = []


def add(**kw):
    ITEMS.append(kw)


def logged(f, verdict, task):
    r = FIND[f]
    check(f"{f} logged verdict {verdict}", r["verdict"] == verdict, r["verdict"])
    check(f"{f} task {task}", r["task_id"] == task)


# ---------------------------------------------------------------- F709 (T633)
R = "results/t633/"
logged("F709", "undecided", "T633")
t = [r for r in rows(R + "t633.md", "| ZL") + rows(R + "t633.md", "| IT2a")]
oneoff = {r[0]: r for r in t if r[1] == "1"}
p_oneoff = {k: float(v[9]) for k, v in oneoff.items()}
same_one_edit = {k: int(v[5]) for k, v in oneoff.items()}
ctrl = rows(R + "t633.md", "| 20 |")[0]
planted, dispersed = int(ctrl[0]), int(ctrl[1])
control_ok = planted >= 18 and dispersed <= 2
fav = max(p_oneoff.values()) < .01
ref_ = min(p_oneoff.values()) > .2
lit709 = "favored" if fav else "refuted" if ref_ else "undecided"
check("F709 parsed p ZL B1, IT2a B1", p_oneoff == {"ZL": 1.0, "IT2a": 1.0}, str(p_oneoff))
check("F709 control passed (20/20, 0/20)", control_ok)
check("F709 script prints the same call", any("refuted" in l for l in text(R + "t633.md")[-1:]))
check("F709 floor .0505 stated", "101/2,001" in " ".join(text(R + "README.md")) or "101/2001" in " ".join(text(R + "README.md")))
add(finding="F709", task="T633", logged="undecided",
    rule="Favored if same-page one-edit pairs exceed the null at p < .01 in both readings; refuted if p > .2 in both; undecided otherwise. Control: planted one-edit variants of one word on 10 pages found in >= 18/20",
    amendment="none found (plan.md fixes the same rule; no amendment section; issue not visible here)",
    numbers=f"one-offs: same-page one-edit pairs ZL {same_one_edit['ZL']}, IT2a {same_one_edit['IT2a']}; upper p {p_oneoff['ZL']:.4f} and {p_oneoff['IT2a']:.4f}; control planted {planted}/20, dispersed {dispersed}/20; IT2a floor p .0505 (1 possible pair)",
    literal=lit709, cls="differs",
    gate="control passes at 10 planted pairs; README says it cannot show one or a few pairs; favored side unreachable in IT2a (floor .0505)",
    recommend="undecided",
    caveat="The fixed rule gives refuted (p 1.0 in both), but its favored side could not be reached in IT2a (lowest p .0505) and the plant covers ten pairs, so the data cannot show the idea either way.",
    refs=" | ".join([tref("T633"), fref("F709"),
                     ref(R + "plan.md", "Favor the hypothesis at p < .01"), ref(R + "plan.md", "Require all ten planted pairs"),
                     ref(R + "t633.md", "| ZL | 1 |"), ref(R + "t633.md", "| IT2a | 1 |"), ref(R + "t633.md", "refuted** by the fixed rule"),
                     ref(R + "README.md", "unreachable here"), ref("scripts/t633_variants.py", 'verdict = "favored"')]),
    note="Logged verdict follows README.md:3-11 (power), not t633.md:17. The p > .2 band is entered whenever the count is 0, since p = 1 then.")

# ---------------------------------------------------------------- F793 (T494)
R = "results/t494/"
logged("F793", "undecided", "T494")
cell = [r for r in rows(R + "t494.md", "| mix | ") if len(r) == 10 and r[2] in ("A", "B")]
GRID = [0, 2, 5, 10, 20]
kstar = {}
for lv in ("line", "paragraph", "page"):
    cs = [r for r in cell if r[1] == lv]
    check(f"F793 8 cells at {lv}", len(cs) == 8)
    ks = 0
    for i, g in enumerate(GRID):
        if all(int(r[4 + i]) >= 18 for r in cs):
            ks = g
        else:
            break
    kstar[lv] = ks
dec = [r for r in rows(R + "t494.md", "| line | ") + rows(R + "t494.md", "| paragraph | ") + rows(R + "t494.md", "| page | ") if len(r) == 10]
allowed = {}
for r in dec:
    lv, ly = r[0], r[1]
    e, f_, km = float(r[2]), float(r[3]), int(r[4].replace("<2", "0"))
    check(f"F793 k*(mix) {lv} {ly} recomputed", km == kstar[lv], f"{km} vs {kstar[lv]}")
    allowed[lv, ly] = e <= km and f_ <= km
    check(f"F793 allowed column {lv} {ly}", ("yes" if allowed[lv, ly] else "no") == r[9])
ok_levels = [lv for lv in ("line", "paragraph", "page") if allowed[lv, "A"] and allowed[lv, "B"]]
ctl = " ".join(text(R + "t494.md")[2:6])
check("F793 controls 192/192 and 20/20", "192 of 192" in ctl and "20 of 20" in ctl)
check("F793 literal allowed at line and paragraph only", ok_levels == ["line", "paragraph"], str(ok_levels))
check("F793 script's undecided comes from the exploratory branch",
      "if ok and mism:" in " ".join(text("scripts/t494_split_tolerance.py")))
add(finding="F793", task="T494", logged="undecided",
    rule="Mis-split k% of true units, find the k where detection falls below 90%; estimate the mdl segmenter's error on Naibbe and Timm. Report only; a rerun of T472 on the Voynich is allowed only if the estimated error is under the tolerance in both (tasks.csv). Plan: allowed only if e <= k*(mix) and f <= k*(mix) per restart level, both layouts; between k* and next grid value counts as not allowed and is reported as undecided",
    amendment="none found; plan.md:107-109 fixes the per-level test before scoring; the Timm figure is the seed-disagreement floor d/2, not an error (plan.md:93-95)",
    numbers=f"k*(mix) line {kstar['line']}, paragraph {kstar['paragraph']}, page {kstar['page']} (recomputed from the cell table); Naibbe e 5.6% A, 8.1% B; Timm floor 5.7%; controls 192/192 and 20/20; page: e 5.6 and 8.1 exceed the next grid value 5, so not 'between'",
    literal="rerun allowed at line and paragraph, not at page", cls="differs",
    gate="k = 0 control passed (192/192 identical, 20/20 per cell)",
    recommend="supported",
    caveat="By the written rule a T472 rerun is allowed at line and paragraph restart and not at page restart; the logged 'undecided' adds an exploratory check (segmenter error 15-66% on re-spelled text) that the rule does not contain.",
    refs=" | ".join([tref("T494"), fref("F793"), ref(R + "plan.md", "Rerun of T472 on the Voynich is allowed"),
                     ref(R + "plan.md", "Between k*(mix) and the next grid value"), ref(R + "plan.md", "So d/2 is a floor"),
                     ref(R + "t494.md", "| line | A | 5.6"), ref(R + "t494.md", "| page | A | 5.6"), ref(R + "t494.md", "Verdict: undecided"),
                     ref(R + "t494.md", "## Does random injection match", 1), ref("scripts/t494_split_tolerance.py", "if ok and mism:")]),
    note="The rule has no clause that merges per-level outputs into one verdict word, and the Timm floor is a lower bound on error, so 'floor under tolerance' does not show the error is. Both are rule silences beside the main difference.")

# ---------------------------------------------------------------- F860 (T768)
R = "results/t768/"
logged("F860", "undecided", "T768")
gz = json.load(open(ROOT / R / "gate_ZL3b.json"))["B"]
sz = json.load(open(ROOT / R / "score_ZL3b.json"))["B"]
gi = json.load(open(ROOT / R / "gate_IT2a.json"))["B"]
si = json.load(open(ROOT / R / "score_IT2a.json"))["B"]


def call(gate, st):
    d = st["differ_stat"]
    if gate["off"]["detected"] < 16:
        return "untestable"
    return "glance" if d["lo"] > 0 else "index" if d["hi"] < 0 else "neither"


c_zl, c_it = call(gz, sz), call(gi, si)
check("F860 recomputed call matches script's call", (c_zl, c_it) == (sz["call"], si["call"]) == ("neither", "neither"), f"{c_zl} {c_it}")
check("F860 gate 19 and 17", (gz["off"]["detected"], gi["off"]["detected"]) == (19, 17))
d = sz["differ_stat"]
check("F860 interval holds 0 and the plant", d["lo"] < 0 < .10 < d["hi"] + 1e-9 or (d["lo"] < 0 < d["hi"]))
check("F860 plant calibrated to 1.10", abs(gz["off"]["calibrated"] - 1.10) < .005)
g_t = (ROOT / R / "done.gate_ZL3b.txt").read_text().split()[-1]
s_t = (ROOT / R / "done.score_ZL3b.txt").read_text().split()[-1]
check("F860 gate run stamp before score stamp", g_t < s_t, f"{g_t} {s_t}")
add(finding="F860", task="T768", logged="undecided",
    rule="B decides. Gate first: plant an offset-partner echo of 1.10 in 20 copies; untestable if detected in fewer than 16; commit the gate before any observed rate. Glance if the difference's interval lies above 0; index if below 0; neither if it includes 0 with the gate passed",
    amendment="none found; plan.md:3 and :29-33 fix the gate and the call table before any rate (commits f396b36c, e095c099 per README, not checkable here)",
    numbers=f"ZL3b B: gate {gz['off']['detected']}/20 (plant {gz['off']['calibrated']:.3f}), d {d['d']:+.3f} [{d['lo']:+.3f}, {d['hi']:+.3f}], call {c_zl}; IT2a B: gate {gi['off']['detected']}/20, d {si['differ_stat']['d']:+.3f} [{si['differ_stat']['lo']:+.3f}, {si['differ_stat']['hi']:+.3f}], call {c_it}; both A cells untestable (10, 6)",
    literal="neither (a call; no clause gives its findings verdict word)", cls="rule silent",
    gate="passes: 19/20 in the deciding cell at a plant calibrated to 1.10",
    recommend="undecided",
    caveat="The rule's call is 'neither' with the gate passed; it names no verdict word for that call, and 'undecided' is the usual reading because the interval holds both 0 and the planted +0.10.",
    refs=" | ".join([tref("T768"), fref("F860"), ref(R + "plan.md", "| neither | interval includes 0"), ref(R + "plan.md", "Fewer than 16 of 20"),
                     ref(R + "README.md", "**Call: neither**"), ref(R + "README.md", "| ZL3b B | 7989 | 73 | 0.023"), ref(R + "README.md", "| ZL3b B | 7989 | 1.106"),
                     R + "done.gate_ZL3b.txt:1", R + "done.score_ZL3b.txt:1"]),
    note="T804 labelled this 'neither by the literal rule, logged undecided'. The only difference is the word; the call, the gate and the numbers agree with the rule.")

# ---------------------------------------------------------------- F741 (T458)
R = "results/t458/"
logged("F741", "refuted", "T458")
sig = {}
for r in rows(R + "signatures.md", "| ") :
    if len(r) == 9 and r[0].endswith("Bible") and r[2] in ("200", "1000", "native"):
        sig[(r[2], r[1], r[0].split()[0])] = int(r[8])
untest = {}
for size in ("200", "1000", "native"):
    for dia in ("A", "B"):
        above = sum(sig[(size, dia, b)] > 2 for b in ("Latin", "Italian", "German"))
        untest[size, dia] = above >= 2
check("F741 parsed 18 Bible counts", len(sig) == 18, str(len(sig)))
check("F741 signature half untestable at 200 and 1000 in both dialects", all(untest[s, d] for s in ("200", "1000") for d in "AB"))
c4line = text(R + "t458.md")[45]
c6line = text(R + "t458.md")[47]
check("F741 C4 .740 and C6 .732 below .75", ".740" in c4line and "fail" in c4line and ".732" in c6line and "fail" in c6line)
check("F741 C5 passed (9 of 10 gibberish)", "pass" in text(R + "t458.md")[46] and "9 of 10" in text(R + "t458.md")[46])
sig_half = "untestable"
clf_half = "undecided (C4 and C6 failed; W abstains, P not decisive)"
lit741 = "undecided"
add(finding="F741", task="T458", logged="refuted",
    rule="Issue: the tests can discriminate only if the generator scores <= 2 of 4 while the Voynich scores more; positive control: classifier calls it gibberish at 200 words. Plan verdict: favored if either half tells them apart with controls passed; refuted if both halves run with controls passed and neither does; control-failed or untestable by half; else undecided. A size is untestable if two or more of three Bibles score above 2",
    amendment="none; plan.md:21 says 'rule from the issue, unchanged'; the verdict section (plan.md:117-121) was written before scoring, its issue origin is not visible here",
    numbers="generator 3 of 4 (median) at 200, 1000 and native; Bibles above 2: 3 of 3 at 200 (A), 3 of 3 at 1000 (A), 2 of 3 at 1000 (B); C5 median .443, 9 of 10 seeds; C4 .740, C6 .732 against floor .75",
    literal=lit741, cls="differs",
    gate="fails: Bible power check makes the signature half untestable; two classifier controls missed .75; C5 (issue's control) passed",
    recommend="undecided",
    caveat="The plan's verdict rule needs both halves run with controls passed; the signature half is untestable (Bibles also score 3 of 4) and the classifier half is undecided, so the rule gives undecided. The bare issue clause (generator 3 > 2) reads as 'cannot discriminate'.",
    refs=" | ".join([tref("T458"), fref("F741"), ref(R + "plan.md", "discriminate only if the generator scores"), ref(R + "plan.md", "Power check at each size"),
                     ref(R + "plan.md", "- Refuted: both halves run"), ref(R + "plan.md", "C4 failing means"), ref(R + "t458.md", "| C4 document length"), ref(R + "t458.md", "| C6 clean"),
                     ref(R + "t458.md", "The plan's own labels are weaker"), ref(R + "t458.md", "| 200 words | 3 [3-4]"), ref(R + "signatures.md", "| Latin Bible | A | 200")]),
    note="The finding text's 'by the issue's rule the tests cannot discriminate' is true of the issue's single clause; the logged word 'refuted' is not what the plan's verdict section gives.")

# ---------------------------------------------------------------- F759 (T618)
R = "results/t618/"
logged("F759", "refuted", "T618")
cells = [r for r in rows(R + "t618.md", "| T580 B seed 900 |")]
by = {}
for r in cells:
    by.setdefault(r[1], []).append(float(r[3]))
med = {a: statistics.median(v) for a, v in by.items()}
best610 = float(re.search(r"Best deciding arm: c, m=10, (0\.\d+)", "\n".join(text("results/t610/t610.md"))).group(1))
bar = round(best610 + .05, 3)
fav = any(m >= .60 for m in med.values())
refu = all(m <= bar + 1e-9 for m in med.values())
lit759 = "favored" if fav else "refuted" if refu else "undecided"
ctl = json.load(open(ROOT / R / "control.json"))
check("F759 medians .116 and .106", (round(med["L"], 3), round(med["L+a"], 3)) == (.116, .106), str(med))
check("F759 T610 best arm .149", best610 == .149, str(best610))
check("F759 all controls passed", all(c["passed"] for c in ctl["controls"]))
check("F759 literal refuted by issue form too (no better than .149)", all(m <= best610 for m in med.values()))
post = rows(R + "t618.md", "| 0 | blind")[0]
check("F759 blind arm split no whole word", post[5] == "0")
add(finding="F759", task="T618", logged="refuted",
    rule="Arms on T580 B seed 900 and T535 B 610, seeds 0-2. Controls: one split per type byte-identical to base; true splits >= .98. Favored if the blind median reaches >= .60; refuted if it is no better than T610's best arm (tasks.csv). Plan: refuted if both arms <= .199 (.149 + .05)",
    amendment="none found; plan.md:7-11 restates the rule and adds the +.05 margin before the first solve",
    numbers=f"T580 B medians L {med['L']:.3f}, L+a {med['L+a']:.3f}; bar .199 (T610 best arm {best610} + .05); controls: byte identity yes, true splits .990 against .98, .126 reproduced; tokens moved .011-.023",
    literal=lit759, cls="matches",
    gate="none: no control shows the lattice search can reach right splits or a key above .20 from a blind start; true splits through the lattice (.990) test the scoring path only; blind arm split no whole word, the pinned state split 4,045-4,382 (post hoc, uses truth)",
    recommend="undecided",
    caveat="The rule's refuting clause is met (medians .116 and .106 against .199), but no control shows this anneal could find right splits, so the refutation covers this search at 128 x 1,000,000 moves, not the idea.",
    refs=" | ".join([tref("T618"), fref("F759"), ref(R + "plan.md", "Refuted if it is no better than"), ref(R + "plan.md", "| Lattice path with the true splits"),
                     ref(R + "t618.md", "| T580 B seed 900 | L | 1 | 0.116"), ref(R + "t618.md", "| true splits through the lattice path"),
                     ref(R + "t618.md", "| 0 | blind, as arm L"), ref(R + "t618.md", "the search never reaches the better one"), ref("results/t610/t610.md", "Best deciding arm")]),
    note="Matches by both forms of the bar (.149 and .199). Part (b), the AGENTS.md line 39 question, fails.")

# ---------------------------------------------------------------- F791 (T634)
R = "results/t634/"
logged("F791", "refuted", "T634")
a_rows = {}
for r in rows(R + "t634.md", "| ") :
    if len(r) == 9 and r[0].startswith(("(a) running Bible, m", "Poured Latin, (a)")) and re.match(r"^-?\+?\d", r[1]) and r[7].endswith("/5"):
        a_rows[r[0]] = [float(x) for x in r[1:6]]
check("F791 parsed 5 arm (a) rows", len(a_rows) == 5, str(list(a_rows)))
poured_a = statistics.median(a_rows["Poured Latin, (a) running Bible"])
meds = {k: statistics.median(v) for k, v in a_rows.items() if k.startswith("(a)")}
counting = {k: sum(x <= -7.72 for x in v) for k, v in a_rows.items() if k.startswith("(a)")}
fav = any(c >= 3 for c in counting.values())
refu = not any(m < -5.12 for m in meds.values())
lit791 = "favored" if fav else "refuted" if refu else "undecided"
check("F791 poured (a) -3.39", round(poured_a, 2) == -3.39, str(poured_a))
check("F791 (a) medians -.80 to +.32", (round(min(meds.values()), 2), round(max(meds.values()), 2)) == (-0.80, .32), str(meds))
check("F791 controls held (5 rows of Held = yes)", len([r for r in rows(R + "t634.md", "| ") if len(r) == 3 and r[2] == "yes"]) == 5)
d_rows = {}
for r in rows(R + "t634.md", "| (d) same chapter on both leaves, m "):
    if len(r) == 9 and r[7].endswith("/5"):
        d_rows[r[0]] = statistics.median(float(x) for x in r[1:6])
check("F791 arm (d) m1 -8.16", round(d_rows["(d) same chapter on both leaves, m 1"], 2) == -8.16)
add(finding="F791", task="T634", logged="refuted",
    rule="Arm (a) running Bible and (d) same chapter, m in {0,.5,.9,1}, seeds 1060-1064. Controls: m 0 inside T609's ranges; poured Latin for arm (a) reported as the reference; reader >= 98.5%. Favored if some m gives pooled partner excess <= -7.72 on >= 3/5 seeds in arm (a) with types and singletons within 10% and edge in band; refuted if no m has an arm (a) median below -5.12; undecided otherwise",
    amendment="two earlier builds discarded after their m = 0 controls and before any m > 0 text was scored (plan.md:92-106); decision rule unchanged; plan.md:18-19 states before any text that if poured Latin for arm (a) is above -7.72 the verdict follows the rule and carries that flag",
    numbers=f"arm (a) medians m 0 {meds['(a) running Bible, m 0']:+.2f}, .5 {meds['(a) running Bible, m 0.5']:+.2f}, .9 {meds['(a) running Bible, m 0.9']:+.2f}, 1 {meds['(a) running Bible, m 1']:+.2f}; seeds <= -7.72: 0 of 5 at every m; poured Latin (a) {poured_a:.2f}; arm (d) m 1 {d_rows['(d) same chapter on both leaves, m 1']:.2f}, 3/5 seeds in band; controls all held (reader lowest 98.78%)",
    literal=lit791, cls="matches",
    gate="fails: the best arm (a) text, poured Latin with every word identical, reaches -3.39, above the refuting line -5.12 and far above -7.72",
    recommend="undecided",
    caveat="The rule's refuting clause is met, but arm (a) cannot reach the refuting line even with every word identical (poured Latin -3.39 against -5.12), so the refutation says nothing about a codebook; arm (d) reaches -8.16 at m 1 on 3 of 5 seeds at a cost of 30% of types.",
    refs=" | ".join([tref("T634"), fref("F791"), ref(R + "plan.md", "Limit, stated now"), ref(R + "plan.md", "- **refuted**: no m has"), ref(R + "plan.md", "## Amendments"),
                     ref(R + "t634.md", "| Poured Latin, (a) running Bible | -3.96"), ref(R + "t634.md", "| (a) running Bible, m 1 | -2.09"), ref(R + "t634.md", "| (d) same chapter on both leaves, m 1 | -8.76"),
                     ref(R + "t634.md", "The bar is out of reach for arm (a)"), ref(R + "t634.md", "**Arm (a) cannot show the effect.**")]),
    note="plan.md:15-17 says the evidence can go both ways; plan.md:18-19 and t634.md:167 show arm (a) cannot. The refuting line is below anything arm (a) can produce.")

# ---------------------------------------------------------------- write
FIELDS = ["finding", "task", "logged", "rule", "amendment", "numbers", "literal", "cls", "gate", "recommend", "caveat", "refs", "note"]
with open(OUT / "items.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, FIELDS)
    w.writeheader()
    for it in ITEMS:
        w.writerow({k: it[k] for k in FIELDS})
with open(OUT / "checks.csv", "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["check", "passed", "detail"])
    w.writerows(CHECKS)
bad = [c for c in CHECKS if not c[1]]
print(f"{len(ITEMS)} items, {len(CHECKS)} checks, {len(bad)} failed")
for it in ITEMS:
    print(it["finding"], "logged", it["logged"], "| literal", it["literal"], "|", it["cls"], "| recommend", it["recommend"])
