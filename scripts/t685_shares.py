"""Exact conditional opening shares and sensitivity to a fixed change by hand."""
from collections import defaultdict
from contextlib import redirect_stdout
from fractions import Fraction
from io import StringIO
from itertools import product
from math import sqrt
from pathlib import Path
from random import Random
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t632_shares as shares
import t668_hands as hands
from t636_roles import row, table

ROOT = Path(__file__).resolve().parents[1] / "results"
GLYPHS = shares.GLYPHS
HANDS = tuple("12345")
ALPHA = Fraction(1, 100)


def prior():
    totals = {}
    for line in (ROOT / "t632/t632.md").read_text().splitlines():
        fields = [v.strip() for v in line.split("|")[1:-1]]
        if len(fields) == 8 and fields[1] == "Paragraph later":
            lang, _, g, name, counts, _, expected, _ = fields
            hits, n = map(int, counts.split("/"))
            totals[name, lang, g] = hits, n, expected
    return totals


def collect(path, name, lookup, reference):
    paragraphs = hands.paragraphs(path)
    data = list(shares.load(path))
    estimates = shares.expected(data)
    for lang in "AB":
        for g in GLYPHS:
            stats = estimates[lang, "Paragraph later", g]
            _, n, expected = reference[name, lang, g]
            if n != stats["total"] or f"{float(stats['mu']/n):.3%}" != expected:
                raise ValueError("T632 eligible inventory differs")
    by = defaultdict(list)
    index = 0
    for text, page, _, language in paragraphs:
        hand = lookup[page].get("H", "?")
        for i in range(len(text)):
            lg, kind, own, _, words = data[index]
            index += 1
            if lg != language or (kind == "first") != (i == 0):
                raise ValueError("paragraph boundaries differ")
            if name == "ZL3b" and own != hand and (page, own, hand) != ("f115r", "@", "?"):
                raise ValueError("page assignment differs")
            if i:
                by[hand].append(tuple(w[0] for w in words))
    if index != len(data) or set(by)-set(HANDS)-{"?"}:
        raise ValueError("unexpected lines or hand")
    earlier = (ROOT / "t668/t668.md").read_text().split(f"## {name}: pairs")[1].split("##")[0]
    for line in earlier.splitlines():
        cells = [v.strip() for v in line.split("|")[1:-1]]
        if cells and cells[0] in HANDS and len(by[cells[0]]) != int(cells[3]):
            raise ValueError("T668 later-line count differs")
    return by, estimates


def distribution(lines, g):
    # The polynomial for a line has one term per possible opening position.
    mass = [1]
    mu = var = Fraction()
    tokens = 0
    for line in lines:
        p, v = shares.moments(line, g)
        mu += p
        var += v
        count = line.count(g)
        tokens += count
        if not count:
            continue
        hit, miss = p.numerator, p.denominator-p.numerator
        mass = [miss*a+hit*b for a, b in zip(mass+[0], [0]+mass)]
    n = sum(mass)
    mean = Fraction(sum(i*c for i, c in enumerate(mass)), n)
    second = Fraction(sum(i*i*c for i, c in enumerate(mass)), n)
    if mu != mean or var != second-mean*mean:
        raise ValueError("exact moments differ")
    cumulative = []
    running = 0
    for c in mass:
        running += c
        cumulative.append(running if g == "ch" else n-running+c)
    return tokens, mu, var, cumulative, n


def plant(base, g, shift, rng, mutate=False):
    up = shift > 0
    eligible = [i for i, line in enumerate(base) if (line[0] == g) != up and
                any((word == g) == up for word in line[1:])]
    if len(eligible) < abs(shift):
        return None
    changed = list(base)
    for i in rng.sample(eligible, abs(shift)):
        w = list(base[i])
        j = rng.choice([j for j in range(1, len(w)) if (w[j] == g) == up])
        w[j], w[0] = w[0], w[j]
        if mutate:
            w.pop()
        if sorted(w) != sorted(base[i]):
            raise ValueError("line inventory changed")
        changed[i] = w
    out = sum(w[0] == g for w in changed)
    if out != sum(w[0] == g for w in base)+shift:
        raise ValueError("wrong shift")
    return out


