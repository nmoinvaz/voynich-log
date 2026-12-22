"""T552: trait bands from the manuscript's own quire-to-quire spread. Plan and rule: results/t552/plan.md.
Delete-one-quire jackknife 95% interval per T448 trait (and h2 etc.) and language section, from the ZL3b $Q codes.
Stages (each writes a cache in OUT/cache and can be rerun):  voynich | seeds | latin | models | report
Usage: PYTHONHASHSEED=0 python3 -P -s -B t552_quire_jackknife.py REPO BIBLES WORK DL OUT STAGE [NPROC]"""
import json, math, multiprocessing, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import gates  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t252_joins import joins  # noqa: E402
from t459_hands import page_info  # noqa: E402

KEYS = T4.KEYS
EXTRA = ["single", "h2c", "h2g", "edge_bits", "split"]
TQ = {11: 2.2281, 9: 2.3060}  # t(.975, n-1) for the n quires of A and B (verified in controls)
RES = HERE.parent / "results"
CUT = {}  # drift: the pages' fixed 80-word draws, set per measured text


def named_structure(L, info):
    """SC.structure(L) with each page's name and quire."""
    pages, names, last = [], [], None
    for lang, pg, ws, st, _ in zl_lines(vx.REPO):
        if lang != L: continue
        if pg != last: pages.append([]); names.append(pg); last = pg
        if st or not pages[-1]: pages[-1].append([])
        pages[-1][-1].append([tuple(w) for w in ws])
    return pages, names, [info[p]["quire"] for p in names]


def extras(T):
    lines = [ln for pg in T for para in pg for ln in para]
    ch = [[list("".join(w)) for w in ln] for ln in lines]
    return {"single": gates.singleton_share(lines), "h2c": gates.h2(ch), "h2g": gates.h2(lines),
            "edge_bits": gates.edge_excess(lines), "split": joins(SC.words(T))[1]}


def measure(T, seed=T4.SEED):
    m = T4.measures(T, seed); m.update(extras(T)); return m


def piece(kind, L, half, q):
    """One evaluation: the section (kind 'v') or Latin half laid into the section's layout, with quire q removed (None: nothing)."""
    key = (kind, L, half)
    if CUT.get("key") != key:
        CUT.clear(); CUT["key"] = key
        if kind == "v": CUT["T"], CUT["qs"] = V[L][0], V[L][2]
        else:
            CUT["T"] = latin_text(half, L)[0]; CUT["qs"] = V[L][2][:len(CUT["T"])]
        T = CUT["T"]; eq = SC.equal_pages(T); idx = [i for i, p in enumerate(SC.page_words(T)) if len(p) >= 80]
        CUT["cuts"] = dict(zip(idx, eq))
    T, qs = CUT["T"], CUT["qs"]
    drop = {i for i, x in enumerate(qs) if x == q} if q is not None else set()
    keep = [i for i in range(len(T)) if i not in drop]; use = [CUT["cuts"][i] for i in keep if i in CUT["cuts"]]
    orig = SC.equal_pages; SC.equal_pages = lambda _T: use
    try: return measure([T[i] for i in keep])
    finally: SC.equal_pages = orig


def val(m, k): return m[k][0] if k == "drift" else m[k]


def interval(full, loo, k):
    n = len(loo); xs = [val(m, k) for m in loo.values()]; mean = sum(xs) / n
    se = math.sqrt((n - 1) / n * sum((x - mean) ** 2 for x in xs)); t = TQ[n]; c = val(full, k)
    return {"full": c, "lo": c - t * se, "hi": c + t * se, "se": se, "n": n, "loo_min": min(xs), "loo_max": max(xs)}


def intervals(full, loo): return {k: interval(full, loo, k) for k in KEYS + EXTRA}


def latin_text(half, L):
    ws = [w for w in map(T4.norm, vx.bible("Latin")[:60000]) if w]
    s = [tuple(w) for w in ws]; part = s[:30000] if half == 0 else s[30000:60000]
    sk = SC.skeleton(V[L][0]); vm = SC.mean_len(SC.words(V[L][0]))
    return SC.wrap_into(part, sk, SC.mean_len(part[:20000]) / vm), len(ws)


def load_text(prefix):
    lay = json.load(open(f"{prefix}.layout.json")); it = (json.loads(x) for x in open(f"{prefix}.lines.jsonl")); T = []
    for page in lay:
        T.append([[[tuple(w) for w in next(it)] for _ in para] for para in page])
    assert next(it, None) is None
    return T


def models():
    """name -> {L: [(seed, prefix)]}"""
    d = {}
    def add(name, base, pat, seeds, sub=""):
        for L in "AB": d.setdefault(name, {})[L] = [(s, str(RES / base / (pat.format(L=L, s=s)))) for s in seeds]
    add("T533", "t533", "{L}_seed{s}", range(600, 605)); add("T535", "t535", "{L}_seed{s}", range(610, 615))
    add("T539", "t539", "{L}_seed{s}", range(630, 635))
    add("T543 Italian", "t543", "italian_{L}_seed{s}", [650]); add("T543 Pliny", "t543", "pliny20_{L}_seed{s}", [650])
    add("T544", "t544", "{L}_seed{s}", range(660, 665))
    add("T546 half", "t546", "{L}_seed{s}", range(680, 685)); add("T546 cell", "t546/cell", "{L}_seed{s}", range(680, 685))
    return d


def run_job(a):
    kind = a[0]; name = "_".join(str(x) for x in (a[:4] if kind == "model" else a)).replace(" ", "_")
    p = OUT / "cache" / f"{name}.json"
    if p.exists(): return name
    if kind in ("v", "l"): r = piece(*a)
    elif kind == "seed": r = measure(V[a[1]][0], a[2])
    elif kind == "model": r = measure(load_text(a[4]), T4.SEED)
    p.parent.mkdir(exist_ok=True); p.write_text(json.dumps(r)); return name


V, OUT = {}, None


def setup(argv):
    mx.setup(argv[1], argv[4]); info = page_info(Path(argv[1]) / "voynich_20261028/data/ZL3b-n.txt")
    for L in "AB": V[L] = named_structure(L, info)


def jobs_for(stage):
    quires = {L: sorted(set(V[L][2])) for L in "AB"}
    if stage == "voynich": return [("v", L, 0, q) for L in "AB" for q in [None] + quires[L]]
    if stage == "seeds": return [("seed", L, s) for L in "AB" for s in (1, 2, 3, 4, 5)]
    if stage == "latin": return [("l", L, h, q) for h in (0, 1) for L in "AB" for q in [None] + quires[L]]
    if stage == "models": return [("model", nm, L, s, p) for nm, d in models().items() for L in "AB" for s, p in d[L]]


def main():
    global OUT
    setup(sys.argv); OUT = Path(sys.argv[5]); stage = sys.argv[6]; n = int(sys.argv[7]) if len(sys.argv) > 7 else 4
    (OUT / "cache").mkdir(parents=True, exist_ok=True)
    jobs = jobs_for(stage)
    with multiprocessing.get_context("fork").Pool(n) as pool:
        for i, name in enumerate(pool.imap(run_job, jobs, 1)): print(i + 1, len(jobs), name, flush=True)


if __name__ == "__main__":
    main()
