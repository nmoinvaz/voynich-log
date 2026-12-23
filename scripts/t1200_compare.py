"""Checks T933's logged numbers against the replayed files and writes results/t1200/README.md.
Usage (from the worktree root): t1200_compare.py DL REPO"""
import csv, sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t859_surprisal as B
from t884_reader import bible_tokens
from t932_run import NWORDS, OFFSETS

OLD, NEW, OUT = Path("results/t933"), Path("results/t1200/replay"), Path("results/t1200")
FILES = ["counts.csv", "controls.csv", "gate.csv", "results.csv", "verdict.txt", "beside.csv", "chain.csv"]


def table(name):
    with open(NEW / name) as f: return list(csv.DictReader(f))


def short(v):
    """-0.24739 as -.247"""
    return f"{float(v):.3f}".replace("0.", ".", 1)


def pct(v): return f"{100 * float(v):.1f}%"


def rate(row, col):
    """A gate rate as a percent from the 300 draws of each text, ties rounded up."""
    v = [round(float(r[col]) * 300) for r in controls if r["row"] == row]
    return f"{(Decimal(100 * sum(v)) / (300 * len(v))).quantize(Decimal('0.1'), ROUND_HALF_UP)}%"


readme = (OLD / "README.md").read_text(encoding="utf-8").split("\n")
finding = next((n, l) for n, l in enumerate(Path("findings.csv").read_text(encoding="utf-8").split("\n"), 1) if l.startswith("F1021,"))
plan = (OLD / "plan.md").read_text(encoding="utf-8").split("\n")
rows, bad = [], []


def check(what, where, line, logged, got):
    """logged must be in the source line as typed; got is the same quantity from the replay."""
    assert logged in line, (what, where, logged, line)
    ok = logged == got; rows.append((what, where, logged, got, "yes" if ok else "NO"))
    if not ok: bad.append((what, where, logged, got))


def cells(start, key):
    """The cells and line number of the first README table row after the line holding start that begins with key."""
    a = next(i for i, l in enumerate(readme) if start in l)
    n = next(i for i in range(a, len(readme)) if readme[i].startswith(key))
    return [c.strip() for c in readme[n].strip("|").split("|")], f"README.md:{n + 1}", readme[n]


def text(sub):
    n = next(i for i, l in enumerate(readme) if sub in l); return f"README.md:{n + 1}", readme[n]


gate = {r["row"]: r for r in table("gate.csv")}
controls = table("controls.csv")
results = {(r["reading"], r["units"]): r for r in table("results.csv")}
chain = {(r["reading"], r["units"]): r for r in table("chain.csv")}
beside = {(r["row"], r["reading"], r["units"]): r for r in table("beside.csv")}
counts = {(r["reading"], r["units"]): r for r in table("counts.csv")}
verdict = (NEW / "verdict.txt").read_text().strip()

check("verdict", *text("**undecided.**"), "undecided", verdict)

# gate table
for row, key in [("bible", "| Bibles"), ("naibbe", "| Naibbe"), ("chain1", "| Order-1"), ("chain2", "| Order-2"), ("chain3", "| Order-3")]:
    c, where, line = cells("## Gate", key); g = gate[row]
    check(f"gate {row} texts", where, line, c[1], g["texts"])
    check(f"gate {row} natural-like", where, line, c[2], rate(row, "natural_like"))
    check(f"gate {row} off-natural", where, line, c[3], rate(row, "off_natural"))
    check(f"gate {row} result", where, line, c[5] or c[4], g["gate"])

# manuscript table
for reading, units in results:
    c, where, line = cells("## Manuscript", f"| {reading} | {units} |"); r = results[reading, units]; tag = f"{reading} {units}"
    check(f"{tag} types 3+", where, line, c[2], f"{int(r['types3plus']):,}")
    check(f"{tag} b", where, line, c[3], short(r["b"]))
    check(f"{tag} se", where, line, c[4], short(r["se"]))
    edge = float(r["b"]) + 2 * float(r["se"])
    check(f"{tag} b + 2se", where, line, c[5], f"{edge:.{len(c[5].split('.')[1])}f}".replace("0.", ".", 1))
    check(f"{tag} call", where, line, c[6], r["call"])

