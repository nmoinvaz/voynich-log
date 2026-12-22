"""T901. Is the touching-word order in the words or in two glyphs at each edge?

Plan: results/t901/plan.md.
Usage: t901_edges.py DL_DIR OUTDIR gate|score
"""
import collections
import hashlib
import json
import math
import sys
from pathlib import Path
from random import Random

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as t
import t881_order as o

SEED, DRAWS, ALPHA, SMOOTH = 901, 999, .01, 4
SETS, MOST_SHUFFLED, LEAST_PLANTED, MOST_EDGE = 40, 2, 32, 6
WORD, COMMON_SHARE, COMMON, SIGMA = .4, .5, 50, 1.3
BAR_P, BAR_S = .05, .02
NAMES = o.NAMES
ARMS = ("shuffled", "word", "common", "edge")
PARTS = ("all", "A", "B", "one_edit", "rest", "common", "other")
# T881's statistic splits on a per-word flag under these names
FLAGGED = {"common": "free", "other": "held"}


def generator(label):
    return np.random.default_rng(Random(f"{SEED}:{label}").getrandbits(64))


def classes(c, edge):
    """Per word, the class of its first and of its last `edge` glyphs, and how many there are."""
    first, last = {}, {}
    head = np.array([first.setdefault(u[:edge], len(first)) for u in c.words])
    tail = np.array([last.setdefault(u[-edge:], len(last)) for u in c.words])
    return head, tail, len(first), len(last)


class Edges:
    """A corpus with the expected share of each pair read from two glyphs at each edge."""

    def __init__(self, c):
        self.c = c
        self.levels = [classes(c, 1), classes(c, 2)]
        counts = np.bincount(c.w[c.w >= 0], minlength=c.size)
        self.common = np.zeros(c.size, bool)
        self.common[np.argsort(-counts, kind="stable")[:COMMON]] = True
        c.free = self.common

    def shares(self, w, which):
        """Per repeated pair: language, both ids, times touching, times lo first, expected share."""
        c = self.c
        left, right = c.slots[which]
        a, b, language = w[left], w[right], c.language[left]
        lang, lo, hi, n, k = c.terms(w, which)
        repeat = n >= 2
        lang, lo, hi, n, k = lang[repeat], lo[repeat], hi[repeat], n[repeat], k[repeat]
        tables = []
        for head, tail, heads, tails in self.levels:
            count = np.bincount((language * tails + tail[a]) * heads + head[b], minlength=2 * tails * heads)
            count = count.reshape(2, tails, heads)
            tables.append((head, tail, count, count.sum(2), count.sum(1), count.sum((1, 2))))

        def q(x, y, forth, back):
            """The x->y ratio, with this pair's own touching slots taken out."""
            seen = []
            for head, tail, count, rows, columns, total in tables:
                last, first = tail[x], head[y]
                same_last, same_first = tail[y] == last, head[x] == first
                observed = count[lang, last, first] - forth - back * (same_last & same_first)
                row = rows[lang, last] - forth - back * same_last
                column = columns[lang, first] - forth - back * same_first
                seen.append((observed, row * column / np.maximum(total[lang] - n, 1)))
            (o1, e1), (o2, e2) = seen
            return (o2 + SMOOTH * (o1 + .5) / (e1 + .5)) / (e2 + SMOOTH)

        forward, backward = q(lo, hi, k, n - k), q(hi, lo, n - k, k)
        return lang, lo, hi, n, k, forward / (forward + backward)

    def stats(self, w, which, parts):
        """T, S, pairs and adjacencies for each part."""
        lang, lo, hi, n, k, p = self.shares(w, which)
        over = (k - n * p) ** 2 - n * p * (1 - p)
        most = n * (n - 1) / 4
        near = None
        out = []
        for part in parts:
            if part == "all":
                keep = slice(None)
            elif part in ("A", "B"):
                keep = lang == (part == "B")
            elif part in ("common", "other"):
                keep = (self.common[lo] & self.common[hi]) == (part == "common")
            else:
                if near is None:
                    near = np.array([self.c.is_near(a, b) for a, b in zip(lo.tolist(), hi.tolist())], bool)
                keep = near if part == "one_edit" else ~near
            T, scale = over[keep].sum(), most[keep].sum()
            out.append((T, T / scale if scale else 0.0, len(n[keep]), int(n[keep].sum())))
        return out


def summary(real, null, parts):
    result = {}
    for j, part in enumerate(parts):
        T, S, pairs, tokens = real[j]
        Ts = np.array([row[j][0] for row in null])
        result[part] = {
            "p": float((1 + (Ts >= T).sum()) / (len(null) + 1)), "T": float(T), "S": float(S),
            "S_null": float(np.mean([row[j][1] for row in null])),
            "z": float((T - Ts.mean()) / Ts.std()), "pairs": pairs, "adjacencies": tokens,
        }
    return result


