"""T512: Naibbe tables revised at each new quire, T504's reader holding every quire's tables. Plan: results/t512/plan.md.
Usage: PYTHONHASHSEED=0 t512_revised_tables.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, multiprocessing, os, random, re, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import vx  # noqa: E402
import t498_sheet_mutate as T8  # noqa: E402
import t509_deck_fresh as D9  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t459_hands import page_info  # noqa: E402

R = D9.R
F, U, N, T448, SC = R.F, R.U, R.N, R.T448, R.SC
ROLES = ("unigram", "prefix", "suffix")
DECK, FRAC = {"A": 0, "B": 2}, .06
R_GRID = (.05, .1, .2, .4, .7)
FIT_SEEDS, SEEDS = (480, 481, 482), range(500, 505)
QUIRES, DESKS, BASE, GRAMMAR = {}, {}, {}, {}
STRICT, CHECK = False, True  # changed only by t512_explore.py
TOK = re.compile(r"~\d+|" + vx.sc.TOK.pattern)  # ~n marks a made-up spelling in the progressive control


def glyphs(s): return tuple(TOK.findall(s))


def quires(L):
    """Index of the quire set for each page of layout L."""
    info, pages = page_info(), []
    for lang, pg, *_ in zl_lines(vx.REPO):
        if lang == L and (not pages or pages[-1] != pg): pages.append(pg)
    assert len(pages) == len(U.V[L])
    out, k = [], 0
    for i, pg in enumerate(pages):
        k += bool(i) and info[pg]["quire"] != info[pages[i - 1]]["quire"]; out.append(k)
    return out


def column(code): return code.split("_")[0]
def table_of(code): return tuple(code.split("_")[:2])


def revise(old, r, rnd, count):
    """The next quire's tables, each edit drawn by how many entries already hold the result."""
    new = dict(old)
    used = collections.defaultdict(set)
    for c, s in old.items(): used[table_of(c)].add(s)
    for role in ROLES:
        codes = [c for c in old if column(c) == role]
        held = collections.Counter(old[c] for c in codes)
        for c in rnd.sample(codes, round(r * len(codes))):
            cands = []
            for p in T8.edits(glyphs(old[c]), GRAMMAR[role]):
                s = "".join(p)
                if not p or glyphs(s) != p or s in used[table_of(c)]: continue
                if STRICT and any(new[o] == s and o[-1] != c[-1] for o in codes): continue
                cands.append(s)
            count["tried"] += 1
            if not cands: count["stuck"] += 1; continue
            w = [held[s] for s in cands]
            if any(w): s = rnd.choices(cands, w)[0]
            else: s = rnd.choice(cands); count["fallback"] += 1
            used[table_of(c)].remove(old[c]); used[table_of(c)].add(s); new[c] = s
    return new


def progressive(n, r, rnd):
    """Control tables: round(138 (1-r)^k) first entries per column left at quire k, every new spelling unique."""
    out, mark = [BASE], 0
    first = {role: [c for c in BASE if column(c) == role] for role in ROLES}
    size = {role: len(v) for role, v in first.items()}
    for q in range(1, n):
        tab = dict(out[-1])
        for role in ROLES:
            later = [c for c in BASE if column(c) == role and c not in set(first[role])]
            gone = rnd.sample(first[role], len(first[role]) - round(size[role] * (1 - r) ** q))
            for c in gone + rnd.sample(later, round(r * len(later))):
                mark += 1; tab[c] = f"~{mark}{tab[c]}"
            first[role] = [c for c in first[role] if c not in set(gone)]
        out.append(tab)
    return out


class Desk:
    """One quire's tables, as the scribe and the reader hold them."""
    def __init__(self, tab):
        self.G = tab
        self.unigrams = {s for c, s in tab.items() if column(c) == "unigram"}
        maps = {role: {} for role in ROLES}
        self.UNI, self.PRE, self.SUF = {}, {}, {}
        reader = dict(zip(ROLES, (self.UNI, self.PRE, self.SUF)))
        for c, s in tab.items():
            role, t, a = c.split("_"); maps[role][s] = a; reader[role].setdefault(s, []).append((t, a))
        self.MAPS = (maps["unigram"], maps["prefix"], maps["suffix"], set(tab.values()))
        cat = collections.defaultdict(set)
        pre = [(c, s) for c, s in tab.items() if column(c) == "prefix"]
        suf = [(c, s) for c, s in tab.items() if column(c) == "suffix"]
        for p, a in pre:
            for q, b in suf: cat[a + b].add((p, q))
        # words with one letter reading pass even if two tables spell them alike
        self.catalog = {w: v for w, v in cat.items() if len({(p[-1], q[-1]) for p, q in v}) > 1}
        if not CHECK: self.unigrams, self.catalog = set(), {}
        self.LONGEST = max(max(len(glyphs(s)) for s in self.UNI),
                           max(len(glyphs(s)) for s in self.PRE) + max(len(glyphs(s)) for s in self.SUF))
        self.parse, self.undo, self.cands, self.read = {}, {}, {}, {}

    def use(self):
        N.G, N.MAPS = self.G, self.MAPS
        N.cipher.unigram_glyphs, N.cipher.bigram_catalog = self.unigrams, self.catalog
        U.PARSE, U.UNDO = self.parse, self.undo
        F.UNI, F.PRE, F.SUF, F.LONGEST = self.UNI, self.PRE, self.SUF, self.LONGEST
        R.CANDS, R.READ = self.cands, self.read


