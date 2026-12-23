"""T1588: T830's units, gates and controls. Writes call counts only; no per-kind match count leaves it."""
import csv
import itertools
import random
import re
import sys
import time
from math import comb
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1588_load as L

LOADER = ("keep", "join", "space", "drop")
COPIES = 1000
DRAWS = 10000
SHARE = 0.12


def units(reading):
    """(kind, F, plant-eligible) per flip and spread transition, and the left-out counts."""
    pages = L.pages_of(L.raw_pages(reading), LOADER, "skip")
    out, joins, panels = [], 0, 0
    for p, q in zip(pages, pages[1:]):
        if p[1] != q[1]:
            joins += 1
            continue
        a, b = (re.fullmatch(r"f(\d+)([rv])", page[0]) for page in (p, q))
        if not (a and b):
            panels += 1
            continue
        if a[2] == "r" and b[2] == "v" and a[1] == b[1]:
            kind = "flip"
        elif a[2] == "v" and b[2] == "r":
            kind = "spread"
        else:
            raise ValueError(f"neither flip nor spread: {p[0]} {q[0]}")
        eligible = any(len(w) >= 4 for w in p[2]) and bool(q[3])
        out.append((kind, L.match(p[2], q[3]), eligible))
    return out, joins, panels


class Null:
    """Flip-group matches under exchanged labels: hypergeometric draws."""

    def __init__(self, rng):
        self.rng = rng
        self.tables = {}

    def call(self, n_flip, n_spread, x_flip, total):
        """(sign of Delta, p <= .05)"""
        key = (n_flip, n_spread, total)
        if key not in self.tables:
            values = range(max(0, total - n_spread), min(total, n_flip) + 1)
            weights = [comb(n_flip, x) * comb(n_spread, total - x) for x in values]
            self.tables[key] = (values, list(itertools.accumulate(weights)))
        values, cum = self.tables[key]
        observed = x_flip * n_spread - (total - x_flip) * n_flip
        extreme = {x for x in values if abs(x * n_spread - (total - x) * n_flip) >= abs(observed)}
        draws = self.rng.choices(values, cum_weights=cum, k=DRAWS)
        hits = sum(map(extreme.__contains__, draws))
        return (observed > 0) - (observed < 0), (1 + hits) / (DRAWS + 1) <= 0.05


def tally(kinds, matches):
    n_flip = kinds.count("flip")
    x_flip = sum(m for k, m in zip(kinds, matches) if k == "flip")
    return n_flip, len(kinds) - n_flip, x_flip, sum(matches)


def planted(rng, kinds, matches, eligible, side):
    pool = [i for i, k in enumerate(kinds) if k == side and eligible[i] and not matches[i]]
    out = list(matches)
    for i in rng.sample(pool, round(SHARE * kinds.count(side))):
        out[i] = 1
    return out


def rng_for(label):
    return random.Random(f"830:{label}")


def plant_gate(reading, kinds, matches, eligible, side, relabel):
    label = f"{reading}:{'null-' if relabel else ''}plant-{side}"
    rng = rng_for(label)
    null = Null(rng)
    calls = 0
    for _ in range(COPIES):
        labels = rng.sample(kinds, len(kinds)) if relabel else kinds
        sign, called = null.call(*tally(labels, planted(rng, labels, matches, eligible, side)))
        calls += called and sign == (1 if side == "flip" else -1)
    return calls


def scramble_gate(reading, kinds, matches):
    rng = rng_for(f"{reading}:scramble")
    null = Null(rng)
    return sum(null.call(*tally(rng.sample(kinds, len(kinds)), matches))[1] for _ in range(COPIES))


def swap_gate(reading, kinds, matches, eligible):
    rng = rng_for(f"{reading}:swap")
    copy = planted(rng, kinds, matches, eligible, "flip")
    other = ["spread" if k == "flip" else "flip" for k in kinds]
    deltas = []
    for labels in (kinds, other):
        n_flip, n_spread, x_flip, total = tally(labels, copy)
        deltas.append(x_flip / n_flip - (total - x_flip) / n_spread)
    return int(deltas[0] == -deltas[1] and deltas[0] != 0)


