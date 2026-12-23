"""T1158: compare the T596 replay with results/t596 and F669, and write results/t1158/README.md."""
import csv, json, sys
from pathlib import Path

W = Path(__file__).resolve().parent.parent
OLD, NEW = W / "results/t596", W / "results/t1158/replay"
bad = []


def load(d, f): return json.loads((d / f).read_text())


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path} / {k}" if path else k)
    else: yield path, x


def table(name, old, new):
    a, b = dict(leaves(old)), dict(leaves(new))
    md = [f"### {name}", "", "| Number | T596 | Replay | Same |", "|---|---:|---:|---|"]
    for k in dict.fromkeys([*a, *b]):
        ok = k in a and k in b and repr(a[k]) == repr(b[k])
        if not ok: bad.append(f"{name}: {k}")
        md.append(f"| {k} | {a.get(k)} | {b.get(k)} | {'yes' if ok else 'NO'} |")
    return md + [""], len(a)


ctl, exp = load(NEW, "controls.json"), load(NEW, "explain.json")
old_t, new_t = load(OLD, "t596.json"), load(NEW, "t596.json")
files = ["| File | Result |", "|---|---|"]
for f in ("controls.json", "controls.md", "explain.json", "t596.json", "t596.svg"):
    same = (OLD / f).read_bytes() == (NEW / f).read_bytes()
    note = "byte-identical" if same else "differs"
    if f == "t596.json" and not same:
        note = "differs only by the hand-added `exploratory` key, which equals the replayed `explain.json`"
        if {k: v for k, v in old_t.items() if k != "exploratory"} != new_t or old_t["exploratory"] != exp:
            note = "DIFFERS"; bad.append(f)
    elif f == "t596.svg" and not same:
        a, b = ((d / f).read_text().splitlines() for d in (OLD, NEW))
        d = [(x, y) for x, y in zip(a, b) if x != y]
        note = "differs only in the footnote's host line"
        if len(a) != len(b) or len(d) != 1 or "Apple" not in d[0][0]: note = "DIFFERS"; bad.append(f)
    elif not same: bad.append(f)
    files.append(f"| `{f}` | {note} |")

t1, n1 = table("controls.json", load(OLD, "controls.json"), ctl)
t2, n2 = table("explain.json", load(OLD, "explain.json"), exp)

report = (OLD / "t596.md").read_text()
with open(W / "findings.csv", newline="") as fh:
    f669 = next(r for r in csv.reader(fh) if r[0] == "F669")
claim, evidence = f669[4], f669[5]
texts, doses = ctl["texts"], ctl["doses"]
quoted = ["| Where | Quoted | From the replay | Same |", "|---|---|---|---|"]


def check(where, source, want, got=None):
    """`want` is the text the old file holds; `got` is the same text built from replayed numbers."""
    ok = want in source and (got is None or got == want)
    if not ok: bad.append(f"{where}: {want}")
    quoted.append(f"| {where} | {want.strip('| ').replace(' | ', ', ')} | "
                  f"{(got or want).strip('| ').replace(' | ', ', ')} | {'yes' if ok else 'NO'} |")


def row(source, got):
    """A whole table row of t596.md, rebuilt from the replay."""
    check("t596.md table row", source, next((ln for ln in source.splitlines() if ln == got), got), got)


for label, k in [("Unplanted", "unplanted"), ("2% joined", "2%"), ("5% joined", "5%"),
                 ("2%, planted one-offs only (diagnostic)", "2% planted only"),
                 ("5%, planted one-offs only (diagnostic)", "5% planted only")]:
    x = texts[k]
    row(report, f"| {label} | {x['n']:,} | {x['S']:.3f} | {x['E']:.3f} | {x['D']:.3f} | {x['SE']:.3f} | {x['D'] / x['SE']:.1f} |")
for d, end in (("2%", "reported only"), ("5%", "**fail**")):
    m = doses[d]
    row(report, f"| {d} | {m['joins']} | {m['cut_is_join']:.1%} | {m['shift']:+.3f} | {m['se']:.3f} | "
                f"{m['shift'] / m['se']:+.1f} | {end} |")
for label, k in [("All joins", "all joins"), ("Joins that are one-offs", "joins that are one-offs"), ("Other joins", "other joins")]:
    x = exp["5%"][k]
    row(report, f"| {label} | {x['n']} | {x['excess']:.3f} | {x['E']:.3f} |")