def call(rows):
    active = [p for _, ok, p in rows if ok]
    if len(active) < 2:
        return "untestable"
    low = sum(p < ALPHA for p in active)
    if low == len(active):
        return "shared"
    if low == 1 and all(p < ALPHA or p > Fraction(1, 20) for p in active):
        return "one hand's"
    return "mixed"


def fixtures(mutation):
    shares.check_line(["y", "y", "ch"], mutation == "moments")
    lines = [("y", "y", "t"), ("ch", "ch"), ("t", "y", "ch"), ("q",)]
    for g in GLYPHS:
        _, _, _, tails, n = distribution(lines, g)
        brute = [choice.count(g) for choice in product(*lines)]
        for i, count in enumerate(tails):
            hits = sum(v <= i if g == "ch" else v >= i for v in brute)
            if Fraction(count, n) != Fraction(hits, len(brute)):
                raise ValueError("inclusive tail differs")
    rng = Random(685)
    if (plant(lines, "y", 1, rng, mutation == "plant") != 2 or
            plant(lines, "ch", -1, rng) is not None or
            plant([("ch", "y")], "ch", -1, rng) != 0):
        raise ValueError("toy shift failed")
    cells = [("1", True, .001), ("2", mutation == "decision", .6)]
    if call(cells) != "untestable":
        raise ValueError("untestable hand included")
    for p, label in [(.001, "shared"), (ALPHA, "mixed"), (Fraction(1, 20), "mixed"), (.1, "one hand's")]:
        if call(cells+[("3", True, p)]) != label:
            raise ValueError("decision boundary differs")


def gate_cell(lines, g, delta, trial_rows, key):
    tokens, mu, var, tails, n = distribution(lines, g)
    shift = int(abs(delta)*tokens+Fraction(1, 2))*(1 if delta > 0 else -1)
    rng = Random(685)
    detected = false = completed = 0
    inventory = [sorted(line) for line in lines]
    for i in range(20):
        base = []
        for source in inventory:
            line = source.copy()
            idx = rng.randrange(len(line))
            line[0], line[idx] = line[idx], line[0]
            base.append(line)
        before = sum(w[0] == g for w in base)
        after = plant(base, g, shift, rng)
        p = Fraction(tails[before], n)
        false += p < ALPHA
        q = None if after is None else Fraction(tails[after], n)
        if q is not None:
            completed += 1
            detected += q < ALPHA
        trial_rows.append((*key, i+1, before, f"{float(p):.7g}", after if after is not None else "—",
                           "—" if q is None else f"{float(q):.7g}"))
    ok = bool(tokens and var and detected >= 16)
    # Every intervening count is attainable by a single exchange per changed line.
    probs = []
    for step in (0, shift):
        prob = 0
        for i, tail in enumerate(tails):
            weight = tail-(tails[i-1] if i else 0) if g == "ch" else tail-(tails[i+1] if i+1 < len(tails) else 0)
            if 0 <= i+step < len(tails) and 0 < 100*tails[i+step] < n:
                prob += weight
        probs.append(prob/n)
    row(*key, len(lines), tokens, f"{float(mu):.5f}", f"{sqrt(var):.5f}", shift,
        completed, detected, false, *(f"{p:.7%}" for p in probs), "testable" if ok else "untestable")
    return ok, tokens, mu, var, tails, n