def desks(kind, L, r, seed):
    key = kind, L, r, seed
    if key not in DESKS:
        n, rnd, count = QUIRES[L][-1] + 1, random.Random(f"t512-{seed}"), collections.Counter()
        if kind == "progressive": tabs = progressive(n, r, rnd)
        else:
            tabs = [BASE]
            for _ in range(1, n): tabs.append(revise(tabs[-1], r, rnd, count) if r else BASE)
        DESKS.clear()  # one text's desks at a time
        made = {}
        DESKS[key] = [made.setdefault(id(t), Desk(t)) for t in tabs], count
    return DESKS[key]


class Pages:
    """The page skeletons; taking a page puts its quire's tables on the desk."""
    def __init__(self, sk, L, ds): self.sk, self.L, self.ds = sk, L, ds

    def __iter__(self):
        for i, page in enumerate(self.sk):
            self.ds[QUIRES[self.L][i]].use(); yield page


def text(kind, L, r, seed):
    ds = desks(kind, L, r, seed)[0]
    R.use(DECK[L]); ds[0].use()
    sk = U.SK[L]; U.SK[L] = Pages(sk, L, ds)
    try: return F.text(L, FRAC, seed)
    finally: U.SK[L] = sk


def recover(T, truth, L, ds):
    got = []
    for i, pg in enumerate(T):
        ds[QUIRES[L][i]].use()
        got += [x for para in pg for ln in para for x in R.read_line(ln, FRAC, F.Q[L])]
    return F.share_right(got, truth)


def stem(kind, L, r, seed):
    return f"r2_q{round(F.Q[L] * 100):03d}_m025_fixed_s{DECK[L] * 1000:04d}_f006_{'prog' if kind == 'progressive' else 'rev'}{round(r * 100):03d}_{L}_seed{seed}"


def save(T, name):
    (OUT / f"{name}.lines.jsonl").write_text(F.dump(T))
    layout = [[[len(ln) for ln in para] for para in page] for page in T]
    (OUT / f"{name}.layout.json").write_text(json.dumps(layout, separators=(",", ":")) + "\n")


def progressive_job(job):
    L, r, seed = job
    T = text("progressive", L, r, seed)[0]; save(T, stem("progressive", L, r, seed))
    return SC.drift(SC.equal_pages(T))


def run(job):
    L, r, seed = job
    try: T, truth = text("revise", L, r, seed)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    ds, count = desks("revise", L, r, seed)
    save(T, stem("revise", L, r, seed))
    rec = recover(T, truth, L, ds)
    last = ds[-1]
    shared = sum(len(v) for d in (last.UNI, last.PRE, last.SUF) for v in d.values() if len({a for _, a in v}) > 1)
    m = R.measure(T)
    return job, {**m, "misses": T448.misses(m["t448"], TV[L]["t448"]), "match": {k: SC.match(k, m["t448"][k], TV[L]["t448"][k]) for k in T448.KEYS},
                 "recovered": rec, "gates": D9.gate_measures(N.flat(T)), "quires": len(ds), "shared_entries": shared, **count}


