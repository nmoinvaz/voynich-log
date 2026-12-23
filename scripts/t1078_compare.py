"""Compare T1078's replay with T530's files and F600. Usage: t1078_compare.py OLD_DIR (git archive of 90fda9a results/t530)"""
import csv, filecmp, hashlib, json, re, statistics, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
old, main, new = Path(sys.argv[1]), root / "results/t530", root / "results/t1078/replay"

names = sorted(p.relative_to(new).as_posix() for p in new.rglob("*") if p.is_file())
print("file | against | byte-identical")
differ = []
for n in names:
    ref, where = (main / n, "main") if (main / n).exists() else (old / n, "90fda9a")
    same = ref.exists() and filecmp.cmp(ref, new / n, shallow=False)
    if not same: differ.append(n)
    if where == "main" and (old / n).exists(): assert filecmp.cmp(main / n, old / n, shallow=False), n
    print(n, where, same, sep=" | ")
missing = sorted({p.relative_to(old).as_posix() for p in old.rglob("*") if p.is_file()} - set(names) - {"plan.md", "TEXTS.md"})
print(f"files {len(names)}, identical {len(names) - len(differ)}, differ {differ}, not replayed {missing}")

lines = lambda p: sorted(p.read_text().splitlines())
print("t530.log sorted lines:", len(lines(main / "t530.log")), "identical", lines(main / "t530.log") == lines(new / "t530.log"))
text = lambda p: re.findall(r">([^<>]+)</", p.read_text())
a, b = text(main / "t530.svg"), text(new / "t530.svg")
print("t530.svg texts:", len(a), len(b), "only old", [x for x in a if x not in b], "only new", [x for x in b if x not in a])
marks = lambda p: re.findall(r"section [AB], seed \d+: [-+.\d]+", p.read_text())
print("t530.svg mark values:", len(marks(main / "t530.svg")), "identical", marks(main / "t530.svg") == marks(new / "t530.svg"))

res = json.loads((new / "t530.json").read_text())
runs, V = res["runs"], res["voynich"]
five = lambda a, L: [runs[f"{a}|{L}|{s}"] for s in range(590, 595)]
med = lambda a, L, f: statistics.median(map(f, five(a, L)))
edge, drift = (lambda x: x["gates"]["edge"]), (lambda x: x["t448"]["drift"][0])
print("\nF600 quantity | A | B")


def row(name, f): print(name, f("A"), f("B"), sep=" | ")


row("drift matched", lambda L: res["drift_matched"]["t530"][L])
row("median drift rho", lambda L: f"{med('t530', L, drift):+.3f}")
row("Voynich drift rho", lambda L: f"{V[L]['t448']['drift'][0]:+.3f}")
row("median edge excess", lambda L: f"{med('t530', L, edge):.3f}")
row("Voynich edge excess", lambda L: f"{V[L]['gates']['edge']:.3f}")
row("r 0 edge excess", lambda L: f"{med('r0', L, edge):.3f}")
row("edge change against r 0", lambda L: f"{res['edge_change']['t530'][L]:+.1%}")
row("T522 edge change", lambda L: f"{res['edge_change']['t522'][L]:+.1%}")
row("median split", lambda L: f"{med('t530', L, lambda x: x['split']):.1%}")
row("median near-repeat", lambda L: f"{med('t530', L, lambda x: x['near']):+.1%}")
row("traits missed, range and median", lambda L: (lambda m: f"{min(m)}-{max(m)} ({statistics.median(m)})")(
    [sum(not v for v in x["match"].values()) for x in five("t530", L)]))
row("missed traits per seed", lambda L: "; ".join(",".join(k for k, v in x["match"].items() if not v) for x in five("t530", L)))
row("T448 edge trait matched", lambda L: sum(x["match"]["edge"] for x in five("t530", L)))
row("share of draws stuck", lambda L: f"{sum(x['stuck'] for x in five('t530', L)) / sum(x['tried'] for x in five('t530', L)):.1%}")
print("lowest recovery", f"{min(x['recovered'] for x in runs.values()):.2%}", "texts", len(runs))
print("edge-changed entries, t530", sum(x["edges_changed"] for L in "AB" for x in five("t530", L)), "shared", sum(x["shared"] for x in runs.values()))
print("T522 B 540 reproduced", res["reproduced"], "verdict", res["verdict"])

sums = root / "results/t1078/replay_sha256.txt"
sums.write_text("".join(f"{hashlib.sha256((new / n).read_bytes()).hexdigest()}  {n}\n" for n in names if "r000_" in n or n.startswith("t522_arm/")))


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{path}/{i}")
    else: yield path.lstrip("/"), x


was, now = dict(leaves(json.loads((main / "t530.json").read_text()))), dict(leaves(res))
keys = list(was) + [k for k in now if k not in was]
with open(root / "results/t1078/numbers.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["t530.json path", "T530", "replay", "equal"])
    w.writerows([k, was.get(k), now.get(k), was.get(k) == now.get(k)] for k in keys)
number = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
print(f"t530.json values {len(keys)}, numbers {sum(number(was.get(k)) for k in keys)}, unequal {sum(was.get(k) != now.get(k) for k in keys)}")
print("unrounded Voynich drift rho", V["A"]["t448"]["drift"][0], V["B"]["t448"]["drift"][0])
