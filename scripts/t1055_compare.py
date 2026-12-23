"""Compares T503's committed results with the replay and checks F570. Usage: PYTHONHASHSEED=0 t1055_compare.py REPO BIBLES WORK DL"""
import json, re, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t503_sheet_common as S  # noqa: E402

W = Path(__file__).resolve().parent.parent
OLD, NEW = W / "results/t503", W / "results/t1055/replay/t503"
NUM = re.compile(r"(?<![\w.])[-+]?\d[\d,]*(?:\.\d+)?")
med = statistics.median


def leaves(x):
    if isinstance(x, dict): return sum(map(leaves, x.values()))
    if isinstance(x, list): return sum(map(leaves, x))
    return int(isinstance(x, (int, float)) and not isinstance(x, bool))


def count(name, text):
    if name.endswith(".json"): return leaves(json.loads(text))
    if name.endswith(".jsonl"): return 0
    return len(NUM.findall(text))


print("| File | Numbers compared | Result |\n|---|---:|---|")
for old in sorted(OLD.iterdir()):
    if old.name == "plan.md": continue
    a, b = old.read_bytes(), (NEW / old.name).read_bytes()
    n = f"{count(old.name, a.decode()):,}"
    if a == b:
        res = "byte-identical"
    elif old.name == "t503.md":
        head = a.startswith(b)
        n = f"{count(old.name, b.decode()):,}"
        res = ("generated part byte-identical; the old file adds a hand-written section after it" if head else "DIFFERS")
    elif old.name.endswith(".svg"):
        x, y = a.decode().splitlines(), b.decode().splitlines()
        d = [(i, p, q) for i, (p, q) in enumerate(zip(x, y), 1) if p != q]
        ok = len(x) == len(y) and len(d) == 1 and "seeds 455-459  ·" in d[0][1]
        n = f"{count(old.name, chr(10).join(l for l in x if 'seeds 455-459  ·' not in l)):,}"
        res = f"only the host footnote differs (line {d[0][0]})" if ok else "DIFFERS"
    else:
        res = "DIFFERS"
    if old.name.endswith(".jsonl"):
        n = f"{a.count(10):,} lines of text"
    print(f"| `{old.name}` | {n} | {res} |")

R = json.load(open(NEW / "t503.json"))
quires = (NEW / "quires.md").read_text().split("\nB:")[0]
q = [r for r in re.findall(r"^\| (\d+) \| (\d+) \| ([\d.]+) \|", quires, re.M)]
S.mx.setup(sys.argv[1], sys.argv[4])
V, G, A, B, T = R["voynich"], R["grid"], R["grid"]["0.2"], R["heldout"], R["gates"]
TB = R["heldout_traits"]
missB = [S.T4.misses(dict(x), V["B"]) for x in TB]
timm = re.search(r"Timm misses (\d+) in A and (\d+) in B", (NEW / "t503.md").read_text())
ctl = re.search(r"5\. .*: pass$", (NEW / "t503.md").read_text(), re.M)
last = " / ".join(str(med(c)) for c in zip(*A["parts"]))
first = re.search(r"First sheet, distinct parts: A: ([\d /]+);", (NEW / "t503.md").read_text())[1]
missed = lambda g: sorted(k for k, v in g["missed"].items() if v >= 3)

rows = [
    ("chosen r", "0.2", str(R["chosen"])),
    ("A drift rho / Voynich A", "+.321 / +.267", f"{med(A['rho']):+.3f} / {V['A']['drift'][0]:+.3f}"),
    ("B drift rho, held out / Voynich B", "+.216 / +.255", f"{med(B['rho']):+.3f} / {V['B']['drift'][0]:+.3f}"),
    ("seeds matching drift, A and B", "all", f"{A['matched']} of 5, {B['matched']} of 5"),
    ("types per 10k, r .2 A / B", "2,621 / 2,567", f"{med(A['types']):,.0f} / {med(B['types']):,.0f}"),
    ("types per 10k, Voynich A / B", "2,966 / 2,307", f"{V['A']['types']:,.0f} / {V['B']['types']:,.0f}"),
    ("traits missed of 12, A / B", "3 / 1", f"{A['median']} / {B['median']}"),
    ("singletons A, model / Voynich", ".540 / .688", f"{T['r = 0.2 A']['singles']:.3f} / {T['Voynich A']['singles']:.3f}"),
    ("singletons B, model / Voynich", ".393 / .679", f"{T['r = 0.2 B']['singles']:.3f} / {T['Voynich B']['singles']:.3f}"),
    ("edge excess A / B (bits)", ".173 / .227", f"{T['r = 0.2 A']['excess']:.3f} / {T['r = 0.2 B']['excess']:.3f}"),
    ("h2 A / B (bits)", "2.439 / 2.238", f"{T['r = 0.2 A']['h2']:.3f} / {T['r = 0.2 B']['h2']:.3f}"),
    ("A traits missed in at least 3 seeds", "near-repeats, word-pair MI (also R_last in t503.md)", ", ".join(missed(A))),
    ("B traits missed in at least 3 seeds", "near-repeats", ", ".join(missed(B))),
    ("last A sheet parts / first sheet", "7/18/32 of 11/39/72", f"{last} of {first.strip()}"),
    ("types per first 1,000 tokens of a quire, T503", "~590 to 487", f"{float(q[0][2]):g} to {float(q[-1][2]):g}"),
    ("Timm misses A / B", "7 / 4", f"{timm[1]} / {timm[2]}"),
    ("r = 0 = T467 and weights off = T498, byte-identical", "yes",
     "; ".join(re.findall(r"(\d+ of \d+)(?= saved texts byte-identical)", (NEW / "t503.md").read_text()))),
    ("progressive control", "passes", "passes" if ctl else "FAILS"),
    ("B seeds 455 / 457 misses", "[near] / [wordmi, near]",
     f"[{', '.join(missB[0])}] / [{', '.join(missB[2])}]"),
    ("r .1 and r .4 median misses on A", "3 / 3", f"{G['0.1']['median']} / {G['0.4']['median']}"),
    ("lowest B seed drift rho", "+.103", f"{min(B['rho']):+.3f}"),
    ("verdict", "favored", R["verdict"]),
]
print("\n| F570 quantity | Ledger | Replay |\n|---|---|---|")
for r in rows: print("| " + " | ".join(r) + " |")