sh2, sh5 = (doses[d]["shift"] / doses[d]["se"] for d in ("2%", "5%"))
un, p2, p5 = texts["unplanted"], texts["2% planted only"], texts["5% planted only"]
check("t596.md verdict", report, "toward 0 by 1.7 SE", f"toward 0 by {sh5:.1f} SE")
check("t596.md prose", report, "it finds the true join in 99% of them", f"it finds the true join in {doses['5%']['cut_is_join']:.0%} of them")
check("t596.md prose", report, "D is -0.096", f"D is {p5['D']:.3f}")
two = ", ".join(f"{exp['2%'][k]['excess']:.3f}" for k in ("all joins", "joins that are one-offs", "other joins"))
check("t596.md prose", report, "(0.280, 0.174, 0.615)", f"({two})")
check("t596.md prose", report, "D stands 2.8 SE from 0 at 5%", f"D stands {abs(p5['D'] / p5['SE']):.1f} SE from 0 at 5%")
check("t596.md prose", report, "D -0.066, 2.8 SE below 0", f"D {un['D']:.3f}, {abs(un['D'] / un['SE']):.1f} SE below 0")
gap = max(abs(x["E_at_n"] - x["E"]) for x in texts.values())
ok = gap <= .02 and "within 0.02 of E in every row" in report
if not ok: bad.append("E_at_n gap")
quoted.append(f"| t596.md prose | E at S's size within 0.02 of E | largest gap {gap:.4f} | {'yes' if ok else 'NO'} |")

short = lambda v: f"{v:.3f}".replace("0.", ".", 1)
check("F669 claim", claim, "by 1.7 SE against the 2 needed (0.5 SE at 2%)", f"by {sh5:.1f} SE against the 2 needed ({sh2:.1f} SE at 2%)")
x = exp["5%"]
check("F669 claim", claim, "carry excess .200 at the cut, below the across-space .287",
      f"carry excess {short(x['joins that are one-offs']['excess'])} at the cut, below the across-space {short(x['all joins']['E'])}")
check("F669 claim", claim, "the 143 planted joins that recur carry .613",
      f"the {x['other joins']['n']} planted joins that recur carry {short(x['other joins']['excess'])}")
check("F669 evidence", evidence, "1,330 split one-offs, S .220, E .286, D -.066 (SE .023)",
      f"{un['n']:,} split one-offs, S {short(un['S'])}, E {short(un['E'])}, D {short(un['D'])} (SE {short(un['SE'])})")
y = texts["5%"]
check("F669 evidence", evidence, "5%: 1,737, D -.027 (SE .022)", f"5%: {y['n']:,}, D {short(y['D'])} (SE {short(y['SE'])})")
check("F669 evidence", evidence, "D -.115 at 2%, -.096 at 5%", f"D {short(p2['D'])} at 2%, {short(p5['D'])} at 5%")

gate = ctl["pass"] is False and new_t["verdict"] == "control-failed" == f669[3]
if not gate: bad.append("control verdict")
verdict = "refuted" if bad else "supported"
md = ["## T1158: does T596 reproduce on a replay of its own scripts?", "",
      f"Verdict: **{verdict}**. " + ("Every decisive number reproduces exactly, and the control fails again (1.7 SE against the 2 "
      "needed), so F669 stands as logged." if not bad else "Differences: " + "; ".join(bad)), "",
      f"{n1} values in `controls.json`, {n2} in `explain.json` and {len(quoted) - 2} quotes from `t596.md` and F669 were compared. "
      "Plan: `plan.md`. Replayed files: `replay/`.", "",
      "### Files", "", *files, "",
      "- No committed script writes the `exploratory` key of `results/t596/t596.json`. Its values are those of `explain.json`.",
      "- No replayed file is over 100 kB and no text is generated, so there is no `texts.sha256`.", "",
      "### Commands", "", "`scripts/t1158_run.sh SCRATCH`; the full command lines are in `plan.md`. No old script was changed or patched.", "",
      "| Command | Exit | Time |", "|---|---:|---:|"]
for ln in (NEW / "exits.txt").read_text().splitlines():
    name, rest = ln.split(" exit ")
    code, *t = rest.split(", ")
    md.append(f"| {name} | {code} | {t[0] if t else ''} |")
md += ["| `python3.14 -I -B scripts/t1158_compare.py` | " + str(int(bool(bad))) + " | |", "",
       "### Numbers quoted in t596.md and F669", "", *quoted, "", *t1, *t2]
(W / "results/t1158/README.md").write_text("\n".join(md).rstrip() + "\n")
print(verdict, n1, n2, len(quoted) - 2, bad)
sys.exit(bool(bad))