def test(e, rng, which="adj", w=None, parts=("all",), plain=True):
    """This statistic and, if plain, T881's, both against the same exchanged copies."""
    c = e.c
    w = c.w if w is None else w
    named = [FLAGGED.get(part, part) for part in parts]
    real = {"edges": e.stats(w, which, parts)}
    if plain:
        real["one_glyph"] = c.stats(w, which, named)[0]
    null = {key: [] for key in real}
    for _ in range(DRAWS):
        x = c.shuffle(rng, w)
        null["edges"].append(e.stats(x, which, parts))
        if plain:
            null["one_glyph"].append(c.stats(x, which, named)[0])
    return {key: summary(real[key], null[key], parts) for key in real}


def drawn(c, rng, weigher):
    """T881's plant: each slot's word drawn from its cell, after the word before it."""
    base = c.shuffle(rng)
    pools = collections.defaultdict(list)
    for i, cell in enumerate(c.frame.tolist()):
        pools[cell].append(base[i])
    pools = {cell: np.array(v) for cell, v in pools.items()}
    weigh = weigher(rng)
    out = base.copy()
    for i, cell in enumerate(c.frame.tolist()):
        pool = pools[cell]
        a = out[i - 1] if i and c.line[i] == c.line[i - 1] else -1
        if a < 0 or len(pool) == 1 or pool[0] < 0:
            out[i] = pool[rng.integers(len(pool))]
            continue
        weight = weigh(a, pool)
        out[i] = pool[rng.choice(len(pool), p=weight / weight.sum())]
    return out


def by_pair(share, among=None):
    """Every pair of words has its own direction, weighted 1 + share against 1 - share."""
    def weigher(rng):
        salt = rng.integers(1, 2**31)

        def weigh(a, pool):
            lo, hi = np.minimum(pool, a), np.maximum(pool, a)
            bit = ((lo * 2654435761 + hi * 40503 + salt) >> 7) & 1
            weight = np.where(np.where(bit == 1, a == lo, a == hi), 1 + share, 1 - share)
            weight[pool == a] = 1
            if among is not None:
                weight[~(among[pool] & among[a])] = 1
            return weight
        return weigh
    return weigher


def by_edges(e):
    """A weight per (last two glyphs, first two glyphs), with no rule naming a word."""
    head, tail, heads, tails = e.levels[1]

    def weigher(rng):
        table = np.exp(SIGMA * rng.standard_normal((tails, heads)))
        return lambda a, pool: table[tail[a], head[pool]]
    return weigher


def edges_of(dl, name):
    return Edges(o.manuscript(dl, name))


def recount(pairs):
    """T and S again from (language, left word, right word), in plain Python."""
    levels = []
    for size in (1, 2):
        seen = collections.Counter((lang, a[-size:], b[:size]) for lang, a, b in pairs)
        rows = collections.Counter((lang, a[-size:]) for lang, a, _ in pairs)
        columns = collections.Counter((lang, b[:size]) for lang, _, b in pairs)
        levels.append((size, seen, rows, columns))
    totals = collections.Counter(lang for lang, _, _ in pairs)
    order = collections.Counter((lang, a, b) for lang, a, b in pairs if a != b)

    def q(lang, x, y, own, n):
        got = []
        for size, seen, rows, columns in levels:
            last, first = x[-size:], y[:size]
            observed = seen[lang, last, first] - sum(m for a, b, m in own if a[-size:] == last and b[:size] == first)
            row = rows[lang, last] - sum(m for a, _, m in own if a[-size:] == last)
            column = columns[lang, first] - sum(m for _, b, m in own if b[:size] == first)
            got.append((observed, row * column / max(totals[lang] - n, 1)))
        (o1, e1), (o2, e2) = got
        return (o2 + SMOOTH * (o1 + .5) / (e1 + .5)) / (e2 + SMOOTH)

    over, most = [], []
    for lang, a, b in sorted({(lang, *sorted((a, b))) for lang, a, b in order}):
        k = order[lang, a, b]
        n = k + order[lang, b, a]
        if n < 2:
            continue
        own = ((a, b, k), (b, a, n - k))
        forward, backward = q(lang, a, b, own, n), q(lang, b, a, own, n)
        p = forward / (forward + backward)
        over.append((k - n * p) ** 2 - n * p * (1 - p))
        most.append(n * (n - 1) / 4)
    T = math.fsum(over)
    return T, T / math.fsum(most)


def agrees(pairs, T, S, label):
    again = recount(pairs)
    o.check(abs(again[0] - T) < 1e-6 and abs(again[1] - S) < 1e-9, f"{label} recount {again} against {T} {S}")


def checks(dl):
    o.parts_checks(dl)
    for name in NAMES:
        e = edges_of(dl, name)
        c = e.c
        w = c.shuffle(generator(f"check:{name}:recount"))
        left, right = c.slots["adj"]
        pairs = [(int(c.language[i]), c.words[w[i]], c.words[w[j]]) for i, j in zip(left.tolist(), right.tolist())]
        T, S, _, _ = e.stats(w, "adj", ("all",))[0]
        agrees(pairs, T, S, name)
        label = f"check:{name}:plant"
        o.check(np.array_equal(drawn(c, generator(label), by_pair(WORD)), o.planted(c, generator(label), WORD)),
                f"{name} word plant differs from T881's")
        print(name, "checks passed", flush=True)


