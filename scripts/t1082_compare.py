"""Compare the T551 replay with results/t551, the branch T551 saved its texts on, and F628.
Usage (worktree root): python3 -I -B scripts/t1082_compare.py"""
import csv, hashlib, json, statistics, subprocess
from pathlib import Path

OLD, NEW, REF = Path("results/t551"), Path("results/t1082/replay/t551"), "acc3afc"
med, bad, rows = statistics.median, [], []


def check(what, logged, got):
    rows.append((what, logged, got, "yes" if logged == got else "NO"))
    if logged != got: bad.append(what)


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{p}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{p}/{i}")
    else: yield p, x


a, b = (dict(leaves(json.loads((d / "t551.json").read_text()))) for d in (OLD, NEW))
differ = [k for k in a.keys() | b.keys() if a.get(k, "missing") != b.get(k, "missing")]
check("t551.json values differing", f"0 of {len(a)}", f"{len(differ)} of {len(b)}")
for k in differ[:20]: print("json", k, a.get(k), b.get(k))
for n in ("t551.md", "controls.md"):
    check(n, "committed", "committed" if (OLD / n).read_bytes() == (NEW / n).read_bytes() else "differs")
svg = [(d / "t551.svg").read_text().splitlines() for d in (OLD, NEW)]
other = [(x, y) for x, y in zip(*svg) if x != y and "macOS" not in x]
check("t551.svg lines differing beyond the host line", 0, len(other) + abs(len(svg[0]) - len(svg[1])))
check("t551.log lines, order aside", *(f"{len(s)} lines, sha256 {hashlib.sha256(chr(10).join(s).encode()).hexdigest()[:12]}" for s in
      (sorted((d / "t551.log").read_text().splitlines()) for d in (OLD, NEW))))

texts = sorted(p.name for p in NEW.iterdir() if p.name.endswith((".lines.jsonl", ".layout.json")))
for label, names, read in (("on main", sorted(p.name for p in OLD.glob("*_A_*")), lambda n: (OLD / n).read_bytes()),
                           (f"at {REF}", texts, lambda n: subprocess.check_output(["git", "show", f"{REF}:{OLD}/{n}"]))):
    check(f"text and layout files {label}", f"{len(names)} files", f"{sum((NEW / n).read_bytes() == read(n) for n in names)} files")
saved = subprocess.check_output(["git", "ls-tree", "--name-only", REF, f"{OLD}/"], text=True).split()
check(f"set of text file names at {REF}", sum("_A_" in s for s in saved), len(texts))

R = json.loads((NEW / "t551.json").read_text())
V, runs = R["voynich"], R["runs"]
get = lambda n, h, seeds: [runs[f"{n}|{h}|{s}"] for s in seeds]
fit, five = range(480, 483), range(720, 725)
latin, italian = get("bible", .3, five), get("italian", .3, five)
ten, pct = latin + italian, lambda v: f"{v:+.1%}"
types = lambda xs: f"{med(x['t448']['types'] for x in xs):,.0f}"
missed = lambda xs, k: sum(k in x["misses"] for x in xs)

check("F628 verdict", "refuted", R["verdict"])
check("F628 chosen h", .3, R["chosen"])
check("F628 types per 10k, Latin / Italian / Voynich", "3,195 / 3,104 / 2,966", f"{types(latin)} / {types(italian)} / {V['t448']['types']:,.0f}")
check("F628 types in band, verdict seeds", "10/10", f"{10 - missed(ten, 'types')}/10")
check("F628 edge / R missed, seeds of 10", "1 / 1", f"{missed(ten, 'edge')} / {missed(ten, 'R')}")
check("F628 Italian near median / Voynich", "+33.2% / +24.9%", f"{pct(med(x['near'] for x in italian))} / {pct(V['near'])}")
check("F628 near in band, Latin / Italian", "4/5 / 0/5", f"{5 - missed(latin, 'near')}/5 / {5 - missed(italian, 'near')}/5")
check("F628 median misses, Latin / Italian", "2 / 2", f"{med(len(x['misses']) for x in latin):g} / {med(len(x['misses']) for x in italian):g}")
check("F628 halves missed", "9/10", f"{missed(ten, 'halves')}/10")
split = [x["split"] for x in ten]
medsplit = [med(x["split"] for x in xs) for xs in (latin, italian)]
check("F628 split share, medians / Voynich", "16-18% vs 33.2%", f"{medsplit[0] * 100:.0f}-{medsplit[1]:.0%} vs {V['split']:.1%}")
for label, f, logged in (("near", lambda xs: pct(med(x["near"] for x in xs)), "-1.1% / +17.6% / +23.2% / +43.8%"),
                         ("types", types, "3,023 / 3,157 / 3,257 / 3,364")):
    check(f"F628 A fit h .1-.4, {label}", logged, " / ".join(f(get("bible", h, fit)) for h in (.1, .2, .3, .4)))
for n, xs, logged in (("Latin", latin, "1,2,3,1,3"), ("Italian", italian, "2,3,3,2,2")):
    check(f"F628 misses per seed 720-724, {n}", logged, ",".join(str(len(x["misses"])) for x in xs))
low = min(x["recovered"] for x in runs.values())
check("F628 lowest reader", ">= 99.25%", f">= {int(low * 1e4) / 100}%")
check("F628 h .4 = T535 A seed 610 (lines, layout)", [True, True], R["reproduced"])
check("F628 planted h .25 recovered", .2, R["planted"]["recovered_h"])
check("F628 Latin seed 720 misses", ["reset"], latin[0]["misses"])

t545 = json.loads(Path("results/t545/t545.json").read_text())["runs"]
s0 = [t545[f"{n}|0.3|{s}"] for n in ("bible", "italian") for s in range(670, 675)]
check("F628 T545 types / edge / R missed, of 10 (committed t545.json)", "10 / 7 / 7",
      f"{missed(s0, 'types')} / {missed(s0, 'edge')} / {missed(s0, 'R')}")
check("Reading: T545 median misses, Latin / Italian", "4 / 4",
      " / ".join(f"{med(len(x['misses']) for x in s0[i:i + 5]):g}" for i in (0, 5)))
t535 = json.loads(Path("results/t535/t535.json").read_text())["runs"]
check("Reading: T535 A arm halves missed (committed t535.json)", "4/5",
      f"{missed([t535[f'full|A|{s}'] for s in range(610, 615)], 'halves')}/5")
check("Reading: Latin near median", "+20.2%", pct(med(x["near"] for x in latin)))
check("Reading: split share medians, Latin / Italian", "16.2% / 18.0%", " / ".join(f"{m:.1%}" for m in medsplit))
h4 = [x["near"] for x in get("bible", .4, fit)]
check("Reading: h .4 near range over fit seeds", "+25% to +45%", f"{min(h4):+.0%} to {max(h4):+.0%}")
# .06 and .08 are settings of the two scripts, T551's recorded in its json
check("F628 run-together rate, T551", .08, R["settings"]["f"])

print("| Number | Logged | Replayed | Match |\n|---|---|---|---|")
for r in rows: print("| " + " | ".join(str(c).replace("|", "\\|") for c in r) + " |")
with open("results/t1082/numbers.csv", "w", newline="") as f:
    csv.writer(f, lineterminator="\n").writerows([("number", "logged", "replayed", "match"), *rows])
print("differ:", bad or "none")
