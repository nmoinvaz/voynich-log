"""T629. Measure partner excess in frequency bands and count partner-only types."""
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path
from statistics import mean

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t282_sheets import load, sheets, MINW
from t292_singulion import analyse
from t301_partner_d2 import D2
from t629_controls import books


def credits(words):
    """Each word confined to two leaves contributes one across occupied page pairs."""
    seen = defaultdict(set)
    for pg, tokens in words.items():
        for w in tokens:
            seen[w].add(pg)
    credit = Counter()
    for pages in seen.values():
        leaves = sorted({p[0] for p in pages})
        if len(leaves) == 2:
            a, b = [[p for p in pages if p[0] == leaf] for leaf in leaves]
            for x, y in product(a, b):
                credit[x, y] += 1 / (len(a) * len(b))
    return credit


def fixture():
    pages = {(1, "r"): ["ab", "ab", "abc"], (1, "v"): ["ab"],
             (2, "r"): ["ab", "abc"], (3, "v"): ["abc"]}
    if "--mutate=third-leaf" in sys.argv:
        pages[3, "v"].clear()
    if credits(pages) != {((1, "r"), (2, "r")): .5, ((1, "v"), (2, "r")): .5}:
        raise SystemExit("Partner-only type fixture failed")


def excess(words, keep, langs, pos, sh, band=None):
    freq = Counter((langs[k], w) for k in words for w in words[k])
    subset = {k: [w for w in words[k] if band is None or band[0] <= freq[langs[k], w] <= band[1]]
              for k in keep}
    # Check eligibility on full pages. Only the distance sees filtered words.
    valid = {k: words[k] for k in keep if subset[k]}
    chosen = [row for row in sh if all(k in valid for k in row[2:])]
    dist = D2({L: [subset[k] for k in valid if langs[k] == L] for L in "AB"})
    filtered = {id(words[k]): subset[k] for k in valid}

    def metric(lang, a, b):
        return dist(lang, filtered[id(a)], filtered[id(b)])

    rows = analyse(valid, langs, pos, chosen, metric)
    return rows


def baseline(book, ctx, expected):
    rows = excess(book, *ctx)
    value = mean(row["x"] for row in rows)
    print(f"Whole vocabulary {value:.4f} expected {expected:.2f}", flush=True, file=sys.stderr)
    if round(value, 2) != expected:
        raise SystemExit("Whole vocabulary control failed")
    return rows


def partner_only(book, keep, langs, pos, sh):
    credit = credits(book)
    same = {frozenset((a, b)) for _, _, *pages in sh for a, b in combinations(pages, 2)}
    curve = defaultdict(lambda: defaultdict(list))
    pools = defaultdict(list)
    for k in keep:
        pools[pos[k][0], langs[k]].append(k)

    def gap(a, b):
        return abs(pos[a][1] - pos[b][1])

    def value(a, b):
        return credit[min(a, b), max(a, b)]

    for key, pages in pools.items():
        for a, b in combinations(pages, 2):
            if frozenset((a, b)) not in same:
                curve[key][gap(a, b)].append(value(a, b))

    groups = defaultdict(list)
    for _, lang, a, b, c, d in sh:
        key = pos[a][0], lang
        if curve[key]:
            groups[key].append(((a, b), (c, d)))

    counts, predictions = {}, {}
    for key, pairs in groups.items():
        grid = {d: mean(v) for d, v in curve[key].items()}
        for (left, _), (_, right) in product(pairs, repeat=2):
            counts[left, right] = sum(value(a, b) for a, b in product(left, right))
            predictions[left, right] = sum(grid[min(grid, key=lambda x: (abs(x - gap(a, b)), x))]
                                           for a, b in product(left, right))

    keys = [pair for group in groups.values() for pair in group]
    obs = sum(counts[k] for k in keys)
    pred = sum(predictions[k] for k in keys)
    rng = random.Random(629)
    raw, over = [], 0
    for _ in range(1000):
        shuffled = []
        for pairs in groups.values():
            left, right = zip(*pairs)
            partners = list(right)
            rng.shuffle(partners)
            shuffled.extend(zip(left, partners))
        raw.append(sum(counts[k] for k in shuffled))
        residual = raw[-1] - sum(predictions[k] for k in shuffled)
        over += residual >= obs - pred - 1e-10
    return obs, pred, mean(raw), (over + 1) / 1001


