"""T319: do line-start glyphs have second-order structure (message-like) or only a one-line-back habit? A and B.
Usage: t319_acrostic_order2.py REPO BIBLES WORK DL"""
import collections, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t223_solver3 import pliny  # noqa: E402
from t316_acrostic import paragraphs, plant  # noqa: E402
from t317_acrostic_order import lev  # noqa: E402

NPERM, THRESH, NNEG = 1000, 3.0, 20


def triples(paras):
    out = []
    for p in paras:
        w = [l[0] for l in p]
        for i in range(len(w) - 2):
            if all(w[j][0] != w[j + 1][0] and lev(w[j], w[j + 1]) > 2 for j in (i, i + 1)): out.append((w[i][0], w[i + 1][0], w[i + 2][0]))
    return out


def cmi(t):
    by = collections.defaultdict(list)
    for x, y, z in t: by[y].append((x, z))
    n = len(t); s = 0.0
    for v in by.values():
        c = collections.Counter(v); a = collections.Counter(x for x, _ in v); b = collections.Counter(z for _, z in v); m = len(v)
        s += m / n * sum(k / m * math.log2(k * m / (a[x] * b[z])) for (x, z), k in c.items())
    return s


def score(paras, seed):
    t = triples(paras); o = cmi(t); r = random.Random(seed); by = collections.defaultdict(list)
    for k, (_, y, _) in enumerate(t): by[y].append(k)
    null = []
    for _ in range(NPERM):
        z = [x[2] for x in t]
        for idx in by.values():
            vals = [z[k] for k in idx]; r.shuffle(vals)
            for k, v in zip(idx, vals): z[k] = v
        null.append(cmi([(x, y, zz) for (x, y, _), zz in zip(t, z)]))
    return dict(n=len(t), cmi=o, null=statistics.mean(null), z=(o - statistics.mean(null)) / (statistics.stdev(null) or 1e-9))


def markov(paras, seed):
    """First-order chain fitted to the language's own line starts, written into the first glyph of each line."""
    r = random.Random(seed); tr = collections.defaultdict(collections.Counter)
    for p in paras:
        for a, b in zip(p, p[1:]): tr[a[0][0]][b[0][0]] += 1
    out = []
    for p in paras:
        g = p[0][0][0]; q = [p[0]]
        for l in p[1:]:
            nxt = tr[g]
            g = r.choices(list(nxt), list(nxt.values()))[0] if nxt else g
            q.append([(g,) + tuple(l[0][1:])] + l[1:])
        out.append(q)
    return out


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    rows = zl_lines(repo); letters = list("".join(pliny(dl, range(20, 28))))
    print("## T319: second-order structure in line-start glyphs\n")
    print(f"Triples of consecutive lines inside a paragraph (first line dropped), each step with different first glyphs and first words more than 2 edits apart. "
          f"Statistic: I(start i; start i+2 | start i+1). Null: start i+2 permuted among triples with the same start i+1 ({NPERM} times). "
          f"Combined z = (zA + zB) / sqrt 2. Negative: first-order chains fitted to each language's line starts, {NNEG} seeds.\n")
    print("| Text | Triples A / B | CMI A | null A | z A | CMI B | null B | z B | combined z |\n|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    PA, PB = paragraphs(rows, "A"), paragraphs(rows, "B"); res = {}

    def run(name, a, b, s):
        x, y = score(a, s), score(b, s + 1000); c = (x["z"] + y["z"]) / math.sqrt(2); res[name] = c
        print(f"| {name} | {x['n']} / {y['n']} | {x['cmi']:.4f} | {x['null']:.4f} | {x['z']:.2f} | {y['cmi']:.4f} | {y['null']:.4f} | {y['z']:.2f} | {c:.2f} |", flush=True); return c
    pc = run("planted acrostic", plant(PA, 0, letters, 7, 0.0), plant(PB, 0, letters, 17, 0.0), 7)
    pn = run("planted, 20% lines unchanged", plant(PA, 0, letters, 8, 0.2), plant(PB, 0, letters, 18, 0.2), 8)
    neg = [run(f"first-order chain, seed {g}", markov(PA, g), markov(PB, g + 500), g) for g in range(1, NNEG + 1)]
    v = run("Voynich", PA, PB, 9)
    ok = pc >= THRESH and pn >= THRESH and sum(c >= THRESH for c in neg) <= 2
    print(f"\n- Controls: planted {pc:.2f}, 20% unchanged {pn:.2f}, first-order chains {sum(c >= THRESH for c in neg)}/{NNEG} >= {THRESH} (max {max(neg):.2f}) -> {'pass' if ok else 'FAIL'}")
    print(f"- Voynich combined z {v:.2f}")
    print(f"- Verdict: {'control-failed' if not ok else 'supported' if v >= THRESH else 'refuted'}")
