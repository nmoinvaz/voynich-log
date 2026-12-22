"""T488: gate counts and, exploratory, how far each planted language is from a qualifying tolerance triple.
Usage: t488_diag.py OUTDIR"""
import collections, csv, itertools, json, math, sys
from pathlib import Path
out = Path(sys.argv[1])
TOLS = (.05, .10, .15, .20, .25, .30, .40, .50, .60, .80, 1.0)
LANGS = ("Latin", "Arabic", "Tagalog")
SCHEMES = ("word", "letter", "chunk 1-2", "chunk 2", "chunk 3")

rows = list(csv.DictReader(open(out / "gate_all.tsv"), delimiter="\t"))
print(f"Types gate, {len(rows)} pairs\n\n| scheme | removed, k <= 128 | removed, k <= 16 |\n|---|---:|---:|")


def removed(r, cap):
    k = r["first_passing_k"]
    return k == "none" or (k != "" and int(k) > cap)


for s in SCHEMES + ("all",):
    x = [r for r in rows if s in (r["scheme"], "all")]
    print(f"| {s} | {sum(removed(r, 128) for r in x)} of {len(x)} | {sum(removed(r, 16) for r in x)} of {len(x)} |")
print(f"\nUntestable (under 10,000 units): {sum(r['first_passing_k'] == '' for r in rows)}")
k = collections.Counter(r["first_passing_k"] for r in rows if r["scheme"] == "letter")
print("Smallest passing k for letters:", ", ".join(f"{a}: {b}" for a, b in sorted(k.items(), key=lambda x: (len(x[0]), x[0]))))

c = json.load(open(out / "control.json"))


def survives(r, tol):
    return r["gate"] and r["types_ok"] and all(d <= x for d, x in zip(r["dev"], tol))


count = {t: {L: {s: sum(survives(x[s], t) for x in c[L]) for s in SCHEMES} for L in LANGS}
         for t in itertools.product(TOLS, repeat=3)}
wrong = lambda t, L: max(v for s, v in count[t][L].items() if s != "chunk 2")
print("\nExploratory: each planted language on its own\n\n| language | qualifying triples | most true survivals with wrong <= 4 | "
      "least worst-wrong with true >= 16 (triple) |\n|---|---:|---:|---|")
for L in LANGS:
    q = sum(count[t][L]["chunk 2"] >= 16 and wrong(t, L) <= 4 for t in count)
    most = max(count[t][L]["chunk 2"] for t in count if wrong(t, L) <= 4)
    t = min((t for t in count if count[t][L]["chunk 2"] >= 16), key=lambda t: (wrong(t, L), sum(t)))
    print(f"| {L} | {q} | {most} | {wrong(t, L)} {t} |")

print("\nBand ratios (planted: mean over 20 replicates, B part; sd / mean in brackets)\n\n| text | lag 1 | lags 2-4 | lags 5-10 | types per 10k |\n|---|---:|---:|---:|---:|")
for L in "AB":
    b, n, _ = c["voynich"][L]
    print(f"| Voynich {L} | " + " | ".join(f"{v:.2f}" for v in b) + f" | {n:.0f} |")
for L in LANGS:
    v = list(zip(*[x["b"][0] for x in c[L]]))
    mean = [sum(i) / len(i) for i in v]
    sd = [math.sqrt(sum((a - m) ** 2 for a in i) / len(i)) for i, m in zip(v, mean)]
    print(f"| planted {L} | " + " | ".join(f"{m:.2f} ({s / m:.2f})" for m, s in zip(mean, sd))
          + f" | {sum(x['b'][1] for x in c[L]) / 20:.0f} |")
