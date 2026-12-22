"""T910: is a paragraph a vocabulary unit within its page? Plan: results/t910/plan.md.

Usage: t910_par.py IVTFF_DIR OUTDIR PHASE
PHASE: selftest | margins | gate READING | placebo | score
C is the pooled share of same-type word pairs inside paragraphs. The null rotates each page's word stream
and re-cuts it at the real paragraph sizes. gate and placebo never count a real C.
"""
import gzip
import hashlib
import json
import random
import statistics
import sys
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t806_tie as T  # noqa: E402

MINW, DRAWS, PLANTS, SHARE, ALPHA, BAR, FPMAX, NSIDE = 10, 1000, 200, .4, .0125, .8, .1, 1.645
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CELLS = [(r, g) for g in "AB" for r in FILES]
TIMM = Path(__file__).resolve().parent.parent / "results/t795"
MAJORITY = 10


def rng_of(label): return random.Random(f"910:{label}")


def load(ivtff, reading, lang):
    """Pages as lists of paragraphs of word ids; paragraphs under MINW words dropped, then pages under two."""
    ids, pages = {}, []
    lines = (Path(ivtff) / FILES[reading]).read_text(encoding="utf-8").split("\n")
    for rows in T.read(lines, lang):
        ps = []
        for words, starts in rows:
            toks = [ids.setdefault(w, len(ids)) for w, _ in words if not any("?" in u for u in w)]
            if starts or not ps: ps.append([])
            ps[-1].extend(toks)
        ps = [p for p in ps if len(p) >= MINW]
        if len(ps) >= 2: pages.append(ps)
    return pages


def margins(pages):
    return dict(pages=len(pages), paragraphs=sum(map(len, pages)), words=sum(len(p) for ps in pages for p in ps))


def pair_count(p):
    return sum(v * v for v in Counter(p).values()) - len(p)


def stat(pages):
    return sum(pair_count(p) for ps in pages for p in ps) / sum(len(p) * (len(p) - 1) for ps in pages for p in ps)


def cut(flat, sizes):
    q, i = [], 0
    for n in sizes:
        q.append(flat[i:i + n]); i += n
    return q


def rotate(pages, rng):
    out = []
    for ps in pages:
        flat = [w for p in ps for w in p]
        s = rng.randrange(1, len(flat))
        out.append(cut(flat[s:] + flat[:s], [len(p) for p in ps]))
    return out


def exchange(pages, rng):
    out = []
    for ps in pages:
        flat = [w for p in ps for w in p]
        rng.shuffle(flat)
        out.append(cut(flat, [len(p) for p in ps]))
    return out


def home(pages, share, rng):
    """Each type gets a home paragraph on its page; each slot with probability share swaps with a token homed in its paragraph."""
    out = []
    for ps in pages:
        sizes = [len(p) for p in ps]
        flat = [w for p in ps for w in p]
        owner = [q for q, n in enumerate(sizes) for _ in range(n)]
        h = {t: rng.choices(range(len(sizes)), weights=sizes)[0] for t in sorted(set(flat))}
        pool = defaultdict(list)
        for i, w in enumerate(flat): pool[h[w]].append(i)
        for i in range(len(flat)):
            if rng.random() < share:
                cand = [j for j in pool[owner[i]] if owner[j] != owner[i]]
                if cand:
                    j = rng.choice(cand)
                    flat[i], flat[j] = flat[j], flat[i]
        out.append(cut(flat, sizes))
    return out


def null_draws(pages, rng, n, kind="rotate"):
    if kind == "exchange": return [stat(exchange(pages, rng)) for _ in range(n)]
    flats = [[w for p in ps for w in p] for ps in pages]
    sizes = [[len(p) for p in ps] for ps in pages]
    den = sum(k * (k - 1) for sz in sizes for k in sz)
    out = []
    for _ in range(n):
        num = 0
        for flat, sz in zip(flats, sizes):
            s = rng.randrange(1, len(flat))
            i = s
            for k in sz:
                num += pair_count(flat[i:i + k] if i + k <= len(flat) else flat[i:] + flat[:i + k - len(flat)]); i = (i + k) % len(flat)
        out.append(num / den)
    return out


def score_of(c, nulls):
    m, sd = statistics.mean(nulls), statistics.stdev(nulls)
    return dict(C=c, null_mean=m, null_sd=sd, D=(c - m) / sd, excess=(c - m) / m, upper=(c + NSIDE * sd - m) / m,
                p=(1 + sum(x >= c for x in nulls)) / (len(nulls) + 1))