TV = {}

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    R.setup()
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent
    N.glyphs = glyphs
    BASE.update(N.G)
    for role in ROLES: GRAMMAR[role] = set().union(*(T8.pairs(glyphs(s)) for c, s in BASE.items() if column(c) == role))
    for L in "AB": QUIRES[L] = quires(L); TV[L] = R.measure(U.V[L])
    pool = multiprocessing.get_context("fork").Pool(2)
    res = {"voynich": {L: {**TV[L], "gates": D9.gate_measures(N.flat(U.V[L]))} for L in "AB"}, "quires": {L: QUIRES[L][-1] + 1 for L in "AB"}}
    md = ["## T512 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.",
          "Table sets (quires): " + ", ".join(f"{L} {QUIRES[L][-1] + 1}" for L in "AB") + "."]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def stop(verdict):
        res["verdict"] = verdict; json.dump(res, open(OUT / "t512.json", "w"), indent=1); print("verdict:", verdict); sys.exit()

    def jobs(js, tag):
        out = {}
        for j, x in pool.imap_unordered(run, js, 1):
            out[j] = x
            print(tag, j, x.get("undecodable") or (round(x["recovered"], 4), round(x["t448"]["drift"][0], 3), round(x["near"], 3), x["misses"]), file=sys.stderr, flush=True)
            res.setdefault(tag, {})["|".join(map(str, j))] = {k: v for k, v in x.items() if k != "t448"} | ({"traits": x["t448"]} if "t448" in x else {})
            json.dump(res, open(OUT / "t512.json", "w"), indent=1)
        return out

    # control 1: r = 0
    pairs = [("B", i, RES / f"t509/{D9.NAME}_seed{i}.lines.jsonl") for i in range(480, 485)]
    pairs += [("A", i, RES / f"t489/r2_q050_m025_f006_A_seed{i}.lines.jsonl") for i in range(1, 6)]
    same = {L: sum(F.dump(text("revise", L, 0, i)[0]) == p.read_text() for l, i, p in pairs if l == L) for L in "AB"}
    res["reproduced"] = same
    say("", "### 1. r = 0", "", f"B against T509 seeds 480-484: {same['B']}/5 byte-identical.", f"A against T489 f .06 seeds 1-5: {same['A']}/5 byte-identical.")
    if same != {"A": 5, "B": 5}: stop("control-failed")

    # control 2: progressive tables make drift
    d = pool.map(progressive_job, [("B", R_GRID[-1], i) for i in range(480, 485)], 1)
    res["progressive"] = d
    passed = sum(rho >= .1 and p < .01 for rho, p in d)
    say("", f"### 2. Progressive tables, r = {R_GRID[-1]}, B", "", "| Seed | Drift rho | p |", "|---:|---:|---:|",
        *(f"| {480 + i} | {rho:+.3f} | {p:.3f} |" for i, (rho, p) in enumerate(d)), "", f"Positive in {passed} of 5: {'pass' if passed >= 4 else 'FAIL'}")
    if passed < 4: stop("control-failed")

    # fit on B
    fit = jobs([("B", r, i) for r in (0, *R_GRID) for i in FIT_SEEDS], "fit")
    elig = [r for r in R_GRID if all("undecodable" not in fit["B", r, i] and fit["B", r, i]["recovered"] >= .99 for i in FIT_SEEDS)
            and sum(fit["B", r, i]["match"]["drift"] for i in FIT_SEEDS) >= 2]
    res["eligible"] = elig
    say("", "### Reader on the fit seeds (B)", "", "| r | " + " | ".join(map(str, FIT_SEEDS)) + " |", "|---:|" + "---:|" * 3,
        *(f"| {r} | " + " | ".join("undecodable" if "undecodable" in fit["B", r, i] else f"{fit['B', r, i]['recovered']:.2%}" for i in FIT_SEEDS) + " |" for r in (0, *R_GRID)))
    if not elig: stop("refuted")
    n = lambda r: [len(fit["B", r, i]["misses"]) for i in FIT_SEEDS]
    best = min(elig, key=lambda r: (statistics.median(n(r)), statistics.mean(n(r)), r))
    res["chosen"] = best
    say("", f"Eligible r: {elig}. Chosen: {best}.")

    # verdict seeds
    ver = jobs([(L, best, i) for L in "BA" for i in SEEDS], "verdict_runs")
    low = [j for j, x in ver.items() if "undecodable" in x or x["recovered"] < .99]
    say("", "### 3. Reader on the verdict seeds", "", "| Layout | Seed | Recovered |", "|---|---:|---:|",
        *(f"| {L} | {i} | " + ("undecodable" if "undecodable" in ver[L, best, i] else f"{ver[L, best, i]['recovered']:.2%}") + " |" for L in "BA" for i in SEEDS),
        "", f"All at 99% or more: {not low}")
    if low: stop("control-failed")
    ok = all(sum(ver[L, best, i]["match"][k] for i in SEEDS) >= 3 for L in "AB" for k in ("drift", "near"))
    miss = statistics.median(len(ver["B", best, i]["misses"]) for i in SEEDS)
    stop("favored" if ok and miss <= 2 else "undecided")
