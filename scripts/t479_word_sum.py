"""T479: each Voynich word is one plaintext letter, letter = (sum of its signs' values + c) mod N.
Usage: t479_word_sum.py REPO BIBLES WORK DL OUTDIR PHASE [LANG...]
PHASE control (Bible text written in the scheme with Voynich words), negative (Timm), voynich, report.
A language may be given as Latin26: N = 26, the value is the letter's place in a-z.
T479_BIN is the compiled t479_sum.rs."""
import collections, json, math, os, random, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import vx  # noqa: E402
from scorecard import structure  # noqa: E402
from t346_decode import LANGS, bible_letters  # noqa: E402

LAMBDA, RESTARTS, MOVES, WIDTH, BEAMTOK, SOLVABLE, SEED = 1.0, int(os.environ.get("T479_RESTARTS", "4")), 300_000, 20_000, 8000, .60, 479
LAYOUTS = os.environ.get("T479_LAYOUTS", "BA")
AZ = "abcdefghijklmnopqrstuvwxyz"
BIN = os.environ.get("T479_BIN", "/private/tmp/t479/sum")


class LM:
    """t346's interpolated trigram, with its bigram and letter parts kept for words scored without full context."""
    def __init__(self, bib, spec):
        self.lang = spec.removesuffix("26"); text = bible_letters(bib, self.lang, "tail")
        self.al = list(AZ) if spec.endswith("26") else sorted(set(text))
        ix = {c: i for i, c in enumerate(self.al)}; A = self.A = len(self.al); s = [ix[c] for c in text if c in ix]; n = len(s)
        self.plain = [ix[c] for c in bible_letters(bib, self.lang, "head") if c in ix]
        u = collections.Counter(s); b = collections.Counter(zip(s, s[1:])); t = collections.Counter(zip(s, s[1:], s[2:]))
        self.q = [max(u[i] / n, 1e-6) for i in range(A)]
        self.lp1 = [math.log((u[z] + 1) / (n + A)) for z in range(A)]
        bi = lambda y, z: (b[(y, z)] + .1) / (u[y] + .1 * A)
        self.lp2 = [math.log(bi(y, z)) for y in range(A) for z in range(A)]
        self.lp3 = [math.log(.1 * (u[z] + 1) / (n + A) + .3 * bi(y, z) + .6 * ((t[(x, y, z)] + .01) / (b[(x, y)] + .01 * A) if b[(x, y)] else bi(y, z)))
                    for x in range(A) for y in range(A) for z in range(A)]


def signs_of(pages): return sorted({g for pg in pages for ln in pg for w in ln for g in w})


def voynich(layout): return [[ln for para in pg for ln in para] for pg in structure(layout)]


def timm(repo):
    ls = [[tuple(vx.glyphs(w)) for w in l.split()] for l in open(repo / "voynich_phase6/data/timm_generated_text.txt") if not l.startswith("#") and l.split()]
    return [ls[i:i + 29] for i in range(0, len(ls), 29)]


def control(lm, layout, rnd):
    V = voynich(layout); vocab = collections.Counter(w for pg in V for ln in pg for w in ln); signs = signs_of(V); need = set(lm.plain)
    while True:
        val = {g: rnd.randrange(lm.A) for g in signs}; c = rnd.randrange(lm.A); by = collections.defaultdict(list)
        for w, k in vocab.items(): by[(sum(val[g] for g in w) + c) % lm.A].append((w, k))
        if need <= set(by): break
    words = {x: ([w for w, _ in v], [k for _, k in v]) for x, v in by.items()}
    it = iter(lm.plain); pages = [[[rnd.choices(*words[next(it)])[0] for _ in ln] for ln in pg] for pg in V]
    return pages, (val, c)


def solve_input(pages, lm, truth=None, seed=SEED):
    signs = signs_of(pages); ix = {g: i for i, g in enumerate(signs)}; stream = [w for pg in pages for ln in pg for w in ln]
    tid = {}; toks = [tid.setdefault(w, len(tid)) for w in stream]
    head = [lm.A, len(signs) + 1, len(tid), len(toks), LAMBDA, RESTARTS, MOVES, WIDTH, BEAMTOK, seed, int(truth is not None)]
    out = [" ".join(map(str, head))] + [" ".join(map(repr, x)) for x in (lm.lp3, lm.lp2, lm.lp1, lm.q)]
    for w in tid:
        c = collections.Counter(ix[g] for g in w); c[len(signs)] = 1
        out.append(f"{len(c)} " + " ".join(f"{g} {k}" for g, k in c.items()))
    out.append(" ".join(map(str, toks)))
    if truth is not None: out.append(" ".join(map(str, [truth[0][g] for g in signs] + [truth[1]])))
    return "\n".join(out), signs, stream, ix, len(tid)