def gate(dl):
    checks(dl)
    result = {"passed": True}
    for name in NAMES:
        e = edges_of(dl, name)
        c = e.c
        weighers = {"word": by_pair(WORD), "common": by_pair(COMMON_SHARE, e.common), "edge": by_edges(e)}
        result[name] = {}
        for arm in ARMS:
            sets = []
            for i in range(SETS):
                label = f"gate:{name}:{arm}:{i}"
                rng = generator(label)
                w = c.shuffle(rng) if arm == "shuffled" else drawn(c, rng, weighers[arm])
                sets.append(test(e, generator(f"{label}:null"), w=w, plain=arm == "edge"))
            row = {"sets": SETS}
            for key in sets[0]:
                rows = [s[key]["all"] for s in sets]
                row[key] = {
                    "found": sum(r["p"] <= ALPHA for r in rows),
                    "S_minus_null": float(np.mean([r["S"] - r["S_null"] for r in rows])),
                    "z_mean": float(np.mean([r["z"] for r in rows])),
                    "p": [r["p"] for r in rows],
                }
                print(name, arm, key, "found", row[key]["found"], "of", SETS,
                      "S-null", round(row[key]["S_minus_null"], 4), flush=True)
            result[name][arm] = row
        arms = result[name]
        result[name]["passed"] = (arms["shuffled"]["edges"]["found"] <= MOST_SHUFFLED
                                  and arms["word"]["edges"]["found"] >= LEAST_PLANTED
                                  and arms["common"]["edges"]["found"] >= LEAST_PLANTED
                                  and arms["edge"]["edges"]["found"] <= MOST_EDGE
                                  and arms["edge"]["one_glyph"]["found"] >= LEAST_PLANTED)
        result["passed"] &= result[name]["passed"]
    print("gate passed", result["passed"])
    return result


def verdict(rows):
    """rows: reading -> (adjacent p, placebo p, S minus its null mean)."""
    if all(r[0] <= ALPHA for r in rows):
        return "supported" if all(r[1] > ALPHA for r in rows) else "explained-by-control"
    if all(r[0] > BAR_P and r[2] < BAR_S for r in rows):
        return "refuted"
    return "undecided"


def show(name, label, result):
    for key, parts in result.items():
        for part, r in parts.items():
            print(f"{name} {label:7s} {key:9s} {part:8s} p {r['p']:.3f} S {r['S']:+.4f} null {r['S_null']:+.4f} "
                  f"z {r['z']:6.2f} pairs {r['pairs']} adjacencies {r['adjacencies']}", flush=True)


def score(dl, out):
    path = out / "gate.json"
    o.check(path.exists(), "gate.json is missing")
    if not json.loads(path.read_text())["passed"]:
        return {"verdict": "control-failed", "failed": "gate"}
    result = {"readings": {}}
    naibbe = [tuple(o.UNIT.findall(w)) for w in o.NAIBBE.read_text(encoding="utf-8").split()]
    for name in NAMES:
        e = edges_of(dl, name)
        pages = o.layout(dl, name)
        row = {"adjacent": test(e, generator(f"score:{name}:adj"), parts=PARTS),
               "placebo": test(e, generator(f"score:{name}:cross"), "cross"),
               "types": e.c.size}
        pairs = [(int(lang == "B"), a, b) for lang, lines in pages for line in lines
                 for a, b in zip(line[1:-1], line[2:-1]) if not any("?" in u for u in a + b)]
        real = row["adjacent"]["edges"]["all"]
        agrees(pairs, real["T"], real["S"], name)
        need = sum(len(line) for _, lines in pages for line in lines)
        for text, words in (("Latin", o.bible(dl, "Latin", need)), ("Naibbe", naibbe)):
            other = Edges(o.Corpus(o.fill(pages, words)))
            row[text] = {"adjacent": test(other, generator(f"score:{name}:{text}:adj")),
                         "placebo": test(other, generator(f"score:{name}:{text}:cross"), "cross")}
        result["readings"][name] = row
        show(name, "adj", row["adjacent"])
        show(name, "placebo", row["placebo"])
        for text in ("Latin", "Naibbe"):
            show(name, text, row[text]["adjacent"])
            show(name, f"{text} pl", row[text]["placebo"])
    calls = []
    for r in result["readings"].values():
        adj = r["adjacent"]["edges"]["all"]
        calls.append((adj["p"], r["placebo"]["edges"]["all"]["p"], adj["S"] - adj["S_null"]))
    result["verdict"] = verdict(calls)
    print("verdict", result["verdict"])
    return result


def main():
    dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    out.mkdir(parents=True, exist_ok=True)
    result = gate(dl) if step == "gate" else {"score": score}[step](dl, out)
    inputs = [dl / "ivtff" / t.FILES[name] for name in NAMES] + [dl / "bible/Latin.xml", o.NAIBBE]
    result["sha256"] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}
    (out / f"{step}.json").write_text(json.dumps(result, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
