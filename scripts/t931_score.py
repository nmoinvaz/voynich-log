"""Compare the two filters on the same later lines after the committed gate."""
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
import csv
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t931_gate import decision, gate, later, measure, old, require, save, source


def verify_slots(key, sample, changes, result):
    # Reconstruct openings from ordinal edits and compute moments grouped by length.
    blocks, _, native = sample
    totals, starts = Counter(), Counter()
    counts = defaultdict(Counter)
    for j, (block, original) in enumerate(zip(blocks, native, strict=True), 1):
        for i, (line, (first, slot, _)) in enumerate(zip(block, original, strict=True), 1):
            slot = changes.pop((j, i), slot)
            if first or not slot:
                continue
            words = line[1][slot-1:]
            starts[words[0][0]] += 1
            freq = Counter(w[0] for w in words)
            totals.update(freq)
            for g, k in freq.items():
                counts[g][len(words), k] += 1
    require(not changes and set(result) == {g for g in totals if totals[g] >= 100}, key + " slots")
    for g, (cell, observed) in result.items():
        mu = sum(Fraction(n*k, length) for (length, k), n in counts[g].items())
        var = mu - sum(Fraction(n*k*k, length**2) for (length, k), n in counts[g].items())
        require((starts[g], totals[g], mu, var) == (observed, cell.total, cell.mu, cell.var),
                key + " independent moments " + g)
        for high in (False, True):
            ratio_ok = 5*observed >= 12*mu if high else 5*observed <= 2*mu
            require(cell.hit(observed, high) == (ratio_ok and var > 0 and (observed-mu)**2 >= 25*var),
                    key + " independent call " + g)


def fields(entry):
    if entry is None:
        return [""]*6 + ["out"]*3
    c, n = entry
    ratio = "high" if n >= c.target(True) else "low" if n <= c.target(False) else "-"
    sd = "-"
    if c.var > 0 and (n-c.mu)**2 >= 25*c.var:
        sd = "high" if n > c.mu else "low"
    call = "high" if c.hit(n, True) else "low" if c.hit(n, False) else "-"
    return [c.total, n, f"{float(c.mu):.6f}", f"{float(c.var):.6f}",
            f"{float(n/c.mu):.6f}", f"{c.z(n):+.6f}", ratio, sd, call]


def summary(cells):
    low, high = [sorted(g for g, (c, n) in cells.items() if c.hit(n, h)) for h in (False, True)]
    return len(cells), " ".join(low), " ".join(high), int(bool(low and high))


def score():
    native, samples = gate(verify=True)
    edits = defaultdict(dict)
    with (source.OUT / "changes.csv").open() as f:
        for r in csv.DictReader(f):
            edits[r["id"]][int(r["block"]), int(r["line"])] = int(r["own_slot"])
    rows, witnesses, changes = [], [], []
    for key, sample in samples.items():
        before = old.subset(native[key], False)
        after = later(sample)
        pooled, own = measure(before), measure(after)
        verify_slots(key, sample, edits[key], own)
        witnesses.append((key, len(before), *summary(pooled), len(after), *summary(own)))
        for g in sorted(pooled.keys() | own.keys()):
            a, b = fields(pooled.get(g)), fields(own.get(g))
            rows.append((key, g, *a, *b))
            if a[-3:] != b[-3:]:
                changes.append((key, g, *a[-3:], *b[-3:]))
    require(sum(r[5] for r in witnesses) == 0 and sum(r[2] for r in witnesses) == 420, "native")
    header = "tokens open expected variance ratio z ratio_bar sd_bar call"
    columns = " ".join(p + "_" + field for p in ("pooled", "own") for field in header.split())
    save("letters", "id letter " + columns, rows)
    save("changes", "id letter pooled_ratio_bar pooled_sd_bar pooled_call own_ratio_bar own_sd_bar own_call", changes)
    save("witnesses", "id pooled_lines pooled_eligible pooled_low pooled_high pooled_both "
         "own_lines own_eligible own_low own_high own_both", witnesses)
    n = sum(r[-1] for r in witnesses)
    save("call", "witnesses both decision", [(len(witnesses), n, decision(n))])
    print(n, decision(n))


if __name__ == "__main__":
    score()