def solve(pages, lm, truth=None, seed=SEED):
    text, signs, stream, ix, ntype = solve_input(pages, lm, truth, seed)
    p = subprocess.run([BIN], input=text, capture_output=True, text=True, check=True)
    res = {}
    for line in p.stdout.split("\n"):
        if line: f = line.split(); res[f[0]] = dict(fit=float(f[1]), score=float(f[2]), v=[int(x) for x in f[3:]])
    res["best"] = max([k for k in ("beam", "anneal") if k in res], key=lambda k: res[k]["fit"]); v = res[res["best"]]["v"]
    res["letters"] = [(sum(v[ix[g]] for g in w) + v[-1]) % lm.A for w in stream]
    res["signs"] = signs; res["words"], res["types"] = len(stream), ntype
    return res


def shuffled(pages, rnd):
    out = []
    for pg in pages:
        ws = [w for ln in pg for w in ln]; rnd.shuffle(ws); it = iter(ws); out.append([[next(it) for _ in ln] for ln in pg])
    return out


def job(spec, lm, repo, od):
    kind, lang, layout = spec; rnd = random.Random(f"{SEED}-{kind}-{lang}-{layout}"); truth = None
    if kind == "control":
        pages, truth = control(lm, layout, rnd)
        (od / f"control_{lang}_{layout}.lines.jsonl").write_text("".join(json.dumps([list(w) for w in ln]) + "\n" for pg in pages for ln in pg))
    else: pages = timm(repo) if kind == "negative" else voynich(layout)
    row = dict(kind=kind, lang=lang, layout=layout, N=lm.A, anneal_restarts=RESTARTS)
    for order, pg in (("real", pages), ("shuffled", shuffled(pages, rnd))):
        r = solve(pg, lm, truth if order == "real" else None)
        letters = r.pop("letters"); r["start"] = "".join(lm.al[x] for x in letters[:200])
        row[order] = r
        if truth is not None and order == "real":
            row["acc"] = sum(x == y for x, y in zip(letters, lm.plain)) / len(letters)
            for k in [k for k in ("beam", "anneal") if k in r]:
                v = r[k]["v"]; ix = {g: i for i, g in enumerate(r["signs"])}
                row[f"acc_{k}"] = sum((sum(v[ix[g]] for g in w) + v[-1]) % lm.A == y for w, y in zip((w for p in pages for ln in p for w in ln), lm.plain)) / len(letters)
    row["gain"] = row["real"][row["real"]["best"]]["score"] - row["shuffled"][row["shuffled"]["best"]]["score"]
    return row


def load(p): return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []


def main():
    repo, bib, dl, od, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6]
    mx.setup(str(repo), str(dl)); od.mkdir(parents=True, exist_ok=True)
    langs = sys.argv[7:] or ["Latin", "Italian", "Latin26", "Italian26"]
    ctl = {(r["lang"], r["layout"]): r for r in load(od / "control.jsonl")}
    if phase == "control": specs = [("control", l, L) for L in LAYOUTS for l in langs]
    elif phase == "negative": specs = [("negative", l, "B") for l in langs]
    else: specs = [("voynich", l, L) for L in LAYOUTS for l in langs if ctl.get((l, L), {}).get("acc", 0) >= SOLVABLE]
    path = od / f"{phase}.jsonl"; done = {(r["kind"], r["lang"], r["layout"]) for r in load(path)}
    specs = [s for s in specs if s not in done]; lms = {l: LM(bib, l) for l in {s[1] for s in specs}}
    with ThreadPoolExecutor(2) as ex, open(path, "a") as f:
        for r in ex.map(lambda s: job(s, lms[s[1]], repo, od), specs):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(r["kind"], r["lang"], r["layout"], f"gain {r['gain']:+.4f}", f"acc {r['acc']:.3f}" if "acc" in r else "", flush=True)


if __name__ == "__main__":
    main()
