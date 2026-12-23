"""T1472: read each seed's copy of T421c's outputs and write seeds.csv, seeds_a.csv, checks.csv and README.md.
Usage (from the worktree root): t1472_collect.py"""
import csv
import filecmp
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t1472"
SEEDS = range(10)
NAMES = ("t421c.md", "t421c.run.log", "t421c2.md", "t421c2.run.log")
BAR = .8


def table_rows(path):
    """(table, key) -> (line number, cells); the verdict line is its own entry."""
    out, head = {}, None
    for n, line in enumerate(path.read_text().splitlines(), 1):
        if line.startswith("Verdict:"):
            out[("Verdict", ())] = (n, {"Verdict": line[9:].rstrip(".")})
        if not line.startswith("|"):
            head = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if head is None:
            head = cells
        elif not cells[0].startswith("---"):
            nkey = 2 if head[1] in ("s", "Layout") else 1
            table = "Calibration" if head[1] == "s" else "Controls" if "Pass" in head else \
                "Voynich" if "Pages" in head else "Recheck"
            out[(table, tuple(cells[:nkey]))] = (n, dict(zip(head[nkey:], cells[nkey:])))
    return out


def read_seed(d):
    t = table_rows(d / "t421c.md")
    log = {tuple(x[:2]): x[2:] for x in (l.split() for l in (d / "t421c.run.log").read_text().splitlines())}
    re_ = {x[0]: x[1:] for x in (l.split() for l in (d / "t421c2.run.log").read_text().splitlines())}
    call_b, call_a = t[("Verdict", ())][1]["Verdict"].split("; A: ")
    v = {"call_B": call_b.removeprefix("B: "), "call_A": call_a}
    for k in ("ZL", "IT"):
        for lg in "BA":
            s, neg, power, z = map(float, log[(k, lg)])
            x = t[("Voynich", (k, lg))][1]["X (cross-half, cross-glyph r)"]
            gate = t[("Controls", (k, lg))][1]["Pass"].lower()
            v[(k, lg)] = dict(shift=f"{s:.3f}", neg=f"{neg:.2f}", power=f"{power:.2f}", gate=gate, X=x, z=f"{z:+.2f}")
        v[(k, "recheck")] = f"{float(re_[k][1]):.3f}"
    return v


