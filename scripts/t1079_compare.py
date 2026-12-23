"""T1079: compare the replay with results/t582 and the F672 row, and write results/t1079/README.md."""
import csv, hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD, OUT = ROOT / "results/t582", ROOT / "results/t1079"
NEW = OUT / "replay"
FILES = ["arms.json", "t582.json", "t582.md", "check.log", "run.log", "final.log"]
bad = []


def check(name, a, b):
    if a != b:
        bad.append(f"{name}: T582 {a!r}, replay {b!r}")
    return "yes" if a == b else "**NO**"


def leaves(x, path=()):
    if isinstance(x, (dict, list)):
        for k, v in (x.items() if isinstance(x, dict) else enumerate(x)):
            yield from leaves(v, path + (str(k),))
    else:
        yield ".".join(path), x


def numbers(x):
    return sum(isinstance(v, (int, float)) and not isinstance(v, bool) for _, v in leaves(x))


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows] + [""]


load = lambda d, f: json.loads((d / f).read_text())
A0, A1, T0, T1 = load(OLD, "arms.json"), load(NEW, "arms.json"), load(OLD, "t582.json"), load(NEW, "t582.json")
for f, a, b in (("arms.json", A0, A1), ("t582.json", T0, T1)):
    x, y = dict(leaves(a)), dict(leaves(b))
    for k in sorted(set(x) | set(y)):
        check(f"{f}:{k}", x.get(k), y.get(k))

files = []
for f in FILES:
    a, b = (OLD / f).read_bytes(), (NEW / f).read_bytes()
    files.append((f, len(a), len(b), hashlib.sha256(b).hexdigest()[:12], check(f"bytes of {f}", a, b)))

# the F672 row, each replayed value written the way the row writes it
with open(ROOT / "findings.csv", newline="", encoding="utf-8") as fh:
    row = " | ".join(next(r for r in csv.reader(fh) if r[0] == "F672"))


def short(v, d=4, sign=True):
    s = f"{v:+.{d}f}" if sign else f"{v:.{d}f}"
    return re.sub(r"^([+-]?)0\.", r"\1.", s)


sm, V, S = T1["sm"], T1["voynich"], T1["sections"]
B, A = V["B"], V["A"]
claims = [
    ("B drop", short(B["drop"]), "{}"),
    ("B p", short(B["p"], 2, False), "p {}"),
    ("running arm P5 to P95", f"{short(sm['a']['p5'])} to {short(sm['a']['p95'])}", "({})"),
    ("chapter arm P5 to P95", f"{short(sm['b']['p5'])} to {short(sm['b']['p95'])}", "({}, detected"),
    ("chapter arm seeds with p < .05", f"{sm['b']['n_p05']}/20", "detected on {} seeds"),
    ("B across and within pairs", f"{B['across']} across and {B['within']} within", "B {}"),
    ("B Jaccard across and within", f"{short(1 - B['d_across'], 4, False)} and {short(1 - B['d_within'], 4, False)}", "Jaccard {}"),
    ("A drop", short(A["drop"]), "A (descriptive) {}"),
    ("A p", short(A["p"], 2, False), "-.0386, p {}"),
    ("A across and within pairs", f"{A['across']} and {A['within']}", "{} pairs"),
    ("biological drop", short(S["B"]["B"]["drop"]), "biological {}"),
    ("stars drop", short(S["B"]["S"]["drop"]), "stars {}"),
    ("text drop", short(S["B"]["T"]["drop"]), "text {}"),
    ("running arm seeds with p < .05", f"{sm['a']['n_p05']}/20", "running arm {} at p < .05"),
    ("chapter arm control", f"{sm['b']['n_p05']}/20", "chapter arm {} (bar 10)"),
]
f672 = []
for name, val, form in claims:
    ok = form.format(val) in row
    if not ok:
        bad.append(f"F672 does not state {form.format(val)!r}")
    f672.append((name, val, "yes" if ok else "**NO**"))

# the pair-count table in T582's plan.md
plan = (OLD / "plan.md").read_text()
count = (NEW / "count.log").read_text()
counts = []
for label, pat in (("Voynich B", r"Voynich B .*"), ("Voynich A", r"Voynich A .*"), ("Latin arm (a) seed 0", r"a seed0 .*"), ("Latin arm (b) seed 0", r"b seed0 .*")):
    old = re.search(rf"\| {re.escape(label)} \| (\d+) \| (\d+) \|", plan).groups()
    new = re.search(r"across (\d+) within (\d+)", re.search(pat, count)[0]).groups()
    counts.append((label, old[0], new[0], old[1], new[1], check(f"plan.md counts {label}", old, new)))

