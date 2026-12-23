"""Derive the EVA reading of each v101 glyph from ZL3b and GC2a word pairs."""
import collections
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from t1596_lib import ivtff

LONGEST = 4


def words(units, cuts):
    edges = [0] + sorted(k for k in cuts if 0 < k < len(units)) + [len(units)]
    return [tuple(units[a:b]) for a, b in zip(edges, edges[1:]) if b > a]


def pairs(dl):
    zl = {r[1]: r for r in ivtff(dl / "ivtff/ZL3b-n.txt")}
    gc = {r[1]: r for r in ivtff(dl / "ivtff/GC2a-n.txt", braces=False)}
    seen = collections.Counter()
    for locus, record in zl.items():
        if record[2][1] != "P" or locus not in gc:
            continue
        left, right = words(*gc[locus][3:5]), words(*record[3:5])
        if len(left) == len(right):
            seen.update((g, z) for g, z in zip(left, right) if "?" not in g and "?" not in z)
    return sorted(seen.items())


def expect(data, prob):
    total = collections.Counter()
    for (glyphs, eva), weight in data:
        n, m = len(glyphs), len(eva)
        text = "\0".join(eva)
        spans = [[("\0".join(eva[j:j + k]), j + k) for k in range(min(LONGEST, m - j) + 1)]
                 for j in range(m + 1)]
        fwd = [[0.0] * (m + 1) for _ in range(n + 1)]
        bwd = [[0.0] * (m + 1) for _ in range(n + 1)]
        fwd[0][0] = bwd[n][m] = 1.0
        for i, g in enumerate(glyphs):
            for j in range(m + 1):
                if fwd[i][j]:
                    for s, end in spans[j]:
                        fwd[i + 1][end] += fwd[i][j] * prob(g, s)
        for i in range(n - 1, -1, -1):
            for j in range(m + 1):
                bwd[i][j] = sum(prob(glyphs[i], s) * bwd[i + 1][end] for s, end in spans[j])
        if not text or not fwd[n][m]:
            continue
        for i, g in enumerate(glyphs):
            for j in range(m + 1):
                if fwd[i][j]:
                    for s, end in spans[j]:
                        share = fwd[i][j] * prob(g, s) * bwd[i + 1][end] / fwd[n][m]
                        if share > 1e-12:
                            total[g, s] += weight * share
    return total


def derive(dl, rounds=12):
    data = pairs(dl)
    start = [0.02, 1.0, 0.3, 0.05, 0.01]
    prob = lambda g, s: start[s.count("\0") + 1 if s else 0]
    for _ in range(rounds):
        total = expect(data, prob)
        mass = collections.Counter()
        for (g, _s), value in sorted(total.items()):
            mass[g] += value
        table = {key: value / mass[key[0]] for key, value in total.items()}
        prob = lambda g, s, table=table: table.get((g, s), 0.0)
    best = {}
    for (g, s), value in sorted(total.items()):
        if value > best.get(g, ("", 0.0))[1]:
            best[g] = (s, value)
    return {g: (s.split("\0") if s else [], value / mass[g], mass[g]) for g, (s, value) in best.items()}


if __name__ == "__main__":
    print("v101,eva,share,count")
    for glyph, (eva, share, count) in sorted(derive(pathlib.Path(sys.argv[1])).items(),
                                             key=lambda item: (-item[1][2], item[0])):
        quote = lambda s: '"' + s.replace('"', '""') + '"'
        print(f"{quote(glyph)},{quote(''.join(eva))},{share:.3f},{count:.1f}")