def write_csv(path, head, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def md_table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


V = {k: read_seed(OUT / f"seed{k}") for k in SEEDS}

head = ["seed", "shift_zl", "shift_it", "neg_it", "neg_zl", "power_it", "power_zl", "recheck_it", "recheck_zl",
        "gate_it", "gate_zl", "x_zl", "z_zl", "x_it", "z_it", "call_b"]
rows = []
for k, v in V.items():
    z, i = v[("ZL", "B")], v[("IT", "B")]
    rows.append([k, z["shift"], i["shift"], i["neg"], z["neg"], i["power"], z["power"], v[("IT", "recheck")],
                 v[("ZL", "recheck")], i["gate"], z["gate"], z["X"], z["z"], i["X"], i["z"], v["call_B"]])
write_csv(OUT / "seeds.csv", head, rows)

head_a = ["seed", "shift_zl", "shift_it", "neg_it", "neg_zl", "power_it", "power_zl", "gate_it", "gate_zl",
          "x_zl", "z_zl", "x_it", "z_it", "call_a"]
rows_a = []
for k, v in V.items():
    z, i = v[("ZL", "A")], v[("IT", "A")]
    rows_a.append([k, z["shift"], i["shift"], i["neg"], z["neg"], i["power"], z["power"], i["gate"], z["gate"],
                   z["X"], z["z"], i["X"], i["z"], v["call_A"]])
write_csv(OUT / "seeds_a.csv", head_a, rows_a)

checks, compared = [], 0
for name in ("t421c", "t421c2"):
    src = f"results/{name}/{name}.md"
    old = table_rows(ROOT / src)
    for k, _ in V.items():
        new = table_rows(OUT / f"seed{k}/{name}.md")
        for key, (line, cells) in old.items():
            for col, was in cells.items():
                compared += 1
                now = new[key][1][col]
                if now != was:
                    deciding = name == "t421c" and (key[0] == "Verdict" or key[0] in ("Controls", "Voynich") and key[1][1] == "B")
                    checks.append([k, f"{src}:{line}", " ".join((key[0],) + key[1]), col, was, now,
                                   "yes" if deciding else "no"])
write_csv(OUT / "checks.csv", ["seed", "file_line", "row", "column", "reported", "seed_value", "deciding"], checks)

passes = [k for k, v in V.items() if float(v[("IT", "B")]["power"]) >= BAR]
gated = [k for k, v in V.items() if v[("IT", "B")]["gate"] == v[("ZL", "B")]["gate"] == "pass"]
held = [k for k in gated if V[k]["call_B"] == "held across the page"]
if len(passes) >= 6 and held == gated:
    verdict = "supported"
elif len(passes) <= 4:
    verdict = "refuted"
else:
    verdict = "undecided"
same = all(filecmp.cmp(OUT / "seed0" / n, OUT / "seed0_rerun" / n, shallow=False) for n in NAMES)

span = lambda xs: f"{min(xs)}" if min(xs) == max(xs) else f"{min(xs)} to {max(xs)}"
col = lambda name: [r[head.index(name)] for r in rows]
col_a = lambda name: [r[head_a.index(name)] for r in rows_a]

md = [f"# T1472: T421c's IT2a B power gate across hash seeds", "",
      f"**Verdict by the frozen rule: {verdict}.** IT2a B power is at least .80 in {len(passes)} of {len(V)} seeds. "
      f"Both B gates pass in {len(gated)} seeds, and B reads held across the page in {len(held)} of those {len(gated)}.", "",
      "This is a replay and seed sweep of T421c's committed scripts, not an independent recount. "
      "Nothing was read or decoded.", "",
      f"Seed 0 run twice: {'byte-identical' if same else 'DIFFERENT'} (all four output files).", "",
      "## B by seed", ""]
md += md_table(["Seed", "Shift ZL / IT", "Power IT / ZL", "Recheck IT / ZL", "Gate IT / ZL", "ZL X (z)", "IT X (z)", "B call"],
               [[r[0], f"{r[1]} / {r[2]}", f"{r[5]} / {r[6]}", f"{r[7]} / {r[8]}", f"{r[9]} / {r[10]}",
                 f"{r[11]} ({r[12]})", f"{r[13]} ({r[14]})", r[15]] for r in rows])
md += ["", "Power is the positive share over 50 draws at the calibrated shift. The recheck is T421c2's 200 draws, "
       "which holds the shift at .15.", "",
       "## A by seed (exploratory)", ""]
md += md_table(["Seed", "Power IT / ZL", "Gate IT / ZL", "ZL X (z)", "IT X (z)", "A call"],
               [[r[0], f"{r[5]} / {r[6]}", f"{r[7]} / {r[8]}", f"{r[9]} ({r[10]})", f"{r[11]} ({r[12]})",
                 r[13].split(" (")[0]] for r in rows_a])
md += ["", f"A shares B's shift in each transcription. IT2a A power runs {span(col_a('power_it'))} and ZL A "
       f"{span(col_a('power_zl'))}.", "",
       "## Against the logged run", ""]
md += md_table(["Value", "Logged", "Seeds 0 to 9"],
               [["Shift ZL", "0.150", span(col("shift_zl"))],
                ["Shift IT2a", "0.150", span(col("shift_it"))],
                ["IT2a B power", "0.78", span(col("power_it"))],
                ["ZL B power", "0.84", span(col("power_zl"))],
                ["IT2a B recheck", "0.740", span(col("recheck_it"))],
                ["ZL B recheck", "0.840", span(col("recheck_zl"))],
                ["ZL B z", "+3.06", span(col("z_zl"))],
                ["IT2a B z", "+2.60", span(col("z_it"))],
                ["B call", "control-failed", " / ".join(sorted(set(col("call_b"))))]])
md += ["", f"`checks.csv` lists every cell that differs from `results/t421c/t421c.md` or `results/t421c2/t421c2.md`, "
       f"by seed, as file:line: {len(checks)} of {compared} compared, {sum(c[-1] == 'yes' for c in checks)} of them "
       "in the B controls, B results or verdict line.", "",
       "## Unstated steps", ""]
md += md_table(["Step", "Where", "What this run did", "Effect"], [
    ["Hash seed", "`scripts/t421c_stroke_halves.py:97-108`; neither log records one",
     "Seeds 0 to 9", "Negative-control assignments and plant signs iterate sets of page keys, so the source seed alone does not fix them."],
    ["Interpreter", "`results/t421c/run.log`", "CPython 3.14.7", "The logged version is not recorded."],
    ["Seed flag", "Frozen rule", "`-B -s`, not `-I -B`", "`-I` and `-E` ignore PYTHONHASHSEED."],
    ["Arguments", "`scripts/t421c_stroke_halves.py:30`", "REPO is the voynich-research checkout; BIBLES, WORK and DL are `dl`",
     "Only REPO is read by these two scripts."],
    ["Grid stop", "`scripts/t421c_stroke_halves.py:121-126`", "Left to the script",
     "The shift follows 20 random draws per step and sets all later draws."],
    ["Recheck shift", "`scripts/t421c2_power_check.py:14`", "Left at .15",
     "The recheck does not follow the calibrated shift."]])
md += ["", "## Limits", "",
       "- Ten hash seeds with the source's own random seeds held fixed. This is not a sweep of the random seeds.",
       "- The same code as the logged run, so a shared coding choice or error would not show.",
       "- The logged run's hash seed is unknown. No seed from 0 to 9 gives its IT2a recheck of .740; "
       f"all ten are higher ({span(col('recheck_it'))}). This run does not find why. Seeds beyond 9 were not tried.", "",
       "## Replication", "",
       "Commands and input hashes are in `plan.md`. Outputs are in `seed0` to `seed9` and `seed0_rerun`.", ""]
(OUT / "README.md").write_text("\n".join(md))
print(verdict, len(passes), len(gated), len(held), same, len(checks), compared)
