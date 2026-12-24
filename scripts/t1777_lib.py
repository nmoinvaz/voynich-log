"""T1777 loaders, language models, planted text and solver calls; see results/t1777/plan.md."""
import ast, collections, concurrent.futures, hashlib, math, random, re, struct, subprocess, sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1768_lib as B  # noqa: E402
import t328_gap_junction as G  # noqa: E402
import vx  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT, DL = ROOT / "results/t1777", B.DL
SOLVER = ROOT / "solver/target/release/anneal"
A, KNOWN, NSTRETCH, RESTARTS, BAR = 300, 299, 11000, 8, .40
LANGS, ARMS, SECTIONS = ("Latin", "Italian", "German"), ("words", "stems"), ("A", "B")
INPUTS = {"ZL3b-n": DL / "ivtff/ZL3b-n.txt", "timm": DL / "timm_gen/repo/executable/generate/generated_text.txt",
          "naibbe": Path.home() / "Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt",
          **{lang: DL / f"bible/{lang}.xml" for lang in LANGS}}
COLLAPSE = ("e", "i", "l", "s", "t", "m", "n", "c", "p", "r", "f")


def _merge():
    """runs() and cut() as scripts/t1776_explore.py defines them; its top level would run the exploration."""
    path = ROOT / "scripts/t1776_explore.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    tree.body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in ("runs", "cut")]
    ns = {}
    exec(compile(tree, str(path), "exec"), ns)
    return ns["runs"], ns["cut"]


runs, cut = _merge()


def merge(w):
    return cut(w, 9, 9)


def stem(w):
    out = []
    for c in w:
        if not out or c != out[-1]: out.append(c)
    return "".join(out[1:-1] if len(out) >= 3 else out)


def hashes():
    out = {k: hashlib.sha256(p.read_bytes()).hexdigest() for k, p in INPUTS.items()}
    assert out["ZL3b-n"] == B.SHA["ZL3b-n"]
    return out


# Lines are (folio, [units]) throughout.

def zl():
    return G.lines(INPUTS["ZL3b-n"])


def voynich(section):
    return [(l[1], [merge(tuple(w)) for w in l[2]]) for l in zl() if l[0] == section]


def plain_text(name):
    out = []
    for raw in INPUTS[name].read_text(encoding="utf-8").splitlines():
        if raw.startswith("#") or not raw.split(): continue
        words = raw.split()
        assert all(re.fullmatch(r"[a-z]+", w) for w in words), (name, raw)
        out.append(("", [merge(tuple(vx.glyphs(w))) for w in words]))
    return out


def ntok(lines):
    return sum(len(l) for _, l in lines)


def take(lines, n):
    out, got = [], 0
    for f, l in lines:
        if got >= n: break
        out.append((f, l[:n - got])); got += len(out[-1][1])
    return out


def lay(lines, layout):
    """Give a folio-less text the folios of `layout`: its lines go out in order until each running total is reached."""
    ends, total = [], 0
    for f, l in layout:
        total += len(l)
        if ends and ends[-1][0] == f: ends[-1][1] = total
        else: ends.append([f, total])
    out, got, i = [], 0, 0
    for _, l in lines:
        while i + 1 < len(ends) and got >= ends[i][1]: i += 1
        out.append((ends[i][0], l)); got += len(l)
    return out


def odd(folio):
    return int(re.match(r"f(\d+)", folio)[1]) % 2 == 1


def shuffled(lines, seed):
    rng, out = random.Random(seed), []
    for f, l in lines:
        l = l[:]; rng.shuffle(l); out.append((f, l))
    return out