def control(label, pool, kinds, plant):
    rng = rng_for(label)
    null = Null(rng)
    matches = [L.match(t[0], t[1]) for t in pool]
    eligible = [any(len(w) >= 4 for w in t[0]) and bool(t[1]) for t in pool]
    calls = 0
    for _ in range(COPIES):
        picked = rng.sample(range(len(pool)), len(kinds))
        drawn = [matches[i] for i in picked]
        if plant:
            drawn = planted(rng, kinds, drawn, [eligible[i] for i in picked], "flip")
        sign, called = null.call(*tally(kinds, drawn))
        calls += called and (not plant or sign == 1)
    return calls


def min_delta(n_flip, n_spread, total):
    """Smallest |Delta| with exact two-sided p <= .05 at this many matches."""
    values = range(max(0, total - n_spread), min(total, n_flip) + 1)
    prob = {x: comb(n_flip, x) * comb(n_spread, total - x) / comb(n_flip + n_spread, total) for x in values}
    delta = {x: abs(x / n_flip - (total - x) / n_spread) for x in values}
    return min(delta[x] for x in values if sum(prob[y] for y in values if delta[y] >= delta[x] - 1e-12) <= 0.05)


def write(path, header, rows):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main(out):
    start = time.monotonic()

    def note(text):
        print(f"{time.monotonic() - start:7.1f}s {text}", file=sys.stderr, flush=True)

    unit_rows, gates, nulls, controls, matches_rows = [], [], [], [], []
    kinds_of = {}
    for reading in L.READINGS:
        rows, joins, panels = units(reading)
        kinds = [k for k, _, _ in rows]
        matches = [m for _, m, _ in rows]
        eligible = [e for _, _, e in rows]
        kinds_of[reading] = kinds
        n_flip, n_spread = kinds.count("flip"), kinds.count("spread")
        unit_rows.append([reading, len(rows), n_flip, n_spread, joins, panels])
        total = sum(matches)
        matches_rows.append([reading, total, f"{min_delta(n_flip, n_spread, total):.4f}"])
        for side in ("flip", "spread"):
            gates.append([reading, f"plant-{side}", len(rows), plant_gate(reading, kinds, matches, eligible, side, False)])
            note(gates[-1])
            nulls.append([reading, f"null-plant-{side}", len(rows), plant_gate(reading, kinds, matches, eligible, side, True)])
            note(nulls[-1])
        gates.append([reading, "scramble", len(rows), scramble_gate(reading, kinds, matches)])
        note(gates[-1])
        gates.append([reading, "swap", len(rows), swap_gate(reading, kinds, matches, eligible)])
        note(gates[-1])
    timm = L.timm_pool()
    books = L.latin_books("strip")
    latin = [t for b in list(books)[:5] for t in L.turns(L.cut(books[b]))]
    for reading in L.READINGS:
        controls.append([f"timm-{reading}", len(timm), control(f"timm-{reading}", timm, kinds_of[reading], False)])
        note(controls[-1])
    alternating = ["flip" if i % 2 == 0 else "spread" for i in range(len(kinds_of["ZL3b"]))]
    for name, plant in (("latin", False), ("latin-flip-plant", True)):
        controls.append([name, len(latin), control(name, latin, alternating, plant)])
        note(controls[-1])
    write(out / "units.csv", ["reading", "units", "flips", "spreads", "quire_joins", "panel_pairs"], unit_rows)
    write(out / "power.csv", ["reading", "matches", "smallest_called_delta"], matches_rows)
    write(out / "gates.csv", ["reading", "gate", "units", "calls"], gates)
    write(out / "gates_null.csv", ["reading", "gate", "units", "calls"], nulls)
    write(out / "controls.csv", ["control", "pool_transitions", "calls_of_1000"], controls)


if __name__ == "__main__":
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else L.ROOT / "results/t1588"
    out.mkdir(parents=True, exist_ok=True)
    main(out)
