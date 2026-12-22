"""Exploratory, after the reader control failed: reread the Pliny texts with a letter model from Pliny held out past the plaintext.
No trait is measured. Usage: as t536_other_plaintexts.py"""
import json, multiprocessing, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t536_other_plaintexts as Q  # noqa: E402

M, K = Q.M, Q.K


def held_out(words):
    """The 40,000 words after the plaintext's last one, as many as the Latin Bible model has."""
    n = k = 0
    while n < Q.LETTERS: n += len(Q.cipher_letters(words[k:k + 1])); k += 1
    out = [Q.cipher_letters([w]) for w in words[k:k + 40000]]
    assert len(out) == 40000
    return out


def job(j):
    name, L, seed = j
    Q.use_text(name)
    return j, K.made(L, Q.H, Q.REV, seed)[1]["recovered"]


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    Q.DL = Path(sys.argv[4]).resolve()
    M.R.setup(); Q.C.hook(); M.F.place = Q.P.place; M.Desk.use = K.use
    out = M.U.OUT
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(Q.T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT, Q.T8.edits, Q.E.EDGE = True, Q.E.edits, True
    for name, book in (("pliny", None), ("pliny20", 20)):
        words = Q.pliny(book)
        Q.TEXTS[name] = Q.units(Q.cipher_letters(words)[:Q.LETTERS])
        Q.MODELS[name] = Q.model(held_out(words))
    use = Q.use_text

    def use_own(name):
        use(name)
        M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3 = Q.MODELS[name]
        M.R.step.cache_clear()

    Q.MODELS["Latin"] = (M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3)
    Q.use_text = use_own
    js = [(n, L, i) for n in ("pliny", "pliny20") for L in "BA" for i in Q.SEEDS]
    old = json.loads((out / "t536.json").read_text())["runs"]
    res = {}
    for j, v in multiprocessing.get_context("fork").Pool(2).imap_unordered(job, js, 1):
        res[Q.key(j)] = v; print(j, v, file=sys.stderr, flush=True)
    assert all(Q.key(j) in res for j in js)
    (out / "diag.json").write_text(json.dumps({Q.key(j): {"latin bible model": old[Q.key(j)]["recovered"], "pliny model": res[Q.key(j)]}
                                               for j in js}, indent=1) + "\n")
