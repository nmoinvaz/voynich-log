"""T631. Later-line openings tested with T375 and a length-stratified pairing test."""
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
import random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t375_final_forms as t375


def later(lines):
    previous = None
    for row in lines:
        if row[1] == previous and not row[4]:
            yield row
        previous = row[1]


def plant(tokens, rate):
    rows = t375.shuffled(tokens, random.Random(6310))
    rng = random.Random(6311)
    changes = trials = 0
    for i, (rest, g, pos) in enumerate(rows):
        if g == "ch" and pos == "line":
            trials += 1
            if rng.random() < rate:
                rows[i] = (rest, "y", pos)
                changes += 1
    return rows, changes, trials


def end_check(name, lines):
    end = t375.side(t375.tokens(lines, "end"), random.Random(375), 500)
    z = end["z"]["line"]["m"]
    print(f"| {name} | {end['ex']['line'][1]} | {end['ex']['line'][0]['m']:+.3f} | {z:.1f} |", flush=True)
    return round(z, 1) == {"ZL3b": 36.2, "IT2a": 33.9}[name]


def read():
    data = Path(sys.argv[1]) / "voynich_20261028/data"
    return {name: t375.lines(data / f"{name}-n.txt") for name in ("ZL3b", "IT2a")}


if __name__ == "__main__" and "--end" in sys.argv:
    print("# T631 · T375 end control\n")
    print("| Reading | Matched ends | m excess | m z |\n|---|---:|---:|---:|")
    if not all([end_check(name, lines) for name, lines in read().items()]):
        raise SystemExit("T375 end control failed")


def tail(margins, observed):
    """Exact counts by total y-opening hits over independent length strata."""
    weights = [1]
    for n, hits, openings in margins:
        out = [0] * (len(weights) + min(openings, hits))
        for k in range(max(0, openings - n + hits), min(openings, hits) + 1):
            ways = comb(hits, k) * comb(n - hits, openings - k)
            for i, w in enumerate(weights):
                out[i+k] += ways * w
        weights = out
    return sum(weights[observed:]) / sum(weights)


def pairing(tokens):
    vocab = defaultdict(set)
    y = {"in": defaultdict(Counter), "line": defaultdict(Counter)}
    for rest, g, pos in tokens:
        if pos == "in":
            vocab[g].add(rest)
        if g == "y" and pos in y:
            y[pos][len(rest)][rest] += 1
    common = sorted(y["in"].keys() & y["line"].keys())
    n = {p: sum(rows[l].total() for l in common) for p, rows in y.items()}
    if not n["line"]:
        raise ValueError("No matched lengths")
    print("| Position | Matched y | Unmatched y |\n|---|---:|---:|")
    for pos, rows in y.items():
        print(f"| {pos} | {n[pos]} | {sum(c.total() for c in rows.values()) - n[pos]} |")
    candidates = sorted({g for _, g, _ in tokens} - {"y"})
    result = {}
    for g in candidates:
        margins = []
        hits = 0
        reference = 0.
        for length in common:
            a, b = y["line"][length], y["in"][length]
            left = sum(a[r] for r in a if r in vocab[g])
            right = sum(b[r] for r in b if r in vocab[g])
            hits += left
            reference += a.total() * right / b.total()
            margins.append((a.total() + b.total(), left + right, a.total()))
        p = tail(margins, hits)
        result[g] = (hits / n["line"], reference / n["line"], p, min(1., p * len(candidates)))
    return result


def test(name, tokens, control, mutation):
    print(f"\n## {name} {'plant' if control else 'manuscript'}\n", flush=True)
    if control:
        tokens, changes, trials = plant(tokens, 0 if mutation else .3)
        print(f"Changed {changes} of {trials} ch openings to y.\n")
    pairs = pairing(tokens)
    if control:
        a, b, _, p = pairs["ch"]
        if not (a > b and p < .01):
            print(f"\nPlant failed pairing, ch hit shares {a:.4f} and {b:.4f}, adjusted p {p:.6g}.")
            return set()
    result = t375.side(tokens, random.Random(631), 500)
    z = result["z"]["line"]
    ex, n = result["ex"]["line"]
    passed = set()
    print(f"\nT375 matched {n} openings.\n")
    print("| Glyph | Excess | z | Opening hits | In-line hits | Raw p | Adjusted p |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    print(f"| y | {ex['y']:+.5f} | {z['y']:+.3f} | — | — | — | — |")
    for g, (a, b, raw, adj) in pairs.items():
        print(f"| {g} | {ex[g]:+.5f} | {z[g]:+.3f} | {a:.4%} | {b:.4%} | {raw:.6g} | {adj:.6g} |")
        if z["y"] >= 5 and z[g] <= -5 and a > b and adj < .01:
            passed.add(g)
    print("\nQualifying glyphs are " + (", ".join(sorted(passed)) or "absent") + ".", flush=True)
    return passed


def main():
    # With one draw from each of {hit, miss} and {hit, hit, miss}, two hits occur in 2 of 6 draws.
    if tail([(2, 1, 1), (3, 2, 1)], 2) != 2 / 6:
        raise ValueError("Enumerated pairing check failed")
    end = Path(__file__).resolve().parents[1] / "results/t631/end.md"
    checks = ("| ZL3b | 2581 | +0.142 | 36.2 |", "| IT2a | 2588 | +0.152 | 33.9 |")
    if not all(row in end.read_text().splitlines() for row in checks):
        raise SystemExit("Run --end first and verify both controls")
    print("# T631 · Later lines")
    samples = {name: t375.tokens(later(lines), "start") for name, lines in read().items()}
    mutation = "--mutate=drop-plant" in sys.argv
    gates = [test(name, tokens, True, mutation) for name, tokens in samples.items()]
    if not all("ch" in s for s in gates):
        raise SystemExit("Plant failed. No manuscript start scores.")
    results = [test(name, tokens, False, False) for name, tokens in samples.items()]
    both = set.intersection(*results)
    print("\n" + ("Common candidates include " + ", ".join(sorted(both)) if both else "No form found") + ".")


if __name__ == "__main__" and "--end" not in sys.argv:
    main()