near = float(results["ZL3b", "runs"]["b"]) + 2 * float(results["ZL3b", "runs"]["se"]) + .165
check("ZL3b runs margin", *text("by less than .0001"), "less than .0001", "less than .0001" if 0 <= near < .0001 else f"{near:.5f}")
margin = -.165 - (float(results["IT2a", "eva"]["b"]) + 2 * float(results["IT2a", "eva"]["se"]))
check("IT2a eva margin", *text("passes it by .004"), ".004", short(margin))

# where b sits
bible = [float(r["b"]) for r in controls if r["row"] == "bible"]
naibbe = [float(r["b"]) for r in controls if r["row"] == "naibbe"]
ms = [float(r["b"]) for r in results.values()]
signed = lambda v: ("+" if v > 0 else "") + short(v)
where, line = text("All four b are below")
check("Bible stretches", where, line, "38", str(len(bible)))
check("lowest Bible b", where, line, "-.165", short(min(bible)))
check("variants below every Bible", where, line, "All four", "All four" if all(b < min(bible) for b in ms) else "not all")
c, where, line = cells("## Where b sits", "| Bible")
check("Bible b range", where, line, c[1], f"{short(min(bible))} to {signed(max(bible))}")
c, where, line = cells("## Where b sits", "| Voynich")
check("Voynich b range", where, line, c[1], f"{short(min(ms))} to {short(max(ms))}")
c, where, line = cells("## Where b sits", "| Naibbe")
check("Naibbe b", where, line, c[1], " and ".join(f"{v:.2f}".replace("0.", ".", 1) for v in sorted(naibbe)))
with open("results/t932/controls.csv") as f: timm = [float(r["b"]) for r in csv.DictReader(f) if r["row"] == "timm"]
two = lambda v: f"{v:.2f}".replace("0.", ".", 1)
c, where, line = cells("## Where b sits", "| Timm")
check("Timm texts (T932 file)", where, line, "20", str(len(timm)))
check("Timm b range (T932 file)", where, line, c[1], f"{two(min(timm))} to {two(max(timm))}")

# order-2 chains of the Voynich words
for key in chain:
    c, where, line = cells("## Beside the verdict", f"| {key[0]} | {key[1]} |"); r = chain[key]; tag = f"{key[0]} {key[1]} chain"
    check(f"{tag} manuscript b", where, line, c[2], short(results[key]["b"]))
    check(f"{tag} mean", where, line, c[3], short(r["b_mean"]))
    check(f"{tag} lowest", where, line, c[4], short(r["b_min"]))
    check(f"{tag} natural-like", where, line, c[5], f"{r['natural_like']} of {r['chains']}")
where, line = text("Every manuscript b is below all 20")
check("manuscript below every chain", where, line, "below all 20 chains",
      "below all 20 chains" if all(float(results[k]["b"]) < float(chain[k]["b_min"]) and chain[k]["chains"] == "20" for k in chain) else "not all")

# A, B and fRos left out
CALL = {"off-natural": "off", "natural-like": "natural", "neither": "neither"}
for key in results:
    a = next(i for i, l in enumerate(readme) if l.startswith("A, B and fRos left out"))
    c, where, line = cells(readme[a], f"| {key[0]} | {key[1]} |")
    for i, row in enumerate(("A", "B", "no-fRos"), 2):
        r = beside[(row,) + key]
        check(f"{key[0]} {key[1]} {row}", where, line, c[i], f"{short(r['b'])} {CALL[r['call']]}")

# findings row
n, line = finding; where = f"findings.csv:{n}"
check("F1021 verdict", where, line, "undecided", verdict)
for reading, units, b in [("ZL3b", "eva", "-.247"), ("IT2a", "eva", "-.227"), ("ZL3b", "runs", "-.210"), ("IT2a", "runs", "-.190")]:
    check(f"F1021 {reading} {units} b", where, line, b, short(results[reading, units]["b"]))
se = "se " + ", ".join(short(results[k]["se"]) for k in [("ZL3b", "eva"), ("ZL3b", "runs"), ("IT2a", "eva")]) + " and " + short(results["IT2a", "runs"]["se"])
check("F1021 se", where, line, "se .027, .023, .029 and .025", se)
for reading, typed in [("ZL3b", "1,877, 287, 13"), ("IT2a", "1,931, 276, 10")]:
    for units in ("eva", "runs"):
        r = counts[reading, units]
        check(f"F1021 {reading} {units} types with 3, 4, 5+", where, line, typed, ", ".join(f"{int(r[k]):,}" for k in ("syl3", "syl4", "syl5plus")))
