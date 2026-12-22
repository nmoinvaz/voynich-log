"""T814 stage 1 generation. Plan: results/t814/plan.md.

Build the full-model (T580/T535) ciphers of the Latin Bible, Pliny 20-27 and the Italian
Bible at the Voynich A and B section sizes, and record the cipher unit of every written word.
The generators run unchanged; only the plaintext unit list is swapped in (T536's use_text
pattern: M.U.UNITS["Latin"]). seg_lift, the solver and every rule never see True splits or
Voynich output; they see only the cipher's word types.

Usage: PYTHONHASHSEED=0 python3 -P -s -B t814_gen.py REPO BIBLES WORK DL OUTDIR SLOTDL t535|t580 [latin|pliny|italian]
"""
import collections, hashlib, json, os, re, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t536_other_plaintexts as Q  # noqa: E402  (plaintext loaders; M, vx, DL)

TEXT = sys.argv[7]
ONLY = sys.argv[8] if len(sys.argv) > 8 else None
if TEXT == "t580":
    import t580_soft_cap_run_on as G
    M, F, S22, N, W = G.M, G.F, G.S22, G.E.LIFT.N, G.E.W
    STORED, STEM, SEED = "t580", "B_seed900", 900
else:
    import t535_combined_edge as G
    M, F, S22, N, W = G.M, G.C.F, G.S22, G.N, None
    STORED, STEM, SEED = "t535", "B_seed610", 610
RES, OUT = HERE.parent / "results", Path(sys.argv[5]).resolve()
LETTERS = 56000
PLAINS = ("latin", "pliny", "italian")


class Rec:
    cur, draws, bad = None, {}, 0


REC = Rec()


class Units(list):
    def __getitem__(self, i):
        if isinstance(i, int):
            REC.cur = i
        return list.__getitem__(self, i)


def halves(unit, x):
    exact, changed = [], []
    for k in range(1, len(x)):
        if not any(a == unit[0] for _, a in M.F.PRE.get("".join(x[:k]), ())): continue
        if any(a == unit[1] for _, a in M.F.SUF.get("".join(x[k:]), ())): exact.append(k)
        elif any(a == unit[1] for h in M.U.F for _, a in M.F.SUF.get("".join(x[k:-1]) + h, ())): changed.append(k)
    found = exact or changed
    return found[0] if found else None


def recorder(orig):
    def word(self, unit, last):
        w = orig(self, unit, last)
        if REC.cur is not None:
            g = N.glyphs(w); m = halves(unit, g) if len(unit) == 2 else None
            if W is not None and len(unit) == 2 and W.halves(unit, g) != m: REC.bad += 1
            REC.draws[REC.cur] = (unit, g, m)
        return w
    return word


def wrap(place):
    def run(units, q, seed, f):
        REC.cur, REC.draws = None, {}
        was = N.Scribe.word; N.Scribe.word = recorder(was)
        try: return place(Units(units), q, seed, f)
        finally: N.Scribe.word = was; REC.cur = None
    return run


def parts_of(draws):
    out = []
    for i in range(len(draws)):
        u, g, m = draws[i]
        if len(u) == 1: out.append(("U", g, u))
        elif m is None: out.append(("B", g, u))
        else: out += [("P", g[:m], u[0]), ("S", g[m:], u[1])]
    return out


def records(X):
    assert sorted(REC.draws) == list(range(len(REC.draws)))
    it, out = iter(parts_of(REC.draws)), []
    for pg in X:
        for para in pg:
            for ln in para:
                line = []
                for w in ln:
                    word_, k = [], 0
                    while k < len(w):
                        role, g, a = next(it)
                        assert w[k:k + len(g)] == g, (w, g)
                        word_.append([role, "".join(g), a]); k += len(g)
                    assert k == len(w)
                    line.append(word_)
                out.append(line)
    assert next(it, None) is None, "plaintext units drawn but not placed"
    return out


def pliny_books(a, b):
    s = (Q.DL / "pliny/phi0978.phi001.perseus-lat2.xml").read_text(encoding="utf-8")
    ta = s.find(f'<div type="textpart" subtype="book" n="{a}">')
    tb = s.find(f'<div type="textpart" subtype="book" n="{b + 1}">', ta) if b + 1 <= 27 else -1
    s = s[ta:tb if tb > 0 else len(s)]
    for tag in ("note", "bibl", "head"):
        s = re.sub(rf"<{tag}\b[^>]*/>", " ", s); s = re.sub(rf"<{tag}\b.*?</{tag}>", " ", s, flags=re.S)
    return Q.runs(Q.html.unescape(re.sub(r"<[^>]+>", " ", s)))


def plaintexts_texts():
    out = {}
    out["latin"] = Q.cipher_letters(Q.vx.bible("Latin"))
    out["italian"] = Q.cipher_letters(Q.vx.bible("Italian"))
    out["pliny"] = Q.cipher_letters(pliny_books(20, 27))
    return out


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    import mx  # noqa: E402
    mx.setup(str(Path(sys.argv[1]).resolve()), str(Path(sys.argv[4]).resolve()))
    Q.DL = Path(sys.argv[4]).resolve()
    OUT.mkdir(parents=True, exist_ok=True)
    units_sub = OUT / "units"; units_sub.mkdir(exist_ok=True)
    if TEXT == "t580":
        dir_ = OUT; (dir_ / "grid").mkdir(exist_ok=True)
        G.setup(dir_); G.E.place = wrap(G.E.place)
        gen = lambda L: G.make(.25, L, .05, SEED)
        truth_of = lambda t: t[1]
    else:
        G.C.setup(); G.K.T8.edits = G.K.edits; G.C.F.place = wrap(G.C.F.place)
        gen = lambda L: G.generate(("full", L, SEED))[0]
    raws = plaintexts_texts()
    len_by = {n: len(s) for n, s in raws.items()}
    print(json.dumps({"letters_available": len_by}), flush=True)
    for n in PLAINS:
        if len(raws[n]) < LETTERS: raise SystemExit(f"{n} has only {len(raws[n])} letters, need {LETTERS}")
    texts = {n: Q.units(raws[n][:LETTERS]) for n in PLAINS}
    assert texts["latin"] == M.U.UNITS["Latin"], "latin units changed"
    for n in PLAINS:
        if ONLY and n != ONLY: continue
        for L in ("A", "B"):
            M.U.UNITS["Latin"] = texts[n]
            M.DESKS.clear(); M.R.step.cache_clear()
            X, truth = gen(L)
            rec = records(X)
            (units_sub / f"{TEXT}_{n}_{L}.jsonl").write_text("".join(json.dumps(ln, separators=(",", ":")) + "\n" for ln in rec))
            lines = F.dump(X)
            same = (n == "latin" and L == "B") and lines == (RES / STORED / f"{STEM}.lines.jsonl").read_text()
            info = dict(style=TEXT, plain=n, section=L, words=sum(len(ln) for ln in rec), units=sum(len(w) for ln in rec for w in ln),
                        letters=sum(len(u[2]) for ln in rec for w in ln for u in w), reproduces_stored_B=same)
            print(json.dumps(info), flush=True)
    print("done", flush=True)