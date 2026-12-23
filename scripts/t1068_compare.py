"""T1068: compare the replay with results/t507 and with the F578 numbers. Usage: t1068_compare.py WORKTREE"""
import collections, json, statistics, sys
from pathlib import Path

root = Path(sys.argv[1])
old, new = root / "results/t507", root / "results/t1068/replay/t507"
bad = 0

files = sorted(p.name for p in old.iterdir() if p.name not in ("plan.md", "t507.md"))
same = [f for f in files if (old / f).read_bytes() == (new / f).read_bytes()]
print(f"byte-identical: {len(same)} of {len(files)}")
bad += len(files) - len(same)

logged, replayed = (old / "t507.md").read_text(), (new / "t507.md").read_text()
prefix = logged.split("\nGraph: ")[0].rstrip("\n") + "\n"
print(f"t507.md generated part identical: {prefix == replayed}")
bad += prefix != replayed

r = json.loads((new / "t507.json").read_text())
med = statistics.median
u = [r["off"]["A"], *(r["grid"][k] for k in ("0.05", "0.1", "0.2", "0.4", "0.8"))]
a, b = r["grid"]["0.4"], r["heldout"]


def stock(x):
    return [med(c) for c in zip(*(s["types"] for s in x))]


words = [w for ln in (new / "common_r020_u040_A_seed455.lines.jsonl").read_text().splitlines() for w in json.loads(ln)]
count = collections.Counter(map(tuple, words))
s455 = sum(n == 1 for n in count.values()) / len(count)

rows = [(f"A singletons at u {k}", want, f"{med(g['singles']):.3f}".lstrip("0")) for k, want, g in
        zip("0 .05 .1 .2 .4 .8".split(), ".518 .561 .576 .622 .686 .757".split(), u)]
rows += [(f"A median misses at u {k}", want, str(g["median"])) for k, want, g in
         zip("0 .05 .1 .2 .4 .8".split(), "3 3 4 6 5 6".split(), u)]
types = [med(g["types"]) for g in u]
rows += [("types per 10k, lowest", "2,621", f"{min(types):,.0f}"),
         ("types per 10k, highest", "5,848", f"{max(types):,.0f}"),
         ("types per 10k at u .4", "4,679", f"{med(a['types']):,.0f}"),
         ("Voynich A singletons", ".688", f"{r['singles']['A']:.3f}".lstrip("0")),
         ("Voynich A types per 10k", "2,966", f"{r['voynich']['A']['types']:,.0f}"),
         ("u with A singletons within 10% and misses <= 4", "none",
          ", ".join(str(k) for k in r["near"] if r["grid"][str(k)]["median"] <= 4) or "none"),
         ("held-out B median misses", "6", str(b["median"])),
         ("held-out B median drift rho", "+0.079", f"{med(b['rho']):+.3f}"),
         ("held-out B seeds with drift matched", "2", str(b["matched"])),
         ("quire stock at u .4 A, first quire", "584", f"{stock(a['stock'])[0]:g}"),
         ("quire stock at u .4 A, last quire", "821", f"{stock(a['stock'])[-1]:g}"),
         ("seed-455 A singletons, recounted from the saved text", ".663", f"{s455:.3f}".lstrip("0")),
         ("verdict", "refuted", r["verdict"])]
log = (new / "t507.log").read_text()
rows += [("u 0 texts identical to T503", "10", "10" if "10 of 10 saved texts byte-identical: pass" in log else "?"),
         ("harness, legality, progressive controls", "pass",
          "pass" if "FAIL" not in log and "Legality, all runs: True" in log else "FAIL")]

print("\n| Number | Logged | Replayed | Match |\n|---|---|---|---|")
for name, want, got in rows:
    bad += want != got
    print(f"| {name} | {want} | {got} | {'yes' if want == got else 'NO'} |")
print(f"\n{sum(w == g for _, w, g in rows)} of {len(rows)} match")
sys.exit(bool(bad))
