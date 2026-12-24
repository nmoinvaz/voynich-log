"""T1784 language model, solver calls and the held-out gain H; see results/t1784/plan.md."""
import collections, concurrent.futures, json, math, random, struct, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1777_lib as T  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "results/t1784"
# The solver built for T1777 is used when this checkout has no build of its own.
SOLVER = next(p for p in (ROOT / "solver/target/release/anneal", ROOT.parent / "t1777/solver/target/release/anneal")
              if p.exists())
A, RESTARTS, PAIRS = T.A, T.RESTARTS, T.A // 2
BAR, RANK_MARGIN = .40, .05
STEP = 2e-4  # gap between start-table cells; above the solver's tie noise, below any family's token share
COMPARATORS = ("Timm", "Naibbe", "S1", "S2", "S3", "S4", "S5")


class Model:
    """Bigram model over the language's 300 commonest words; other words are unknown, with no OTHER class."""

    def __init__(self, lang, tmp):
        sents = T.B.sentences(lang)
        n = sum(map(len, sents))
        flat = [w for s in sents for w in s]
        self.stretch = {name: flat[at:at + T.NSTRETCH] for name, at in (("gate", n // 2), ("dev", n // 4))}
        held = [(n // 4, n // 4 + T.NSTRETCH), (n // 2, n // 2 + T.NSTRETCH)]
        assert held[0][1] <= held[1][0]
        parts, i = [], 0
        for s in sents:
            part = []
            for w in s:
                if any(a <= i < b for a, b in held):
                    if part: parts.append(part)
                    part = []
                else: part.append(w)
                i += 1
            if part: parts.append(part)
        count = collections.Counter(w for p in parts for w in p)
        self.words = [w for w, _ in sorted(count.items(), key=lambda x: (-x[1], x[0]))[:A]]
        self.index = {w: k for k, w in enumerate(self.words)}
        big, left, uni = collections.Counter(), collections.Counter(), collections.Counter()
        for p in parts:
            ids = [self.index.get(w) for w in p]
            uni.update(x for x in ids if x is not None)
            for a, b in zip(ids, ids[1:]):
                if a is not None and b is not None: big[a, b] += 1; left[a] += 1
        total = sum(uni.values())
        self.q = [uni[k] / total for k in range(A)]
        self.lp = [math.log((big[a, b] + .5) / (left[a] + .5 * A)) for a in range(A) for b in range(A)]
        self.lpfile = Path(tmp) / f"{lang}.lp"
        self.lpfile.write_bytes(struct.pack(f"<{A * A}d", *self.lp))
        self.lang, self.train_tokens, self.vocab_share = lang, sum(count.values()), total / sum(count.values())


def terms(model, lines, key):
    """Bigram log-probabilities over adjacent keyed tokens of a line."""
    return [model.lp[key[a] * A + key[b]] for _, l in lines for a, b in zip(l, l[1:]) if a in key and b in key]


def rank_key(lines):
    return {w: k for k, w in enumerate(T.families(lines))}


def objective(model, lines, p, key):
    count = collections.Counter(w for _, l in lines for w in l if w in key)
    mass = collections.Counter()
    for w, m in count.items(): mass[key[w]] += m
    total = sum(mass.values())
    kl = math.fsum(m * math.log(m / (total * max(model.q[x], 1e-6))) for x, m in sorted(mass.items()))
    return math.fsum(terms(model, lines, key)) - p[0] * kl


def start_table(counts):
    """Pair table that makes the solver's greedy start give pair i the ids 2i and 2i+1."""
    ptot = sum(counts[2 * i] for i in range(PAIRS))
    assert min(counts[2 * i] for i in range(PAIRS)) / ptot > STEP + 2e-6, "a family is too rare for the start table"
    cells = ["0"] * (A * A)
    for i in range(PAIRS):
        cells[2 * i * A + 2 * i + 1] = repr(1 + (PAIRS - i) * STEP)
    return cells


def stdin_for(model, lines, p, seed, moves=None):
    fams = T.families(lines)
    assert len(fams) == A
    ids = {w: k for k, w in enumerate(fams)}
    toks = []
    for _, l in lines:
        if toks: toks.append(-1)
        toks += [ids.get(w, -1) for w in l]
    counts = collections.Counter(toks)
    lam, n_moves, t0, t1 = p
    head = ["solve", A, lam, n_moves if moves is None else moves, 1, seed, 0, t0, t1, 0, 2, model.lpfile, len(toks)]
    groups = [PAIRS] + [f"2 {2 * i} {2 * i + 1}" for i in range(PAIRS)]
    body = [repr(x) for x in model.q] + toks + [-1] * len(toks) + groups + start_table(counts)
    return fams, " ".join(map(str, head + body + [0, 0]))  # pair-move rate 0, no fixed ids


def call(text):
    out = subprocess.run([str(SOLVER)], input=text, capture_output=True, text=True, check=True).stdout.split("\n")
    return float(out[0]), list(map(int, out[1].split()))


def solve_one(model, lines, p, seed):
    fams, text = stdin_for(model, lines, p, seed, moves=0)
    assert call(text)[1] == list(range(A)), "the solver did not start from the rank key"
    fams, text = stdin_for(model, lines, p, seed)
    per, k = call(text)
    assert len(k) == len(fams)
    key = dict(zip(fams, k))
    s = terms(model, lines, key)
    assert abs(math.fsum(s) / len(s) - per) < 1e-8
    return {"key": key, "obj": objective(model, lines, p, key)}


class Solver:
    """At most two solver processes; identical calls within one run are solved once."""

    def __init__(self):
        self.pool, self.seen = concurrent.futures.ThreadPoolExecutor(max_workers=2), {}
        self.tmp = tempfile.TemporaryDirectory()

    def submit(self, model, lines, p, restarts=RESTARTS):
        out = []
        for r in range(restarts):
            tag = (model.lang, tuple(p), 1777 + r, tuple(tuple(l) for _, l in lines))
            if tag not in self.seen:
                self.seen[tag] = self.pool.submit(solve_one, model, lines, p, 1777 + r)
            out.append(self.seen[tag])
        return out


def best(results):
    """Index of the restart with the highest objective on the fitted text."""
    return max(range(len(results)), key=lambda r: results[r]["obj"])


class Text:
    """Keys fitted on odd folios, gain over the rank key scored on even folios."""

    def __init__(self, solver, model, lines, p):
        self.model = model
        self.fit = [(f, l) for f, l in lines if T.odd(f)]
        self.test = [(f, l) for f, l in lines if not T.odd(f)]
        self.tokens = T.ntok(lines)
        self.jobs = solver.submit(model, self.fit, p)

    def report(self):
        res = [j.result() for j in self.jobs]
        rank = terms(self.model, self.test, rank_key(self.fit))
        keyed = sum(w in res[0]["key"] for _, l in self.test for w in l)
        gains, per_token = [], []
        for r in res:
            s = terms(self.model, self.test, r["key"])
            assert len(s) == len(rank)
            gains.append(math.fsum(s) / len(s) - math.fsum(rank) / len(rank))
            per_token.append((math.fsum(s) - math.fsum(rank)) / keyed)
        b = best(res)
        return {"tokens": self.tokens, "keyed": keyed / T.ntok(self.test), "rank": math.fsum(rank) / len(rank),
                "H": gains[b], "H_restarts": gains, "spread": max(gains) - min(gains), "H_max": max(gains),
                "H_per_token": per_token[b], "spread_per_token": max(per_token) - min(per_token)}


def compare(solver, model, lines, p, shuffle_seed):
    """Solve a text and its no-plaintext comparisons; a margin is the text's H minus the comparison's."""
    timm = T.plain_text("timm")
    cutv = T.take(lines, T.ntok(timm))
    texts = {"V": lines, "V-T": cutv, "Timm": T.lay(timm, cutv),
             "Naibbe": T.lay(T.take(T.plain_text("naibbe"), T.ntok(lines)), lines),
             **{f"S{i}": T.shuffled(lines, f"{shuffle_seed}-{i}") for i in range(1, 6)}}
    jobs = {name: Text(solver, model, l, p) for name, l in texts.items()}

    def finish():
        rep = {name: j.report() for name, j in jobs.items()}
        margins = {}
        for x in COMPARATORS:
            v = rep["V-T" if x == "Timm" else "V"]
            d, spread = v["H"] - rep[x]["H"], max(v["spread"], rep[x]["spread"])
            margins[x] = {"d": d, "spread": spread, "above": d > 0, "beats": d > spread}
        return {"texts": rep, "margins": margins, "above_all": all(m["above"] for m in margins.values()),
                "beats_all": all(m["beats"] for m in margins.values()),
                "above_shuffles": rep["V"]["H"] > max(rep[f"S{i}"]["H"] for i in range(1, 6))}

    return jobs, finish


def tables(res):
    """Markdown rows of one comparison."""
    md = ["| text | tokens | keyed | rank key log-p | H | spread | H highest restart | H per keyed token |",
          "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, r in res["texts"].items():
        md.append(f"| {name} | {r['tokens']:,} | {r['keyed']:.0%} | {r['rank']:.4f} | {r['H']:+.4f} | {r['spread']:.4f} | "
                  f"{r['H_max']:+.4f} | {r['H_per_token']:+.4f} |")
    md += ["", "| compared with | H margin | spread | above | by more than the spread |", "|---|---:|---:|---|---|"]
    for name, m in res["margins"].items():
        md.append(f"| {name} | {m['d']:+.4f} | {m['spread']:.4f} | {'yes' if m['above'] else 'no'} | "
                  f"{'yes' if m['beats'] else 'no'} |")
    return md


def planted(model, seed, gl, stretch="gate"):
    """T1777's planted text design with code words of this task's own seed."""
    layout = T.take(T.voynich("A"), T.NSTRETCH)
    assert T.ntok(layout) == T.NSTRETCH == len(model.stretch[stretch])
    return T.plant(model.stretch[stretch], layout, gl, f"1784-{model.lang}-{seed}")


def self_test(solver):
    """The solver must hand back the rank key when it makes no move."""
    T.self_test()
    rng = random.Random(1784)
    words, weights = [f"w{k}" for k in range(600)], [1 / (k + 1) for k in range(600)]
    lines = [("f1r", rng.choices(words, weights, k=10)) for _ in range(1500)]
    model = type("M", (), {})()
    model.q = [1 / A] * A
    model.lpfile = Path(solver.tmp.name) / "test.lp"
    model.lpfile.write_bytes(struct.pack(f"<{A * A}d", *([math.log(1 / A)] * (A * A))))
    fams, text = stdin_for(model, lines, (1, 0, 3, .3), 1777, moves=0)
    assert call(text)[1] == list(range(A))
    fams, text = stdin_for(model, lines, (1, 200000, 3, .3), 1777)
    assert call(text)[1] != list(range(A))
