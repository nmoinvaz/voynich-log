"""Compare the T553 replay with the logged results and F630. Run from the worktree root: t1083_compare.py"""
import csv, hashlib, json, re, statistics, subprocess, sys
from pathlib import Path

OLD, NEW, OUT = Path("results/t553"), Path("results/t1083/replay"), Path("results/t1083")
COMMIT = "17f2065"
NUM = re.compile(r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?%?")
HOST = re.compile(r"Apple M\d[^<]*")
rows, files = [], []


def logged(name):
    if (OLD / name).exists(): return (OLD / name).read_bytes()
    return subprocess.run(["git", "show", f"{COMMIT}:{OLD / name}"], check=True, capture_output=True).stdout


def add(where, old, new): rows.append((where, old, new, "yes" if old == new else "NO"))


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{path}/{i}")
    else: yield path, x


def text(name):
    a, b = logged(name).decode(), (NEW / name).read_text()
    la, lb = a.splitlines(), b.splitlines()
    if name == "t553.md": la = la[:la.index("## Exploratory, chosen after the verdict (decides nothing)") - 1]  # by hand
    if name == "t553.svg": la, lb = ([HOST.sub("", x) for x in y] for y in (la, lb))
    if name == "run.log": la, lb = sorted(la), sorted(lb)
    for i in range(max(len(la), len(lb))):
        x = NUM.findall(la[i]) if i < len(la) else []
        y = NUM.findall(lb[i]) if i < len(lb) else []
        for j in range(max(len(x), len(y))):
            add(f"{name}:{i + 1}#{j + 1}", x[j] if j < len(x) else "", y[j] if j < len(y) else "")
    note = {"t553.md": "script output identical; lacks the hand-written section", "t553.svg": "only the host footnote differs",
            "run.log": "same lines, other order"}
    files.append((name, "byte-identical" if a == b else note.get(name, "DIFFERS") if la == lb else "DIFFERS"))


def jsonfile(name):
    a, b = logged(name), (NEW / name).read_bytes()
    x, y = dict(leaves(json.loads(a))), dict(leaves(json.loads(b)))
    for k in x.keys() | y.keys(): add(f"{name}{k}", repr(x.get(k, "missing")), repr(y.get(k, "missing")))
    files.append((name, "byte-identical" if a == b else "all values equal, entries in another order" if x == y else "DIFFERS"))


names = [f"{d}{L}_seed{s}.{e}" for d in ("", "r0/", "replace/") for L in "AB" for s in range(730, 735)
         for e in ("lines.jsonl", "layout.json")]
same, hashes = {}, []
for n in names:
    a, b = logged(n), (NEW / n).read_bytes()
    d = n.rpartition("/")[0] or "verdict"
    same.setdefault(d, []).append(a == b)
    hashes.append(f"{hashlib.sha256(b).hexdigest()}  {n}")
(OUT / "texts.sha256").write_text("\n".join(sorted(hashes, key=lambda s: s.split()[1])) + "\n")

for n in ("controls.md", "t553.md", "explore.md", "t553.svg", "run.log"): text(n)
for n in ("t553.json", "explore.json"): jsonfile(n)

R = json.loads((NEW / "t553.json").read_text())
E = json.loads((NEW / "explore.json").read_text())
run = lambda arm, L: [R["runs"][f"{arm}|{L}|{s}"] for s in range(730, 735)]
med = statistics.median
both = lambda f: "/".join(f(L) for L in "BA")
S = R["summary"]
delta = lambda L: med(R["runs"][f"full|{L}|{s}"]["gates"]["h2c"] - E[f"t535|{L}|{s}"]["h2c"] for s in range(730, 735))
lowest = min(x["recovered"] for L in "BA" for x in run("full", L))
F630 = [  # claim, logged, replayed
    ("B median h2, T535 draw", "2.246", f"{S['B']['t535_h2c']:.3f}"),
    ("B median h2, pair rule", "2.208", f"{S['B']['h2c']:.3f}"),
    ("h2 bar", "2.146", f"{float(re.search(r'BAR = [^=]*, ([.\d]+)$', Path('scripts/t553_h2_revisions.py').read_text(), re.M)[1]):.3f}"),
    ("Voynich B h2", "1.996", f"{R['voynich']['B']['gates']['h2c']:.3f}"),
    ("verdict", "refuted", R["verdict"]),
    ("drift matched, B/A", "5/5", both(lambda L: str(S[L]["drift_matched"]))),
    ("median misses, B/A", "1/2", both(lambda L: f"{S[L]['misses']:g}")),
    ("h2 chars, B/A", "2.208/2.191", both(lambda L: f"{S[L]['h2c']:.3f}")),
    ("T535 h2 chars, B/A", "2.246/2.211", both(lambda L: f"{S[L]['t535_h2c']:.3f}")),
    ("drift rho, B/A", "+.220/+.221", both(lambda L: f"{med(x['t448']['drift'][0] for x in run('full', L)):+.3f}".replace("0.", ".", 1))),
    ("split share %, B/A", "26.8/16.3", both(lambda L: f"{100 * S[L]['split']:.1f}")),
    ("types per 10k, B/A", "3,058/3,187", both(lambda L: f"{med(x['t448']['types'] for x in run('full', L)):,.0f}")),
    ("edge MI excess, B/A", "+.240/+.126", both(lambda L: f"{med(x['gates']['edge'] for x in run('full', L)):+.3f}".replace("0.", ".", 1))),
    ("edits per quire, B/A", "17.0/16.9", both(lambda L: f"{med((x['tried'] - x['stuck']) / len(x['per_quire']) for x in run('full', L)):.1f}")),
    ("r 0 B h2", "2.157", f"{med(E[f'r0|B|{s}']['h2c'] for s in range(730, 735)):.3f}"),
    ("pair rule minus T535 draw, B/A", "-0.026/-0.012", both(lambda L: f"{delta(L):+.3f}")),
    ("unit weights give T535 B 610 (lines, layout)", "True/True", "/".join(map(str, R["reproduced"]))),
    ("r 0 texts without drift", "10/10", f"{sum(not (r >= .1 and p < .01) for r, p in R['r0_drift'].values())}/{len(R['r0_drift'])}"),
    ("lowest reader accuracy", "99.32%", f"{lowest:.2%}"),
    ("B seed 730 misses", "types", " ".join(R["runs"]["full|B|730"]["misses"])),
]
for claim, a, b in F630: add(f"F630 {claim}", a, b)

T535 = json.loads(Path("results/t535/t535.json").read_text())["runs"]
B = [f"B|{s}" for s in range(730, 735)]
r0, t535, pair = (med(v) for v in ([E[f"r0|{k}"]["h2c"] for k in B], [E[f"t535|{k}"]["h2c"] for k in B],
                                   [R["runs"][f"full|{k}"]["gates"]["h2c"] for k in B]))
lower = lambda L: sum(R["runs"][f"full|{L}|{s}"]["gates"]["h2c"] < E[f"t535|{L}|{s}"]["h2c"] for s in range(730, 735))
span = lambda xs, f: f"{f.format(min(xs))}-{f.format(max(xs))}"
old = [T535[f"full|B|{s}"] for s in range(610, 615)]
PROSE = [  # file, claim, logged, computed
    ("t553.md", "r 0 / T535 draw / pair rule, B h2", "2.157/2.246/2.208", f"{r0:.3f}/{t535:.3f}/{pair:.3f}"),
    ("t553.md", "paired change, B/A", "-0.026/-0.012", both(lambda L: f"{delta(L):+.3f}")),
    ("t553.md", "seeds lower, B/A", "4/4", both(lambda L: str(lower(L)))),
    ("t553.md", "pair rule removes under half the revisions' cost", "True", str((t535 - pair) / (t535 - r0) < .5)),
    ("t553.md", "unrevised tables above the 2.146 bar", "True", str(r0 > 2.146)),
    ("t553.md", "base h2 against Voynich B", "2.157/1.996", f"{r0:.3f}/{R['voynich']['B']['gates']['h2c']:.3f}"),
    ("t553.md", "replace arm B h2", "2.211", f"{med(x['gates']['h2c'] for x in run('replace', 'B')):.3f}"),
    ("t553.md", "A median misses, replace/full", "3/2",
     f"{med(len(x['misses']) for x in run('replace', 'A')):g}/{S['A']['misses']:g}"),
    ("plan.md", "T535 B h2 with revisions", "2.187-2.283",
     span([v["h2c"] for k, v in R["t535_h2"].items() if k.startswith("B|")], "{:.3f}")),
    ("plan.md", "T535 B h2 with r 0 (from results/t535, not rerun)", "2.145-2.155",
     span([T535[f"r0|B|{s}"]["gates"]["h2c"] for s in range(610, 613)], "{:.3f}")),
    ("plan.md", "T535 fallback draws in B (from results/t535, not rerun)", "86-95", span([x["fallback"] for x in old], "{}")),
    ("plan.md", "T535 edits in B (from results/t535, not rerun)", "122-139", span([x["tried"] - x["stuck"] for x in old], "{}")),
]
for where, claim, a, b in PROSE: add(f"prose {where}: {claim}", a, b)

with (OUT / "numbers.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(("where", "logged", "replayed", "match")); w.writerows(sorted(rows))

print("| Texts and layouts | Byte-identical |\n|---|---:|")
for d, v in same.items(): print(f"| {d} | {sum(v)} of {len(v)} |")
print("\n| File | Result | Numbers equal |\n|---|---|---:|")
for n, r in files:
    mine = [x for x in rows if x[0].startswith((f"{n}:", f"{n}/"))]
    print(f"| `{n}` | {r} | {sum(x[3] == 'yes' for x in mine):,} of {len(mine):,} |")
print("\n| F630 number | Logged | Replayed | Match |\n|---|---|---|---|")
for claim, a, b in F630: print(f"| {claim} | {a} | {b} | {'yes' if a == b else 'NO'} |")
print("\n| Hand-written number | File | Logged | Computed | Match |\n|---|---|---|---|---|")
for where, claim, a, b in PROSE: print(f"| {claim} | `{where}` | {a} | {b} | {'yes' if a == b else 'NO'} |")
bad = [x for x in rows if x[3] == "NO"]
print(f"\n{len(rows):,} numbers and values compared, {len(bad)} differ")
for x in bad[:40]: print(x)
sys.exit(bool(bad) or not all(all(v) for v in same.values()) or any(r == "DIFFERS" for _, r in files))