def gate_cell(args):
    ivtff, reading, lang = args
    pages, tag = load(ivtff, reading, lang), f"{reading}:{lang}"
    plants, fps = [], []
    for k in range(PLANTS):
        r = rng_of(f"{tag}:plant:{k}")
        w = home(exchange(pages, r), SHARE, r)
        plants.append(score_of(stat(w), null_draws(w, r, DRAWS)))
        r = rng_of(f"{tag}:fp:{k}")
        w = rotate(pages, r)
        fps.append(score_of(stat(w), null_draws(w, r, DRAWS)))
    det = sum(x["p"] < ALPHA for x in plants) / PLANTS
    fp = sum(x["p"] < ALPHA for x in fps) / PLANTS
    status = "control-failed" if fp > FPMAX else "untestable" if det < BAR else "ok"
    return dict(cell=tag, margins=margins(pages), detected=det, false_positive=fp, plant_excess=statistics.mean(x["excess"] for x in plants),
                status=status, plants=[round(x["p"], 6) for x in plants], fps=[round(x["p"], 6) for x in fps])


def timm_texts():
    meta = json.loads((TIMM / "texts.json").read_text())
    return {s: [w for l in gzip.decompress((TIMM / f"texts/seed{s}.txt.gz").read_bytes()).decode().splitlines() for w in l.split()] for s in meta["seeds"]}


def poured(pages, words):
    ids, out, k = {}, [], 0
    for ps in pages:
        q = []
        for p in ps:
            q.append([ids.setdefault(words[k + j], len(ids)) for j in range(len(p))]); k += len(p)
        out.append(q)
    return out


def placebo_cell(args):
    ivtff, reading, lang = args
    pages, tag = load(ivtff, reading, lang), f"{reading}:{lang}"
    res = {}
    for s, words in timm_texts().items():
        w = poured(pages, words)
        res[str(s)] = score_of(stat(w), null_draws(w, rng_of(f"{tag}:timm:{s}"), DRAWS))
    return dict(cell=tag, supported=sum(x["p"] < ALPHA for x in res.values()), texts=len(res), passes=passes(sum(x["p"] < ALPHA for x in res.values())), rows=res)


def passes(n): return n >= MAJORITY


def verdict_cell(sc, gate):
    if gate["status"] != "ok": return gate["status"]
    if sc["p"] < ALPHA: return "supported"
    return "refuted" if sc["upper"] < gate["plant_excess"] else "undecided"


def verdict_language(cells, calls, placebo):
    names = [f"{r} {g}" for r, g in cells]
    for w in ("control-failed", "untestable"):
        if w in calls: return w
    if all(c == "supported" for c in calls):
        return "explained-by-control" if any(placebo) else "supported"
    if all(c == "refuted" for c in calls): return "refuted"
    return "undecided: " + ", ".join(f"{n} {c}" for n, c in zip(names, calls))