def report(name, book, ctx, rows):
    scores = []
    for band in [(1, 2), (3, 9), (10, 49), (50, float("inf"))]:
        selected = excess(book, *ctx, band)
        scores.append((mean(r["x"] for r in selected), len(selected)))
    total = sum(max(0, -x) for x, _ in scores)
    shares = [max(0, -x) / total if total else 0 for x, _ in scores]
    rare, common = sum(shares[:2]), shares[-1]
    obs, pred, shuffled, p = partner_only(book, *ctx)
    copied = rare >= .5 and obs > pred and p < .01
    label = "copied words" if copied else "shared mix" if common >= .5 else "mixed"
    bands = " | ".join(f"{x:+.2f} ({n})" for x, n in scores)
    print(f"| {name} | {mean(r['x'] for r in rows):+.2f} | {bands} | {rare:.3f} | {common:.3f} | "
          f"{obs:.0f} | {pred:.2f} | {shuffled:.2f} | {p:.4f} | {label} |", flush=True)
    return copied


def main():
    fixture()
    repo = Path(sys.argv[1])
    words, info, order, pos = load(repo)
    langs = {k: info[k].get("L", "?") for k in words}
    keep = [k for k in order if len(words[k]) >= MINW and langs[k] in "AB"]
    sh = sheets(words, info, pos, langs)
    ctx = keep, langs, pos, sh
    real = baseline(words, ctx, -12.12)
    if "--baseline-groups" in sys.argv:
        return by_hand(real, info, *ctx)
    print("# T629 · Words on partner leaves\n")
    print(f"Whole-vocabulary check on {len(real)} sheets passed at {mean(r['x'] for r in real):+.2f}.")
    print("Band entries give mean excess and eligible sheet count. Negative means closer. "
          "The [plan](plan.md) defines the normalized shares and residual test.\n")
    print("| Book | Full | 1–2 | 3–9 | 10–49 | 50+ | Rare share | Common share | "
          "Exclusive types | Predicted | Shuffle mean | Residual p | Reading |")
    print("|---|" + "---:|" * 11 + "---|", flush=True)
    expected = {21: -10.88, 22: -12.19, 23: -9.25, 24: -15.91, 25: -10.21}
    hits = 0
    for seed, book in books(repo, words, info, order, pos, keep):
        rows = baseline(book, ctx, expected[seed])
        hits += report(f"T303 seed {seed}", book, ctx, rows)
    if hits < 3:
        print(f"\n**Control failed.** Only {hits} of five known self-copy books met the copied-words rule. "
              "The manuscript band and exclusive-type tests were withheld.")
        raise SystemExit("Self-copying control failed")
    report("Voynich", words, ctx, real)
    by_hand(real, info, *ctx)


def by_hand(real, info, keep, langs, pos, sh):
    # T292 skips any quire and language with no comparison pair outside a sheet.
    pages = Counter((pos[k][0], langs[k]) for k in keep)
    eligible = [row for row in sh if pages[pos[row[2]][0], row[1]] > 4]
    if len(eligible) != len(real):
        raise ValueError("Some sheets lack comparison pairs")
    groups = defaultdict(list)
    for (_, lang, *pages), row in zip(eligible, real):
        if lang != row["L"]:
            raise ValueError("Section mismatch")
        groups[f"Section {lang}"].append(row["x"])
        hands = sorted({info[k].get("H", "?") for k in pages})
        groups["Hand " + "/".join(hands)].append(row["x"])
    print("\n| Group | Sheets | Whole excess |\n|---|---:|---:|")
    for key, v in sorted(groups.items()):
        print(f"| {key} | {len(v)} | {mean(v):+.2f} |")


if __name__ == "__main__":
    main()