def gate(data, expected, reference):
    table("Pooled ZL calibration", "Glyph Tokens Published-opens Exact-mean Half-difference")
    delta = {}
    for g in GLYPHS:
        tokens = sum(reference["ZL3b", lg, g][1] for lg in "AB")
        opens = sum(reference["ZL3b", lg, g][0] for lg in "AB")
        mu = sum(expected[lg, "Paragraph later", g]["mu"] for lg in "AB")
        delta[g] = (opens-mu)/(2*tokens)
        row(g, tokens, opens, f"{float(mu):.5f}", f"{float(delta[g]):+.6%}")
    print("\n## Exclusions\n")
    for name, groups in data.items():
        print(f"{name} excludes {len(groups['?'])} later lines without a hand.\n")
    table("Power gate", "Reading Hand Glyph Lines Tokens Mean SD Shift Completed Detected False Exact-false Exact-detection Gate")
    results, trials = {}, []
    for name, groups in data.items():
        for hand in HANDS:
            if not groups[hand]:
                for g in GLYPHS:
                    row(name, hand, g, 0, 0, "—", "—", "—", "—", "—", "—", "—", "—", "untestable")
                continue
            for g in GLYPHS:
                key = name, hand, g
                results[key] = gate_cell(groups[hand], g, delta[g], trials, key)
    table("All shuffled counts", "Reading Hand Glyph Trial Base Base-p Planted Planted-p")
    for values in trials:
        row(*values)
    return results


def score(data, results, ref, mutation):
    print("# T685 · Observed later-line shares")
    table("Hand comparisons", "Reading Hand Initial Lines Opens Tokens Share Expected Expected-share z Exact-tail Testable")
    decisions = defaultdict(list)
    for name, groups in data.items():
        for g in GLYPHS:
            total = sum(line[0] == g for lines in groups.values() for line in lines)
            if total + int(mutation == "pooled") != sum(ref[name, lg, g][0] for lg in "AB"):
                raise ValueError("pooled count differs from T632")
        for h in HANDS:
            for g in GLYPHS:
                if not groups[h]:
                    row(name, h, g, 0, "—", 0, "—", "—", "—", "—", "—", "no")
                    continue
                ok, tokens, mu, var, tails, n = results[name, h, g]
                count = sum(line[0] == g for line in groups[h])
                p = Fraction(tails[count], n)
                direction = count < mu if g == "ch" else count > mu
                if p < ALPHA and not direction:
                    raise ValueError("wrong tail")
                z = f"{float(count-mu)/sqrt(var):+.3f}" if var else "—"
                row(name, h, g, len(groups[h]), count, tokens, f"{count/tokens:.4%}" if tokens else "—",
                    f"{float(mu):.5f}", f"{float(mu/tokens):.4%}" if tokens else "—",
                    z, f"{float(p):.7g}", "yes" if ok else "no")
                decisions[name, g].append((h, ok, p))
    table("Verdicts", "Reading Glyph Testable Predicted-at-.01 Result")
    for (name, g), samples in decisions.items():
        active = [h for h, ok, _ in samples if ok]
        hits = [h for h, ok, p in samples if ok and p < ALPHA]
        row(name, g, ", ".join(active) or "—", ", ".join(hits) or "—", call(samples))


def main(repo, dl, mode, mutation):
    fixtures(mutation)
    shares.old.vx.setup(repo, dl)
    folder = repo / "voynich_20261028/data"
    headers = shares.headers(folder / "ZL3b-n.txt")
    if mutation == "hand":
        headers = {k: dict(v, H="1") for k, v in headers.items()}
    ref = prior()
    data, expected = {}, {}
    for name in hands.READINGS:
        data[name], expected[name] = collect(folder / f"{name}-n.txt", name, headers, ref)
    output = StringIO()
    with redirect_stdout(output):
        print("# T685 · Opening controls by hand")
        results = gate(data, expected["ZL3b"], ref)
    if mode == "gate":
        print(output.getvalue(), end="")
    elif mode == "score":
        if output.getvalue() != (ROOT / "t685/gate.md").read_text():
            raise ValueError("committed gate differs")
        score(data, results, ref, mutation)
    else:
        raise ValueError("expected gate or score")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[4]), sys.argv[5],
         next((x.split("=")[1] for x in sys.argv if x.startswith("--mutate=")), ""))
