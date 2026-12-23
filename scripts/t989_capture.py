"""T989: capture the solver inputs of the benchmark set (results/t989/plan.md) from the scripts that build them.
Usage (run from voynich-research, VOYNICH_ORDER set by the problem):
  t989_capture.py REPO BIBLES SCRIPTS DL OUTDIR p1|p2|p3
Writes OUTDIR/<problem>.in (solver stdin with seed 0, lpfile pointing into OUTDIR) and <problem>.truth.json."""
import json, os, sys, random
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
repo, bib, scripts, dl, out, prob = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), sys.argv[3], Path(sys.argv[4]).resolve(), Path(sys.argv[5]).resolve(), sys.argv[6]
out.mkdir(parents=True, exist_ok=True)
os.environ["VOYNICH_ANNEAL"] = "/nonexistent"
if prob in ("p1", "p3"):
    os.environ["VOYNICH_ORDER"] = "5" if prob == "p1" else "3"
import t347_design_sweep as S  # noqa: E402


class Stop(Exception):
    pass


class Cap:
    tail, body = "", None

    @classmethod
    def run(cls, cmd, **kw):
        cls.body = kw["input"] + cls.tail
        raise Stop


def frame(tb, name):
    f = None
    while tb:
        if tb.tb_frame.f_code.co_name == name: f = tb.tb_frame
        tb = tb.tb_next
    return f


def save(body, lm, extra):
    t = body.split(" ", 13)
    t[11] = str(out / f"{prob}.lp")
    t[5] = "0"
    (out / f"{prob}.in").write_text(" ".join(t))
    import array
    with open(out / f"{prob}.lp", "wb") as f: array.array("d", lm.lp).tofile(f)
    (out / f"{prob}.truth.json").write_text(json.dumps(dict(al=list(lm.al), **extra)))


S.MOVES, S.RESTARTS = 4_000_000, 2
S.ARGS = (repo, bib, dl)
if prob in ("p1", "p3"):
    lang = "Spanish" if prob == "p1" else "Latin"
    S.subprocess = Cap
    try: S.job(("control", "word", lang, "B"))
    except Stop as e: tb = e.__traceback__
    f = frame(tb, "job")
    assert f.f_locals["order"] == "real"
    save(Cap.body, f.f_locals["lm"], dict(seq=f.f_locals["seq"], truth=f.f_locals["truth"]))
else:
    import t420_naibbe_oracle as O, t423_halves_solve as H, t618_solve as Q
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; S.mx.setup(str(repo), str(dl))
    S.MOVES, S.RESTARTS = 1_000_000, 4
    tw, truth, gwords, words, flags, seq, tid = Q.prepare("t580", "L", 0)
    lm = O.lm_from(Q.bible_letters(bib, "Latin", "tail"))
    of, cands = Q.lattice(gwords, words, seq, tid, True)
    Cap.tail = Q.tail(of, cands); S.subprocess = Cap
    try: S.solve(seq, [-1] * len(seq), lm, random.Random("587-t580-mdl-0"), False)
    except Stop: pass
    save(Cap.body, lm, dict(seq=seq, tid={" ".join(map(str, k)) if isinstance(k, tuple) else str(k): v for k, v in tid.items()}, truth=[str(t) for t in truth]))
print(prob, "ok", (out / f"{prob}.in").stat().st_size)