steps = (NEW / "steps.log").read_text().split("\n")
codes = {s.split()[0]: s.split()[2] for s in steps if s}
verdict = "supported" if not bad else "refuted"
n_json = numbers(A1) + numbers(T1)

md = ["# T1079: does T582 reproduce on a replay of its own scripts?", "",
      f"**Verdict: {verdict}.** " + (f"All six files are byte-identical to T582's, the {n_json} numbers in the two JSON files are equal, "
      f"the plan's pair counts match, and F672 states the replayed values ({len(claims)} checked). T582's own verdict replays as "
      f"{T1['verdict']}." if not bad else f"{len(bad)} differences, listed below."), "",
      "The replay ran the full scope with no subset. No decoding of the manuscript. Plan: [plan.md](plan.md).", ""]
if bad:
    md += ["## Differences", ""] + [f"- {b}" for b in bad] + [""]
md += ["![Drop per seed in the two Latin arms, with Voynich B](drops.svg)", "",
       "## Commands", "",
       "From the worktree root; `$R` is `~/Source/voynich-research`, `$D` is `~/Source/voynich-log/dl`, `$W` a scratch directory.", ""]
md += table(["Command", "Exit"], [
    ("`python3.14 -I -B scripts/t582_vocab.py $R $D/bible $W $D results/t1079/replay count`", 0)] +
    [(f"`t1079_wrap.py ... {m}` (via `scripts/t1079_run.sh $W`)", codes[m]) for m in ("check", "run", "final")] +
    [("`python3.14 -I -B scripts/t1079_compare.py`", 0), ("`python3.14 -I -B scripts/t1079_graph.py`", 0)])
md += ["All ran at `nice -n 10`, the graph and compare scripts aside. `scripts/t1079_wrap.py` runs `t582_vocab.py` unchanged, caps its",
       "`Pool(4)` at 2 processes and uses fork. No old script was edited or copied.", "",
       "## Files", ""] + table(["File", "Bytes, T582", "Bytes, replay", "SHA-256 (first 12)", "Identical"], files)
md += ["## F672", ""] + table(["Number", "Replayed", "F672 states it"], f672)
md += ["## Arm summaries", ""] + table(["Arm", "Statistic", "T582", "Replay", "Equal"],
      [(a, k, T0["sm"][a][k], v, check(f"sm.{a}.{k}", T0["sm"][a][k], v)) for a in ("a", "b") for k, v in sm[a].items()])
keys = ["across", "within", "d_across", "d_within", "drop", "p"]
md += ["## Voynich and sections", ""]
rows = []
for L in "BA":
    rows += [(f"Voynich {L}", k, T0["voynich"][L][k], V[L][k], check(f"voynich.{L}.{k}", T0["voynich"][L][k], V[L][k])) for k in keys]
for L in "BA":
    for s, r in S[L].items():
        rows += [(f"{L}, section {s}", k, T0["sections"][L][s][k], v, check(f"sections.{L}.{s}.{k}", T0["sections"][L][s][k], v)) for k, v in r.items()]
md += table(["Text", "Value", "T582", "Replay", "Equal"], rows)
md += ["## Pair counts in T582's plan", ""] + table(["Text", "Across, T582", "Across, replay", "Within, T582", "Within, replay", "Equal"], counts)
md += ["The plan's rounded design figures (\"about 8 tokens\" a line, \"about 90 tokens\" a paragraph) are not script output and were not compared.", "",
       "## Every seed", "", "Replayed values. \"Equal\" compares the whole record with T582's `arms.json`.", ""]
seed_rows = []
for a in ("a", "b"):
    for r0, r in zip(A0["arms"][a], A1["arms"][a]):
        seed_rows.append((a, r["seed"], *[r[k] for k in keys], r.get("offset", r.get("books")), check(f"arm {a} seed {r['seed']}", r0, r)))
md += table(["Arm", "Seed"] + keys + ["offset (a), books (b)", "Equal"], seed_rows)
md += [f"`parse_ok`: T582 {A0['parse_ok']}, replay {A1['parse_ok']}."]
(OUT / "README.md").write_text("\n".join(md) + "\n")
print(verdict, "differences", len(bad), "json numbers", n_json)
for b in bad:
    print(b)