class Model:
    def __init__(self, lang, arm, tmp):
        sents = B.sentences(lang)
        if arm == "stems": sents = [[stem(w) for w in s] for s in sents]
        n = sum(map(len, sents))
        self.stretch = {}
        for name, at in (("gate", n // 2), ("dev", n // 4)):
            self.stretch[name] = [w for s in sents for w in s][at:at + NSTRETCH]
        held = [(n // 4, n // 4 + NSTRETCH), (n // 2, n // 2 + NSTRETCH)]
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
        self.words = [w for w, _ in sorted(count.items(), key=lambda x: (-x[1], x[0]))[:KNOWN]]
        self.index = {w: k for k, w in enumerate(self.words)}
        big, left, uni = collections.Counter(), collections.Counter(), collections.Counter()
        for p in parts:
            ids = [self.index.get(w, KNOWN) for w in p]
            uni.update(ids)
            big.update(zip(ids, ids[1:])); left.update(ids[:-1])
        total = sum(uni.values())
        self.q = [uni[k] / total for k in range(A)]
        self.lp = [math.log((big[a, b] + .5) / (left[a] + .5 * A)) for a in range(A) for b in range(A)]
        self.lpfile = Path(tmp) / f"{lang}-{arm}.lp"
        self.lpfile.write_bytes(struct.pack(f"<{A * A}d", *self.lp))
        self.lang, self.arm, self.train_tokens, self.other = lang, arm, total, self.q[KNOWN]


def families(lines):
    c = collections.Counter(w for _, l in lines for w in l)
    return [w for w, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:A]]


def bigrams(model, lines, key):
    """Sum and number of bigram log-probabilities over adjacent keyed tokens of a line."""
    terms = [model.lp[key[a] * A + key[b]] for _, l in lines for a, b in zip(l, l[1:]) if a in key and b in key]
    return math.fsum(terms), len(terms)


def measure(model, lines, key):
    s, n = bigrams(model, lines, key)
    toks = [w for _, l in lines for w in l]
    keyed = [key[w] for w in toks if w in key]
    return {"S": s / n, "coverage": len(keyed) / len(toks), "other": sum(k == KNOWN for k in keyed) / len(keyed)}


def stdin_for(model, lines, p, seed):
    fams = families(lines)
    ids = {w: k for k, w in enumerate(fams)}
    toks = []
    for _, l in lines:
        if toks: toks.append(-1)
        toks += [ids.get(w, -1) for w in l]
    lam, moves, t0, t1 = p
    head = ["solve", A, lam, moves, 1, seed, 0, t0, t1, 0, 2, model.lpfile, len(toks)]
    tail = [len(fams)] + [f"1 {k}" for k in range(len(fams))] + ["0"] * (A * A) + [0, 0]
    return fams, " ".join(map(str, head + [repr(x) for x in model.q] + toks + [-1] * len(toks) + tail))


def solve_one(model, lines, p, seed):
    fams, text = stdin_for(model, lines, p, seed)
    out = subprocess.run([str(SOLVER)], input=text, capture_output=True, text=True, check=True).stdout.split("\n")
    k = list(map(int, out[1].split()))
    assert len(k) == len(fams)
    key = dict(zip(fams, k))
    s, n = bigrams(model, lines, key)
    assert abs(s / n - float(out[0])) < 1e-8, (s / n, out[0])
    count = collections.Counter(w for _, l in lines for w in l if w in key)
    mass = collections.Counter()
    for w in fams: mass[key[w]] += count[w]
    total = sum(mass.values())
    kl = math.fsum(m * math.log(m / (total * max(model.q[x], 1e-6))) for x, m in sorted(mass.items()) if m)
    return {"key": key, "obj": s - p[0] * kl}


class Solver:
    """At most two solver processes; identical calls within one run are solved once."""

    def __init__(self):
        self.pool, self.seen = concurrent.futures.ThreadPoolExecutor(max_workers=2), {}
        self.tmp = tempfile.TemporaryDirectory()

    def submit(self, model, lines, p, restarts=RESTARTS):
        out = []
        for r in range(restarts):
            tag = (model.lang, model.arm, tuple(p), 1777 + r, tuple(tuple(l) for _, l in lines))
            if tag not in self.seen:
                self.seen[tag] = self.pool.submit(solve_one, model, lines, p, 1777 + r)
            out.append(self.seen[tag])
        return out


def best(results):
    """Index of the restart with the highest objective."""
    return max(range(len(results)), key=lambda r: results[r]["obj"])


class Text:
    """A text's restarts on the full text and on the held-out split."""

    def __init__(self, solver, model, lines, p):
        self.model, self.lines = model, lines
        self.fit = [(f, l) for f, l in lines if odd(f)]
        self.test = [(f, l) for f, l in lines if not odd(f)]
        self.full, self.held = solver.submit(model, lines, p), solver.submit(model, self.fit, p)

    def report(self):
        out = {"tokens": ntok(self.lines)}
        for name, jobs, lines in (("full", self.full, self.lines), ("held", self.held, self.test)):
            res = [j.result() for j in jobs]
            m = [measure(self.model, lines, r["key"]) for r in res]
            s = [x["S"] for x in m]
            b = best(res)
            out[name] = {"S": s, "best": max(s), "spread": max(s) - min(s), "at_best_objective": s[b],
                         "coverage": m[b]["coverage"], "other": m[b]["other"]}
        return out


COMPARATORS = ("Timm", "Naibbe", "S1", "S2", "S3", "S4", "S5")


def compare(solver, model, lines, p, shuffle_seed):
    """Solve a text and its no-plaintext comparisons; margins are the text's S minus each comparison's."""
    timm = plain_text("timm")
    cutv = take(lines, ntok(timm))
    texts = {"V": lines, "V-T": cutv, "Timm": lay(timm, cutv), "Naibbe": lay(take(plain_text("naibbe"), ntok(lines)), lines),
             **{f"S{i}": shuffled(lines, f"{shuffle_seed}-{i}") for i in range(1, 6)}}
    jobs = {name: Text(solver, model, l, p) for name, l in texts.items()}

    def finish():
        rep = {name: j.report() for name, j in jobs.items()}
        margins = {}
        for x in COMPARATORS:
            v = rep["V-T" if x == "Timm" else "V"]
            margins[x] = {}
            for split in ("full", "held"):
                d = v[split]["best"] - rep[x][split]["best"]
                spread = max(v[split]["spread"], rep[x][split]["spread"])
                d_obj = v[split]["at_best_objective"] - rep[x][split]["at_best_objective"]
                margins[x][split] = {"d": d, "spread": spread, "beats": d > spread, "d_obj": d_obj, "beats_obj": d_obj > spread}
        beats_all = all(m[s]["beats"] for m in margins.values() for s in ("full", "held"))
        held = rep["V"]["held"]["best"]
        above_shuffles = all(held > rep[f"S{i}"]["held"]["best"] for i in range(1, 6))
        return {"texts": rep, "margins": margins, "beats_all": beats_all, "held_above_shuffles": above_shuffles}

    return jobs, finish


def tables(res):
    """Markdown rows of one comparison."""
    md = ["| text | tokens | S full | spread | S held | spread | keyed | to OTHER |", "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for name, r in res["texts"].items():
        md.append(f"| {name} | {r['tokens']:,} | {r['full']['best']:.4f} | {r['full']['spread']:.4f} | {r['held']['best']:.4f} | "
                  f"{r['held']['spread']:.4f} | {r['full']['coverage']:.0%} | {r['full']['other']:.0%} |")
    md += ["", "| compared with | margin full | spread | beats | margin held | spread | beats |", "|---|---:|---:|---|---:|---:|---|"]
    for name, m in res["margins"].items():
        md.append(f"| {name} | " + " | ".join(f"{m[s]['d']:+.4f} | {m[s]['spread']:.4f} | {'yes' if m[s]['beats'] else 'no'}"
                                            for s in ("full", "held")) + " |")
    return md


# Planted text

def chain():
    """Glyph bigram counts of ZL3b paragraph words, and the three first-glyph options."""
    words = [w for l in zl() for w in l[2]]
    nxt = collections.defaultdict(collections.Counter)
    for w in words:
        for a, b in zip(["^"] + w, w + ["$"]): nxt[a][b] += 1
    table = {a: (list(c), [c[x] for x in c]) for a, c in ((a, dict(sorted(nxt[a].items()))) for a in sorted(nxt))}
    first = sorted(((n, g) for g, n in nxt["^"].items() if g not in COLLAPSE), key=lambda x: (-x[0], x[1]))
    return table, [g for _, g in first[:3]]


def draw(table, rng):
    w, g = [], "^"
    while True:
        g = rng.choices(*table[g])[0]
        if g == "$": return tuple(w)
        w.append(g)


def plant(stretch, layout, gl, seed):
    """Encode the stretch: returns cipher lines of families and each token's plaintext unit."""
    table, first = gl
    rng = random.Random(seed)
    count = collections.Counter(stretch)
    code, used = {}, set()
    for word, _ in sorted(count.items(), key=lambda x: (-x[1], x[0])):
        for _ in range(1000000):
            c = runs(draw(table, rng))
            if len(c) >= 3 and c[1:-1] not in used: break
        else: raise SystemExit("no unused core left")
        code[word] = c; used.add(c[1:-1])
    pick = {g: rng.randrange(3) for g in sorted(set(table) | {b for v in table.values() for b in v[0]})}
    cipher, i = [], 0
    for folio, l in layout:
        out, prev = [], None
        for _ in l:
            c = code[stretch[i]]
            o = pick[prev] if prev is not None and rng.random() < .5 else rng.randrange(3)
            spelled = [first[o]]
            for g in c[1:-1]: spelled += [g] * (rng.randint(1, 3) if g in ("e", "i") else 1)
            spelled.append(c[-1])
            assert merge(tuple(spelled)) == c[1:-1], (spelled, c)
            out.append(c[1:-1]); prev = spelled[-1]; i += 1
        cipher.append((folio, out))
    assert i == len(stretch)
    return cipher, stretch


def recovery(model, cipher, truth, key):
    toks = [w for _, l in cipher for w in l]
    known = [(w, model.index[t]) for w, t in zip(toks, truth) if t in model.index]
    return sum(key.get(w) == k for w, k in known) / len(known), len(known) / len(toks)


def planted(model, seed, gl, stretch="gate"):
    layout = take(voynich("A"), NSTRETCH)
    assert ntok(layout) == NSTRETCH == len(model.stretch[stretch])
    return plant(model.stretch[stretch], layout, gl, f"1777-{model.lang}-{model.arm}-{seed}")


def self_test():
    assert merge(("q", "o", "e", "e", "y")) == ("o", "e") and merge(("sh", "e", "e", "y")) == ("e",)
    assert stem("terra") == "er" and stem("aa") == "a" and stem("et") == "et" and stem("uu") == "u"
    lines = [("f1r", ["a", "b"]), ("f1r", ["c"]), ("f2r", ["d", "e"])]
    assert lay([("", [1, 2]), ("", [3]), ("", [4]), ("", [5])], lines) == [("f1r", [1, 2]), ("f1r", [3]), ("f2r", [4]), ("f2r", [5])]
    assert take(lines, 3) == lines[:2] and odd("f1r") and not odd("f102v2")
