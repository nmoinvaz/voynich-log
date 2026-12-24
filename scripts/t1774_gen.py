"""T1774: regenerate one model's text at its registered setting. Imports the model's script, never edits it.
Usage: t1774_gen.py MODEL SECTION SEED TEXT_OUT CHECK_OUT WORKDIR"""
import collections, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
MODEL, L, SEED, TEXT, CHECK, WORK = sys.argv[1], sys.argv[2], int(sys.argv[3]), Path(sys.argv[4]), Path(sys.argv[5]), Path(sys.argv[6])
REPO = Path.home() / "Source/voynich-research"
DL = Path.home() / "Source/voynich-log/dl"
RES = HERE.parent / "results"
OUTDIR = WORK / f"{MODEL}_{L}_{SEED}"
# the argv the model scripts read: REPO BIBLES WORK DL OUTDIR SLOTDL
sys.argv = [sys.argv[0], str(REPO), str(DL / "bible"), str(HERE.parent / "unused"), str(DL), str(OUTDIR), str(OUTDIR / "slot")]


def jsonl(T): return "".join(json.dumps([list(w) for w in ln]) + "\n" for pg in T for para in pg for ln in para)


def t213():
    import mx, t213_model3 as X
    mx.setup(sys.argv[1], sys.argv[4])
    T = X.Junction(X.structure(L), L).generate(2, 9, seed=SEED)
    r = X.traits(T)
    return jsonl(T), None, {"edge": round(r["edge"], 3), "types": r["types"]}


def t333_setup(X, mx):
    mx.setup(sys.argv[1], sys.argv[4])
    repo, bib, dl = REPO, DL / "bible", DL
    cfg = json.loads((RES / "t241/German__W.json").read_text())["layouts"][L]
    V = X.structure(L); sk = X.skeleton(V); ratio = X.edge_ratio(V); M = X.C.margin_ratio(V)
    N = X.Naibbe(repo / "voynich_20261028/controls/references/naibbe_tables.csv")
    hab = dict(lam=1.15 if L == "A" else 1.3, phi=1 if L == "A" else .05)
    return repo, bib, dl, cfg, V, sk, ratio, M, N, hab


def t333():
    import mx, t333_separable_edge as X
    repo, bib, dl, cfg, V, sk, ratio, M, N, hab = t333_setup(X, mx)
    G, Cs = X.start_ratio(V)
    tv, dv = X.traits(V), X.dist(V)
    toks = X.L250.setup(N, V, "German", bib, dl, L); X.L250.setup(N, V, "English", bib, dl, L)
    T0, _ = X.L250.generate(N, toks, sk, 1.0, ratio, 0, 0, 3, 1)
    sc = X.mean_len([w for pg in T0 for p in pg for l in p for w in l]) / X.mean_len(X.words(V))
    rho = {"A": 1, "B": .25}[L]
    T, _ = X.generate(N, toks, sk, sc, ratio, M, G, Cs, cfg["beta"], cfg["gamma"], cfg["sigma"], SEED, rho, **hab)
    return jsonl(T), None, {"scorecard_misses": len(X.L250.score(T, tv, dv)[1])}


def t335():
    import mx, t335_left_to_right as X
    repo, bib, dl, cfg, V, sk, ratio, M, N, hab = t333_setup(X, mx)
    TB = X.Tables(V)
    allf = collections.Counter(w[0] for pg in V for para in pg for ln in para for w in ln)
    Pg = {g: v / sum(allf.values()) for g, v in allf.items()}
    tv, dv = X.traits(V), X.dist(V)
    toks = X.L250.setup(N, V, "German", bib, dl, L); ctl = X.L250.setup(N, V, "English", bib, dl, L)
    by_g, spell, _ = X.glyph_tables(TB, toks); X.glyph_tables(TB, ctl)
    T, _ = X.generate(TB, by_g, spell, Pg, toks, sk, ratio, M, 1, cfg["gamma"], cfg["sigma"], SEED, **hab)
    return jsonl(T), None, {"scorecard_misses": len(X.L250.score(T, tv, dv)[1])}


