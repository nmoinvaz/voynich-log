"""T475 shared pieces: T423's mdl units on the Voynich (T538's stream, rebuilt per paragraph), Naibbe-coded Latin with a crib
planted at page starts, crib pinning as in T363, and one pinned solve. Call init(repo, bible, dl, moves, restarts) first.
Units are read as T423 reads them: each unit is one plaintext letter."""
import atexit, collections, csv, os, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402
import t362_square as Q  # noqa: E402
import t420_naibbe_oracle as O  # noqa: E402
import t423_halves_solve as H  # noqa: E402
from t346_decode import bible_letters, clean  # noqa: E402

S = C.S
SEED = 475
CRIBS = {"In nomine Domini amen": ("Latin", "open"), "In nomine Patris et Filii et Spiritus Sancti amen": ("Latin", "open"),
         "Incipit liber": ("Latin", "open"), "Al nome di Dio amen": ("Italian", "open"), "In nome di Dio amen": ("Italian", "open"),
         "In gottes namen amen": ("German", "open"), "Deo gratias amen": ("Latin", "close"), "Explicit": ("Latin", "close")}
PLANT = "In nomine Domini amen"
ARGS, CACHE = None, {}


def init(repo, bib, dl, moves, restarts):
    global ARGS
    ARGS = (Path(repo).resolve(), Path(bib).resolve(), Path(dl).resolve()); mx.setup(str(ARGS[0]), str(ARGS[2]))
    S.init(ARGS, moves, restarts); C.init(ARGS, moves, restarts); O.ARGS = ARGS; H.ARGS = ARGS


def letters(phrase): return "".join(clean(w) for w in phrase.split())


def scrambled(s, key):
    r = random.Random(f"{SEED}-scramble-{key}"); x = list(s)
    while "".join(x) == s: r.shuffle(x)
    return "".join(x)


def lm_for(lang):
    if lang not in CACHE:
        lm = O.lm_from(bible_letters(ARGS[1], lang, "tail")); path = S.lpfile(lm); del lm.lp
        atexit.register(lambda: os.path.exists(path) and os.unlink(path)); CACHE[lang] = lm
    return CACHE[lang]


def ids_of(units):
    """T423's token ids: unit types seen MINCOUNT+ times, ranked by count then unit; others -1."""
    c = collections.Counter(units)
    tid = {t: i for i, t in enumerate(sorted((t for t in c if c[t] >= S.MINCOUNT), key=lambda t: (-c[t], t)))}
    return [tid.get(t, -1) for t in units], len(tid)


def voynich(layout):
    """T538's unit stream for a layout, cut per paragraph. Returns dict(paras, starts, ends, seq, types)."""
    if ("v", layout) in CACHE: return CACHE[("v", layout)]
    repo = ARGS[0]; pages = C.layout_pages(repo, layout)
    bp = H.segment(pages, "mdl", random.Random(f"{H.SEED}-seg-{layout}"))
    an = {w: u for pg, ub in zip(pages, bp) for w, u in zip(pg, ub)}
    paras = Q.layout_units(repo, layout); flat, starts, ends = [], [], []
    for p in paras:
        starts.append(len(flat))
        for l in p["lines"]:
            for w in l: flat += an[w]
        ends.append(len(flat))
    ref = [u for pg in bp for ub in pg for u in ub]
    assert flat == ref, "paragraph order differs from page order"
    seq, nt = C.stream(bp); ids, n2 = ids_of(flat)
    assert seq == ids and nt == n2
    CACHE[("v", layout)] = out = dict(paras=paras, starts=starts, ends=ends, seq=seq, types=nt)
    return out


def places(paras):
    """T363's places: paragraph 0 and each section's first paragraph open; each section's last paragraph closes."""
    first, last = {}, {}
    for i, u in enumerate(paras): first.setdefault(u["sec"], i); last[u["sec"]] = i
    return sorted(set(first.values()) | {0}), sorted(set(last.values()))


def naibbe_tables(repo):
    R = Path(repo) / "voynich_20261028/controls"; rev = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in csv.DictReader(open(R / "references/naibbe_tables.csv", encoding="utf-8-sig")):
        role, _, let = r["code"].split("_"); rev[role[0].upper()][let].add(r["glyphs"])
    return {k: {l: sorted(g) for l, g in v.items()} for k, v in rev.items()}


def naibbe(seed, plants):
    """T538's Naibbe text (first 23,000 words, 250-word pages) with each (page, letters) in plants written over the page's first
    units, glyphs drawn from that unit's role table; split blindly with T423's mdl segmenter at T538's seed.
    Returns dict(starts per page, seq, types, planted units per page)."""
    key = ("n", seed, tuple(plants))
    if key in CACHE: return CACHE[key]
    repo = ARGS[0]; tpages, truth, _, _ = O.parse(repo); rev = naibbe_tables(repo); rnd = random.Random(f"{SEED}-plant-{seed}")
    tpages = [list(pg) for pg in tpages]
    for pg, lets in plants:
        j = 0; new = []
        for w in tpages[pg]:
            nu = []
            for role, g in w:
                if j < len(lets):
                    opts = rev[role][lets[j]]; assert opts, (role, lets[j])
                    g = rnd.choice(opts); j += 1
                nu.append((role, g))
            new.append(tuple(nu))
        assert j == len(lets), "page too short for the crib"
        tpages[pg] = new
    glyph_pages = [[tuple(H.G.findall("".join(u[1] for u in w))) for w in pg] for pg in tpages]
    bp = H.segment(glyph_pages, "mdl", random.Random(f"{H.SEED}-mdl-{seed}"))
    flat, starts = [], []
    for pg in bp:
        starts.append(len(flat))
        for w in pg: flat += w
    seq, nt = ids_of(flat)
    CACHE[key] = out = dict(starts=starts, seq=seq, types=nt)
    return out


def fix(toks, at, lets, lm):
    """Force lets onto toks[at:]; returns the fixed dict and the number of tokens whose type already had another letter."""
    ix = {c: i for i, c in enumerate(lm.al)}; fx, conflicts = {}, 0; at = max(at, 0)
    for t, c in zip(toks[at:at + len(lets)], lets):
        if t < 0 or c not in ix: continue
        if fx.get(t, ix[c]) != ix[c]: conflicts += 1; continue
        fx[t] = ix[c]
    return fx, conflicts


def pinned_solve(seq, at, lets, lang, seed_label):
    """One solve of the stream with lets pinned from token at on. Returns dict(score, nfixed, conflicts, text) or score None when
    a type would need two letters more than once."""
    lm = lm_for(lang); fx, conf = fix(seq, at, lets, lm)
    out = dict(conflicts=conf, nfixed=len(fx))
    if conf > 1: return dict(out, score=None)
    rnd = random.Random(f"{SEED}-{seed_label}")
    s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False, None, fx)
    return dict(out, score=s, text="".join(lm.al[K[t]] if t >= 0 else "." for t in seq[at:at + 60]))
