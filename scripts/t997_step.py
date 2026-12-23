"""T997: one step of an old generator script, through its own job functions, in one process.
Usage: PYTHONHASHSEED=0 PYTHON -s -P -B t997_step.py NAME OUTDIR
NAME is t524, t533, t535, t543, t544 or t580. Texts, layouts and result.json go to OUTDIR/res/NAME."""
import json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
name, base = sys.argv[1], Path(sys.argv[2]).resolve()
assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
home = os.path.expanduser("~/Source")
dl = f"{home}/voynich-log/dl"
out = base / "res" / name
out.mkdir(parents=True, exist_ok=True)
# the old scripts read these at import
sys.argv = [name, f"{home}/voynich-research", f"{dl}/bible", str(HERE), dl, str(out), dl, "step"]
result = {}


def text_files(stem, dump, layout):
    (out / f"{stem}.lines.jsonl").write_text(dump)
    (out / f"{stem}.layout.json").write_text(layout)


def t524():
    import t524_one_cipher as X
    X.R.setup()
    for L in "AB":
        for s in X.SEEDS:
            T = X.R.text(L, X.S, X.FRAC, s)[0]
            text_files(f"{L}_seed{s}", X.F.dump(T), json.dumps([[[len(ln) for ln in p] for p in pg] for pg in T]))
            result[f"{L}|{s}"] = {"recovered": X.control((L, s))[1], **X.score((L, s))[1]}


def grammar(M, T8, E):
    M.N.glyphs = M.glyphs
    M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB":
        M.QUIRES[L] = M.quires(L)
    M.STRICT, T8.edits, E.EDGE = True, E.edits, True


def t533():
    import t533_edge_card as X
    M = X.M
    M.R.setup(); X.C.hook(); M.F.place = X.P.place; M.Desk.use = X.use
    X.OUT = M.OUT = out
    grammar(M, X.T8, X.E)
    for L in "AB":
        X.V[L] = X.measure(M.U.V[L])
        X.VOY[L] = list(X.S8.SC.words(X.S8.SC.structure(L)))
        X.V[L]["slot"] = X.S8.score(X.VOY[L])
        for s in X.SEEDS:
            job = (L, .4, s)
            result[X.key(job)] = {**X.write_job(job)[1], **X.score_job(job)[1]}


def t535():
    import t535_combined_edge as X
    X.C.setup(); X.K.T8.edits = X.K.edits
    X.OUT = out
    for L in "AB":
        X.VOY[L] = {"words": X.SC.words(X.SC.structure(L))}
        slot = X.SLOT.score(X.VOY[L]["words"])
        m = X.R.measure(X.U.V[L])
        X.VOY[L].update(t448=m["t448"], near=m["near"], split=X.C.joins(X.SC.words(X.U.V[L]))[1],
                        gates=X.C.D9.gate_measures(X.N.flat(X.U.V[L])), tok_R=slot["tok_R"], typ_R=slot["typ_R"])
        for s in X.SEEDS:
            job = ("full", L, s)
            result[f"{L}|{s}"] = {**X.write(job)[1], **X.score(job)[1]}


def t543():
    import t543_own_model as W
    Q, M, K = W.Q, W.M, W.K
    Q.DL = Path(dl)
    M.R.setup(); W.C.hook(); M.F.place = W.P.place; M.Desk.use = K.use
    Q.OUT = M.OUT = out
    grammar(M, W.T8, W.E)
    italian, all_pliny, from20, from26 = Q.vx.bible("Italian"), Q.pliny(), Q.pliny(20), Q.pliny(26)
    before20 = all_pliny[:-len(from20)]
    held = [x for x in (Q.cipher_letters([w]) for w in before20 + from26) if x]
    full = {"bible": Q.cipher_letters(Q.vx.bible("Latin")), "italian": Q.cipher_letters(italian),
            "pliny20": Q.cipher_letters(from20)}
    Q.TEXTS.update({n: Q.units(s[:Q.LETTERS]) for n, s in full.items()})
    Q.MODELS.update(Latin=(M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3), Italian=Q.model(italian[20000:]),
                    Pliny=Q.model(held))
    for L in "AB":
        Q.V[L] = K.measure(M.U.V[L])
        Q.VOY[L] = list(W.S8.SC.words(W.S8.SC.structure(L)))
        Q.V[L]["slot"] = W.S8.score(Q.VOY[L])
        for s in Q.SEEDS:
            job = ("italian", L, s)
            result[Q.key(job)] = {**Q.read_job(job)[1], **Q.score_job(job)[1]}


def t544():
    import t544_unit_spaces as X
    X.C.setup(); X.K.T8.edits = X.K.edits; X.F.place = X.place
    X.OUT = out
    SC, T = X.SC, X.T
    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = X.SLOT.score(T.VOY[L]["words"])
        m = X.R.measure(X.U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=X.C.joins(SC.words(X.U.V[L]))[1],
                        gates=X.C.D9.gate_measures(X.N.flat(X.U.V[L])), tok_R=slot["tok_R"], typ_R=slot["typ_R"],
                        t529=X.J.ratio_of(SC.words(SC.structure(L))), join=X.regular_join(SC.structure(L)))
        for s in X.SEEDS:
            job = ("verdict", L, .85, .1, s)
            _, text, x = X.write(job)
            result[X.key(job)] = {**x, **X.score((job, text))[1]}


def t580():
    import t580_soft_cap_run_on as X
    X.setup(str(out))
    for L in "AB":
        voy = X.V.voynich(L)
        for s in X.SEEDS:
            job = (.25, L, .05, s)
            x = X.run((job, "."))[1]
            x["misses"] = X.T448.misses(x["t448"], voy["t448"])
            result[X.name(job)] = x


{"t524": t524, "t533": t533, "t535": t535, "t543": t543, "t544": t544, "t580": t580}[name]()
(out / "result.json").write_text(json.dumps(result, indent=1) + "\n")
print(f"{name}: {len(result)} texts")