def selftest():
    assert rng_of("a").random() == rng_of("a").random() != rng_of("b").random()
    p = [[1, 1, 2, 3], [4, 4, 4]]
    assert pair_count(p[0]) == 2 and pair_count(p[1]) == 6
    assert abs(stat([p]) - 8 / (12 + 6)) < 1e-12
    r = rng_of("t")
    pages = [[[r.randrange(5) for _ in range(12)] for _ in range(3)] for _ in range(4)]
    for f in (rotate, exchange):
        w = f(pages, r)
        assert [[len(x) for x in ps] for ps in w] == [[len(x) for x in ps] for ps in pages]
        assert all(sorted(sum(a, [])) == sorted(sum(b, [])) for a, b in zip(w, pages))
    w = home(pages, SHARE, r)
    assert all(sorted(sum(a, [])) == sorted(sum(b, [])) for a, b in zip(w, pages))
    one = null_draws(pages, rng_of("n"), 5)
    assert len(one) == 5 and all(0 <= x <= 1 for x in one)
    q = rng_of("x"); flats = [[w for p in ps for w in p] for ps in pages]
    q = rng_of("x"); sizes = [[len(p) for p in ps] for ps in pages]
    ref = []
    for f, sz in zip(flats, sizes):
        k = q.randrange(1, len(f)); ref.append(cut(f[k:] + f[:k], sz))
    q = rng_of("x"); num = 0
    for f, sz in zip(flats, sizes):
        k = q.randrange(1, len(f)); i = k
        for n in sz:
            num += pair_count(f[i:i + n] if i + n <= len(f) else f[i:] + f[:i + n - len(f)]); i = (i + n) % len(f)
    assert abs(num / sum(n * (n - 1) for sz in sizes for n in sz) - stat(ref)) < 1e-12
    big = [[[r.randrange(30) for _ in range(40)] for _ in range(3)] for _ in range(30)]
    assert stat(home(big, SHARE, r)) > 1.08 * stat(exchange(big, r))
    assert rotate(big, r) != big and len(set(null_draws(big, r, 20))) > 10
    assert passes(10) and not passes(9) and exchange(big, r) != big
    k = score_of(4, [0, 1, 2, 3, 4]); assert abs(k["p"] - 2 / 6) < 1e-12 and abs(k["excess"] - 1) < 1e-12 and abs(k["upper"] - (4 + NSIDE * k["null_sd"] - 2) / 2) < 1e-12
    g = dict(status="ok", plant_excess=.05)
    sc = lambda p, up: dict(p=p, upper=up)
    assert verdict_cell(sc(.01, 0), g) == "supported" and verdict_cell(sc(.2, .04), g) == "refuted" and verdict_cell(sc(.2, .06), g) == "undecided"
    assert verdict_cell(sc(.001, 0), dict(g, status="untestable")) == "untestable"
    c = [("ZL3b", "B"), ("IT2a", "B")]
    assert verdict_language(c, ["supported"] * 2, [False, False]) == "supported"
    assert verdict_language(c, ["supported"] * 2, [False, True]) == "explained-by-control"
    assert verdict_language(c, ["refuted"] * 2, [True, True]) == "refuted"
    assert verdict_language(c, ["supported", "untestable"], [False] * 2) == "untestable"
    assert verdict_language(c, ["untestable", "control-failed"], [False] * 2) == "control-failed"
    assert verdict_language(c, ["supported", "refuted"], [False] * 2) == "undecided: ZL3b B supported, IT2a B refuted"
    print("selftest ok")


def need(out):
    if (out / "plan.sha256").read_text().split()[0] != hashlib.sha256((out / "plan.md").read_bytes()).hexdigest():
        raise SystemExit("plan.md changed after it was frozen")
    for r, g in CELLS:
        for kind in ("gate", "placebo"):
            if not (out / f"{kind}_{r}_{g}.json").exists(): raise SystemExit(f"{kind} file missing for {r} {g}")


def score(ivtff, out):
    need(out); res = {}
    for r, g in CELLS:
        pages, tag = load(ivtff, r, g), f"{r}:{g}"; gate = json.loads((out / f"gate_{r}_{g}.json").read_text())
        c = stat(pages)
        sc = score_of(c, null_draws(pages, rng_of(f"{tag}:real"), DRAWS))
        ex = score_of(c, null_draws(pages, rng_of(f"{tag}:real_exchange"), DRAWS, "exchange"))
        res[tag] = dict(score=sc, exchange_null=ex, gate={k: gate[k] for k in ("detected", "false_positive", "plant_excess", "status")},
                        call=verdict_cell(sc, gate), placebo=json.loads((out / f"placebo_{r}_{g}.json").read_text())["passes"])
    lang = {}
    for g in "AB":
        cs = [(r, g) for r in FILES]
        lang[g] = verdict_language(cs, [res[f"{r}:{g}"]["call"] for r, _ in cs], [res[f"{r}:{g}"]["placebo"] for r, _ in cs])
    (out / "score.json").write_text(json.dumps(dict(language=lang, cells=res), indent=1) + "\n")
    print(json.dumps(lang)); [print(k, v["call"], round(v["score"]["D"], 2), round(100 * v["score"]["excess"], 2), v["score"]["p"]) for k, v in res.items()]


if __name__ == "__main__":
    ivtff, out, phase = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    if phase == "selftest": selftest()
    elif phase == "margins": print(json.dumps({f"{r} {g}": margins(load(ivtff, r, g)) for r, g in CELLS}))
    elif phase == "gate":
        r, g = sys.argv[4], sys.argv[5]; res = gate_cell((ivtff, r, g))
        (out / f"gate_{r}_{g}.json").write_text(json.dumps(res, indent=1) + "\n"); print({k: v for k, v in res.items() if k not in ("plants", "fps")})
    elif phase == "placebo":
        with ProcessPoolExecutor(4) as ex:
            for res in ex.map(placebo_cell, [(ivtff, r, g) for r, g in CELLS]):
                (out / f"placebo_{res['cell'].replace(':', '_')}.json").write_text(json.dumps(res, indent=1) + "\n"); print(res["cell"], res["supported"], res["texts"], res["passes"])
    elif phase == "score": score(ivtff, out)
