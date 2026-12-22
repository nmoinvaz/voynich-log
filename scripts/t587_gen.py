"""T587: regenerate T535 B seed 610 or T580 B seed 900 and record the cipher units of every written word. Plan: results/t587/plan.md.
The generators run unchanged; the plaintext units list and the scribe's spelling call are wrapped to log each entry.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t587_gen.py REPO BIBLES WORK DL OUTDIR SLOTDL t535|t580"""
import collections, hashlib, json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
TEXT = sys.argv[7]
if TEXT == "t580":
    import t580_soft_cap_run_on as G
    M, F, S22, N, W = G.M, G.F, G.S22, G.E.LIFT.N, G.E.W
    STORED, STEM = "t580", "B_seed900"
else:
    import t535_combined_edge as G
    M, F, S22, N, W = G.M, G.C.F, G.S22, G.N, None
    STORED, STEM = "t535", "B_seed610"
RES, OUT = HERE.parent / "results", Path(sys.argv[5]).resolve()
GENERATOR = {"t580": "T580 x .25, p_h .05, B seed 900", "t535": "T535 full cell, B seed 610"}[TEXT]


class Rec:
    cur, draws, bad = None, {}, 0


REC = Rec()


class Units(list):
    """The plaintext units; a read by index says which unit the scribe is on."""
    def __getitem__(self, i):
        if isinstance(i, int):
            REC.cur = i
        return list.__getitem__(self, i)


def halves(unit, x):
    """T544's meeting point of a pair's two halves, on the tables on the desk, without its counters."""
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
    """One list per text line, each a list of written words, each a list of [role, glyph string, letters]."""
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


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    OUT.mkdir(parents=True, exist_ok=True)
    if TEXT == "t580":
        out = Path(sys.argv[5]).resolve(); (out / "grid").mkdir(exist_ok=True)
        G.setup(out); G.E.place = wrap(G.E.place)
        X, truth = G.make(.25, "B", .05, 900)
    else:
        G.C.setup(); G.K.T8.edits = G.K.edits; G.C.F.place = wrap(G.C.F.place)
        (X, truth), _ = G.generate(("full", "B", 610))
    lines = F.dump(X); layout = S22.layout(X)
    same = [lines == (RES / STORED / f"{STEM}.lines.jsonl").read_text(), layout == (RES / STORED / f"{STEM}.layout.json").read_text()]
    rec = records(X)
    (OUT / f"{TEXT}_B_units.jsonl").write_text("".join(json.dumps(ln, separators=(",", ":")) + "\n" for ln in rec))
    roles = collections.Counter(u[0] for ln in rec for w in ln for u in w)
    size = collections.Counter(len(w) for ln in rec for w in ln)
    info = dict(text=GENERATOR, lines_identical=same[0], layout_identical=same[1], lines_sha256=hashlib.sha256(lines.encode()).hexdigest(),
                stored_sha256=hashlib.sha256((RES / STORED / f"{STEM}.lines.jsonl").read_bytes()).hexdigest(),
                words=sum(len(ln) for ln in rec), units=sum(roles.values()), roles=dict(roles), units_per_word=dict(sorted(size.items())),
                letters=sum(len(u[2]) for ln in rec for w in ln for u in w), halves_disagree_with_t544=REC.bad)
    (OUT / f"{TEXT}_B_gen.json").write_text(json.dumps(info, indent=1) + "\n")
    print(json.dumps(info), flush=True)
    sys.exit(0 if all(same) else 3)
