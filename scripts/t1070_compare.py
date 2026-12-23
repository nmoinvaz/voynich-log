"""Compare the replay with results/t514 and findings row F580. Usage: t1070_compare.py WORKTREE"""
import csv, difflib, json, re, statistics, sys
from pathlib import Path

W = Path(sys.argv[1]); OLD = W / "results/t514"; NEW = W / "results/t1070/replay"
NUM = re.compile(r"[-+]?\d[\d,]*(?:\.\d+)?")
PREFIX = {"failed_run.log": "failed_run.log", "diag.txt": "diag.txt", "failed_run.md": "t514.md"}

print("## Files\n\n| File in `results/t514/` | Numbers | Result |\n|---|---:|---|")
for f in sorted(OLD.iterdir()):
    if f.name == "plan.md": continue
    g = NEW / "prefix/t514" / PREFIX[f.name] if f.name in PREFIX else NEW / "t514" / f.name
    a, b = f.read_bytes(), g.read_bytes(); n = len(NUM.findall(a.decode()))
    count = f"{len(a.splitlines()):,} lines" if f.suffix == ".jsonl" else f"{n:,}"
    if a == b: res = "byte-identical"
    else:
        x, y = a.decode().splitlines(), b.decode().splitlines()
        ops = [o for o in difflib.SequenceMatcher(None, x, y, autojunk=False).get_opcodes() if o[0] != "equal"]
        if all(o[0] == "delete" and o[2] == len(x) for o in ops):
            res = f"generated part byte-identical; lines {ops[0][1] + 1}-{len(x)} are hand-written"
        else:
            res = "differs: " + "; ".join(f"{o[0]} old {o[1] + 1}-{o[2]}, new {o[3] + 1}-{o[4]}" for o in ops)
    print(f"| `{f.name}` | {count} | {res} |")

r = json.load(open(NEW / "t514/t514.json")); e = json.load(open(NEW / "t514/beyond.json"))
med = statistics.median
real = r["singles"]; types = {L: r["voynich"][L]["types"] for L in "AB"}
A = {"0": r["off"]["A"], **r["grid"]}; B = r["heldout"]
s = lambda g: f"{med(g['singles']):.3f}".lstrip("0")
t = lambda g: f"{med(g['types']):,.0f}"
pct = lambda x, y: f"{x / y - 1:+.1%}"
diag = (NEW / "prefix/t514/diag.txt").read_text()
log = (NEW / "t514/t514.log").read_text()
rows = [
    ("verdict", "refuted", r["verdict"]),
    ("chosen v (grid top)", ".2", f"{r['chosen']}".lstrip("0")),
    ("A singletons at v .2", ".603", s(A["0.2"])),
    ("Voynich A singletons", ".688", f"{real['A']:.3f}".lstrip("0")),
    ("the bar, 10% below", ".619", f"{.9 * real['A']:.3f}".lstrip("0")),
    ("A types gap at v .2", "+11.8%", pct(med(A["0.2"]["types"]), types["A"])),
    ("B singletons at v .2", ".520", s(B)),
    ("Voynich B singletons", ".679", f"{real['B']:.3f}".lstrip("0")),
    ("B types gap at v .2", "+43%", f"{med(B['types']) / types['B'] - 1:+.0%}"),
    ("B traits missed at v .2", "6", str(B["median"])),
    ("once-only share of slipped words", "44-48%", "-".join(f"{e[k][0]:.0%}".rstrip("%") for k in ("landing_0.2", "landing_0.03")) + "%"),
    ("A singletons v 0/.1/.2", ".518/.568/.603", "/".join(s(A[v]) for v in ("0", "0.1", "0.2"))),
    ("A types v 0/.1/.2", "2,621/2,969/3,316", "/".join(t(A[v]) for v in ("0", "0.1", "0.2"))),
    ("A misses v 0/.1/.2", "3/3/4", "/".join(str(A[v]["median"]) for v in ("0", "0.1", "0.2"))),
    ("B types at v .2", "3,303", t(B)),
    ("A singletons at v .3", ".617", s(e["0.3"])),
    ("control: Timm misses A/B", "7/4", "/".join(re.search(r"Timm misses (\d+) in A and (\d+) in B", log).groups())),
    ("control: v 0 against T503", "10/10", "/".join(re.search(r"(\d+) of (\d+) saved", log).groups())),
    ("control: legal slips after the fix", "pass", "pass" if "A grid: pass" in log and "held-out slips: pass" in (NEW / "t514/t514.md").read_text() else "FAIL"),
    ("first run's illegal slips", "103 of 2,229", "{1} of {0}".format(*(f"{int(x):,}" for x in re.search(r"(\d+) slips, (\d+) illegal", diag).groups()))),
]
with open(W / "results/t1070/f580.csv", "w", newline="") as fh:
    c = csv.writer(fh); c.writerow(("quantity", "F580", "replay", "same")); c.writerows((*x, x[1] == x[2]) for x in rows)
print("\n## F580\n\n| Quantity | Ledger | Replay |\n|---|---|---|")
for x in rows: print(f"| {x[0]} | {x[1]} | {x[2]}{'' if x[1] == x[2] else ' **DIFFERS**'} |")
print(f"\n{sum(x[1] == x[2] for x in rows)} of {len(rows)} the same")