def t466():
    import t466_unfitted as X
    X.setup()
    OUTDIR.mkdir(parents=True, exist_ok=True)
    T = X.run("Latin", L, "r2", .5, .25, seed=None if SEED == 461 else SEED)
    X.save(T, "text")
    saved = RES / f"t466/r2_q050_m025_latin_{L}.lines.jsonl" if SEED == 461 else None
    return (OUTDIR / "text.lines.jsonl").read_text(), saved, {}


def t467():
    import mx, t467_walk_junction as X
    mx.setup(sys.argv[1], sys.argv[4])
    X.V[L] = X.SC.structure(L); X.TV[L] = X.T4.measures(X.V[L], X.T4.SEED); X.TAB[L] = X.TW.table(X.SC.words(X.V[L]))
    X.LINK[L] = X.chart(X.V[L], X.TAB[L][0])
    T = X.run((L, .4, "jump", .5, False, SEED))["T"]
    OUTDIR.mkdir(parents=True, exist_ok=True); X.TW.save(T, OUTDIR / "text.lines.jsonl")
    tail = "" if SEED == 455 else f"_seed{SEED}"
    return (OUTDIR / "text.lines.jsonl").read_text(), RES / f"t467/{L}_s04_jump_j050{tail}.lines.jsonl", {}


def t486():
    import mx, t486_walk_unfitted as X
    W = X.W
    mx.setup(sys.argv[1], sys.argv[4])
    W.V[L] = W.SC.structure(L); W.TV[L] = W.T4.measures(W.V[L], W.T4.SEED); W.TAB[L] = X.TW.table(W.SC.words(W.V[L]))
    X.CHARTS[L] = {n: X.unfitted(W.TAB[L], n) for n in X.NAMES}
    T = X.run(("r2", L, .25, .2, "jump", SEED))["T"]
    tail = "" if SEED == 455 else f"_seed{SEED}"
    return X.dumps(T), RES / f"t486/r2_j025_s02_jump_{L}{tail}.lines.jsonl", {}


def t530():
    import t530_edge_revisions as X
    M = X.M
    M.R.setup(); M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(X.T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for s in "AB": M.QUIRES[s] = M.quires(s)
    M.STRICT, X.T8.edits = True, X.edits
    r = X.put("t530", OUTDIR / "arm")
    T = M.text("revise", L, r, SEED)[0]
    return M.F.dump(T), RES / f"t530/{L}_seed{SEED}.lines.jsonl", {"r": r}


def t544():
    import t544_unit_spaces as X
    X.C.setup(); X.K.T8.edits = X.K.edits; X.F.place = X.place
    T = X.generate(L, SEED, .85, .1)[0]
    return X.F.dump(T), RES / f"t544/{L}_seed{SEED}.lines.jsonl", {}


def t546():
    import t546_final_pen_lift as X
    X.C.setup(); X.K.T8.edits = X.K.edits; X.F.place = X.place
    words = X.SC.words(X.SC.structure("B"))
    total, last = collections.Counter(g for w in words for g in w), collections.Counter(w[-1] for w in words)
    X.FINAL.update(g for g in total if 2 * last[g] >= total[g])
    assert X.FINAL == set("ynrlmgbu"), X.FINAL
    T = X.generate("half", L, .95, .1, SEED)[0]
    return X.F.dump(T), RES / f"t546/{L}_seed{SEED}.lines.jsonl", {}


def main():
    OUTDIR.mkdir(parents=True, exist_ok=True)
    text, saved, check = globals()[MODEL.lower()]()
    import scorecard as SC
    check["section_words"] = len(SC.words(SC.structure(L)))
    check["words"] = sum(len(json.loads(x)) for x in text.splitlines())
    check["saved"] = str(saved.relative_to(HERE.parent)) if saved else None
    check["same_as_saved"] = text == saved.read_text() if saved else None
    TEXT.write_text(text); CHECK.write_text(json.dumps(check) + "\n")


if __name__ == "__main__":
    main()
