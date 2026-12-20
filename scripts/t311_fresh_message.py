"""T311: do the fresh words (no identical or one-edit copy in view) carry an ordered message? B.
Usage: t311_fresh_message.py REPO BIBLES WORK DL"""
import collections, json, random, statistics, sys, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t310_known_forms as T310  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

VIEW, SHUF, THRESH = 60, 200, 3.0
POS, NEG = range(21, 26), range(101, 121)
SETTINGS = None  # T310 best settings, filled in below


class MsgRandom(random.Random):
    """The scribe's master-list draw (the only choices() call in T310's fabriquer) takes the next coded plaintext word."""
    def __init__(self, seed, msg=None):
        super().__init__(seed); self.msg = msg

    def choices(self, pop, weights=None, *, cum_weights=None, k=1):
        if self.msg is not None: return [next(self.msg)]
        return super().choices(pop, weights, cum_weights=cum_weights, k=k)


def write(F1, mep, res, seed, msg=None):
    T310.random = types.SimpleNamespace(Random=lambda g: MsgRandom(g, msg))
    try: return T310.fabriquer(F1, mep, res, SETTINGS, seed, 0.8, 60)
    finally: T310.random = random


def one_edit(a, b):
    la, lb = len(a), len(b)
    if abs(la - lb) > 1: return False
    if la == lb: return sum(x != y for x, y in zip(a, b)) <= 1
    if la > lb: a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]: i += 1
    return a[i:] == b[i + 1:]


def fresh(pages):
    """Per page: (position in page, word, line-initial) for words with no identical or one-edit copy in view."""
    out = []; prev = []
    for pg in pages:
        cur = []; f = []; k = 0
        for l in pg:
            for j, w in enumerate(x for x in l if x):
                pool = cur[-VIEW:] + prev
                if w not in pool and not any(one_edit(w, x) for x in pool): f.append((k, w, j == 0))
                cur.append(w); k += 1
        out.append(f); prev = cur
    return out


def repeats(fr, words):
    """Pairs of consecutive fresh words on a page, not adjacent in the text, that repeat an earlier such pair."""
    seen = collections.Counter(); n = rep = 0
    for f, ws in zip(fr, words):
        for (k1, _, _), (k2, _, _), a, b in zip(f, f[1:], ws, ws[1:]):
            if k2 - k1 < 2: continue
            n += 1; rep += seen[(a, b)] > 0; seen[(a, b)] += 1
    return rep, n


def score(pages, seed):
    fr = fresh(pages); obs, n = repeats(fr, [[w for _, w, _ in f] for f in fr]); r = random.Random(seed); null = []
    for _ in range(SHUF):
        ws = []
        for f in fr:
            cls = {c: [w for _, w, i in f if i == c] for c in (True, False)}
            for c in cls: r.shuffle(cls[c])
            it = {c: iter(cls[c]) for c in cls}; ws.append([next(it[i]) for _, _, i in f])
        null.append(repeats(fr, ws)[0])
    m, s = statistics.mean(null), statistics.stdev(null) or 1e-9
    return dict(z=(obs - m) / s, obs=obs, null=m, pairs=n, fresh=sum(len(f) for f in fr), words=sum(len(l) for pg in pages for l in pg))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv
    SETTINGS = json.loads(next(l for l in (Path(__file__).parent.parent / "results/t310.md").read_text().splitlines() if l.startswith("Best settings: "))[15:])
    V = F3.B.voynich("ZL", "B"); mep, res, _ = F2.section("B", SETTINGS["reserve"])
    btypes = [w for w, _ in collections.Counter(w for pg in V for l in pg for w in l if w).most_common()]
    plain = pliny(dl, range(20, 28)); ptypes = [w for w, _ in collections.Counter(plain).most_common()]
    code = {w: btypes[i % len(btypes)] for i, w in enumerate(ptypes)}

    def message(seed, noise):
        r = random.Random(seed); i = r.randrange(len(plain))
        while True:
            w = code[plain[i % len(plain)]]; i += 1
            yield F1.retoucher(w, r) if r.random() < noise else w

    rows = []
    def run(name, pages, seed):
        s = score(pages, seed); rows.append((name, s)); print(f"<!-- {name}: z {s['z']:.2f} -->", file=sys.stderr, flush=True); return s
    clean = [run(f"clean code, seed {g}", write(F1, mep, res, g, message(g, 0.0)), g) for g in POS]
    noisy = [run(f"1 in 6 respelled, seed {g}", write(F1, mep, res, g, message(g, 1 / 6)), g) for g in POS]
    neg = [run(f"no message, seed {g}", write(F1, mep, res, g), g) for g in NEG]
    vb = run("Voynich B", V, 7)
    print("## T311: do the fresh words carry an ordered message? (B)\n")
    print(f"Scribe: T310 best settings. Fresh word: no identical or one-edit copy among the last {VIEW} words of the page or on the previous page. "
          f"Statistic: repeats of consecutive fresh-word pairs (same page, not adjacent in the text); null: fresh words shuffled within page and line-initial class, {SHUF} times.\n")
    print("| Text | Words | Fresh | Pairs | Repeats | Null mean | z |\n|---|---:|---:|---:|---:|---:|---:|")
    for name, s in rows: print(f"| {name} | {s['words']} | {s['fresh']} ({s['fresh'] / s['words']:.0%}) | {s['pairs']} | {s['obs']} | {s['null']:.1f} | {s['z']:.2f} |")
    det = lambda xs: sum(x["z"] >= THRESH for x in xs)
    ok = det(clean) >= 4 and det(noisy) >= 4 and det(neg) <= 2
    print(f"\n- Controls: clean code detected {det(clean)}/5, 1 in 6 respelled {det(noisy)}/5, no-message false alarms {det(neg)}/20 (threshold z {THRESH}) -> {'pass' if ok else 'FAIL'}")
    print(f"- Voynich B z {vb['z']:.2f}")
    print(f"- Verdict: {'control-failed' if not ok else 'supported' if vb['z'] >= THRESH else 'refuted'}")