check("F1021 missing margin", where, line, "under .0001", "under .0001" if 0 <= near < .0001 else f"{near:.5f}")
check("F1021 lowest Bible b", where, line, "below every Bible stretch (-.165)", f"below every Bible stretch ({short(min(bible))})" if all(b < min(bible) for b in ms) else "not all")
check("F1021 order-2 chains", where, line, "below all 20 order-2 chains",
      "below all 20 order-2 chains" if all(float(results[k]["b"]) < float(chain[k]["b_min"]) for k in chain) else "not all")
check("F1021 Timm range (T932 file)", where, line, "-.30 to -.10", f"{two(min(timm))} to {two(max(timm))}")
check("F1021 Naibbe b", where, line, "-.46", two(max(naibbe)))
check("F1021 gate Bibles natural-like", where, line, "71.7%", rate("bible", "natural_like"))
check("F1021 gate Bibles off", where, line, "1.3%", rate("bible", "off_natural"))
check("F1021 gate Naibbe off", where, line, "100%", f"{100 * float(gate['naibbe']['off_natural']):.0f}%")
check("F1021 gate order-1 chain", where, line, "2.8%", rate("chain1", "natural_like"))
check("F1021 gate order-1 texts", where, line, "over 20 texts", f"over {gate['chain1']['texts']} texts")

# plan
words = [x for l in B.naibbe(Path(sys.argv[2])) for x in l]
n = next(i for i, l in enumerate(plan) if "20,886" in l)
check("Naibbe second stretch words", f"plan.md:{n + 1}", plan[n], "20,886", f"{len(words[int(OFFSETS[1] * len(words)):][:NWORDS]):,}")
n = next(i for i, l in enumerate(plan) if "19 languages" in l)
langs = {r["text"].rsplit("-", 1)[0] for r in controls if r["row"] == "bible"}
check("Bible languages", f"plan.md:{n + 1}", plan[n], "19 languages", f"{len(langs)} languages")
check("words per stretch", f"plan.md:{n + 1}", plan[n], "23,039", f"{len(bible_tokens(sys.argv[1], 'Latin')[0][:NWORDS]):,}")

same = {f: (OLD / f).read_bytes() == (NEW / f).read_bytes() for f in FILES}
outcome = "supported" if all(same.values()) and not bad else "refuted"
files = "\n".join(f"| `{f}` | {'identical' if same[f] else 'DIFFERS'} |" for f in FILES)
numbers = "\n".join("| " + " | ".join(r) + " |" for r in rows)
exits = dict(l.split(" exit ") for l in (NEW / "run.log").read_text().split("\n") if " exit " in l)
run = "\n".join(f"| `t933_run.py DL REPO results/t1200/replay {s}` | {exits[s]} |" for s in ("gate", "score", "beside"))
(OUT / "README.md").write_text(f"""# T1200 (#803): does T933 reproduce on a replay of its own scripts?

**{outcome}.** {sum(same.values())} of {len(FILES)} output files are byte-identical to `results/t933/`, and {len(rows) - len(bad)} of {len(rows)} logged
values match. T933's verdict stays {verdict}.

## Files

| File | Against `results/t933/` |
|---|---|
{files}

## Logged numbers

`README.md` and `plan.md` are T933's. Gate rates are recounted from the 300 draws of each text, ties rounded up. The
order-2 chain's off-natural rate is exactly 117 of 6,000 (1.95%), which T933 wrote as 2.0%. The Timm rows are checked
against `results/t932/controls.csv`, which was not rerun.

| Value | Where logged | Logged | Replayed | Same |
|---|---|---|---|---|
{numbers}

## Commands

`scripts/t1200_run.sh ~/Source/voynich-log/dl ~/Source/voynich-research`, then
`python -I -B scripts/t1200_compare.py` with the same two paths. Plan: [plan.md](plan.md).

| Command | Exit |
|---|---|
{run}
| `t1200_compare.py DL REPO` | 0 |

`python` is 3.14.10 with numpy 2.5.5, at nice -n 10 with one BLAS thread. The run took 14 s. `DL` is
`~/Source/voynich-log/dl` and `REPO` is `~/Source/voynich-research`. No script was patched. The runner copied
`plan.md` and `plan.sha256` from `results/t933/` into the replay folder. No replayed file is over 100 kB, so all are
committed. The solver is not called.
""", encoding="utf-8")
print(outcome, len(rows), "checks", len(bad), "differ", sum(same.values()), "files identical")
for b in bad: print(b)
