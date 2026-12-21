"""T450: Lull's combinatory alphabet. Text built as Lull's Art builds it, scored with T448's harness.
Plan and rule: results/t450/plan.md (fixed before scoring). Sources: results/t450/sources.md.
Usage: t450_lull.py REPO BIBLES WORK DL OUTDIR PHASE   PHASE = controls | A | B | report"""
import itertools, json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t448_abbreviated_latin as T4  # noqa: E402

SEED = 450
_halves = SC.halves


def halves_nan(T):
    # figure variants have only 3-sign words, so the halves trait is undefined; undefined counts as a miss
    try: return _halves(T)
    except ZeroDivisionError: return float("nan")


SC.halves = halves_nan
N = 150000
LET = "bcdefghik"
VARIANTS = ["TableSeq", "TableCol", "TableRand", "FigRot", "FigRand"]
# column bcd as the translation of the Ars generalis ultima lists it (sources.md)
COL_BCD = "bcdt bctb bctc bctd bdtb bdtc bdtd btbc btbd btcd cdtb cdtc cdtd ctbc ctbd ctcd dtbc dtbd dtcd tbcd".split()


def table_literal():
    cols = []
    for tri in itertools.combinations(LET, 3):
        m = dict(zip("bcd", tri)); cols.append((("".join(tri)), ["".join(m.get(ch, ch) for ch in c) for c in COL_BCD]))
    return cols


def table_platzek():
    cols = []
    for tri in itertools.combinations(LET, 3):
        cells = []
        for k in (3, 2, 1, 0):
            for pre in itertools.combinations(tri, k):
                for post in itertools.combinations(tri, 3 - k):
                    cells.append("".join(pre) + "t" + "".join(post))
        cols.append(("".join(tri), cells))
    return cols


def sortkey(c):
    return c


def generate(name, cols, rnd):
    cells = [c for _, cs in cols for c in cs]
    if name == "TableSeq":
        s = [cells[i % len(cells)] for i in range(N)]
    elif name == "TableCol":
        s = []
        while len(s) < N: s += cols[rnd.randrange(len(cols))][1]
        s = s[:N]
    elif name == "TableRand":
        s = [cells[rnd.randrange(len(cells))] for _ in range(N)]
    elif name == "FigRot":
        heads = [h for h, _ in cols]; s = [heads[i % len(heads)] for i in range(N)]
    else:
        heads = [h for h, _ in cols]; s = [heads[rnd.randrange(len(heads))] for _ in range(N)]
    return [tuple(w) for w in s]


def controls(out):
    a, b = table_literal(), table_platzek()
    L = ["## T450 control 1: table reproduction", ""]
    ok = True
    def chk(msg, good):
        nonlocal ok; ok &= good; L.append(f"- {msg}: {'pass' if good else 'FAIL'}")
    chk(f"literal and Platzek builds agree cell by cell ({len(a)} columns)", [(h, sorted(c)) for h, c in a] == [(h, sorted(c)) for h, c in b])
    chk("84 columns", len(a) == 84)
    chk("20 distinct cells in every column", all(len(set(c)) == 20 and len(c) == 20 for _, c in a))
    pos = sum(len(c) for _, c in a); dist = sorted({c for _, cs in a for c in cs})
    L.append(f"- table positions {pos}, distinct cell strings {len(dist)}")
    chk("1680 positions", pos == 1680)
    inb = [h for h, cs in a if "bctb" in cs]
    chk(f"BCTB sits in 7 columns (Eco): {inb}", len(inb) == 7)
    chk("bcdt only in column bcd", [h for h, cs in a if "bcdt" in cs] == ["bcd"])
    rnd = random.Random(SEED); heads = {"".join(h) for h, _ in a}
    for v in VARIANTS:
        s = generate(v, a, rnd); d = {"".join(w) for w in s}
        want = set(dist) if v.startswith("Table") else heads
        chk(f"{v}: {len(s)} words, {len(d)} distinct cells, equals the table's {len(want)}", d == want)
    L += ["", f"Control 1 passes: {ok}"]
    (out / "control1.md").write_text("\n".join(L) + "\n"); print("\n".join(L)); return ok


def streams(dl, repo):
    bib = [w for w in map(T4.norm, vx.bible("Latin")) if w]
    S = {"Bible plain": [tuple(w) for w in bib], "Pliny plain": [tuple(w) for w in T4.pliny(dl)],
         "Timm": [tuple(vx.glyphs(w)) for w in vx.timm()]}
    cols = table_literal(); rnd = random.Random(SEED)
    for v in VARIANTS: S[v] = generate(v, cols, rnd)
    return S


def run_layout(L, repo, dl, out):
    S = streams(dl, repo); V = SC.structure(L); sk = SC.skeleton(V); vm = SC.mean_len(SC.words(V))
    res = {"Voynich": T4.measures(V, T4.SEED)}
    for name, s in S.items():
        off = 30000 if L == "B" and len(s) > 200000 else 0
        res[name] = T4.measures(SC.wrap_into(s[off:], sk, SC.mean_len(s[:20000]) / vm), T4.SEED)
        print(L, name, "done", file=sys.stderr, flush=True)
    json.dump({c: {k: (list(v) if isinstance(v, tuple) else v) for k, v in r.items()} for c, r in res.items()},
              open(out / f"res_{L}.json", "w"), indent=1)


def report(out):
    R = {L: json.load(open(out / f"res_{L}.json")) for L in "AB"}
    old = json.load(open(Path(__file__).parent.parent / "results/t448/t448.json"))
    lines = ["## T450: Lull's combinatory alphabet against the Voynich", ""]
    ok = True; ok2 = True; c2 = []
    for L in "AB":
        for new, o in (("Voynich", "Voynich"), ("Bible plain", "Bible plain"), ("Timm", "Timm")):
            for k in T4.KEYS:
                a, b = R[L][new][k], old[L][o][k]
                same = all(abs(x - y) < 1e-9 for x, y in zip(a, b)) if isinstance(a, list) else abs(a - b) < 1e-9
                if not same:
                    ok = False; c2.append(f"{L} {new} {k}: now {a} vs T448 {b}")
                    if not (k == "drift" and abs(a[0] - b[0]) < 1e-3 and a[1] == b[1]): ok2 = False
    lines += ["### Control 2: harness reproduces T448 (rule as written: all traits within 1e-9)", "", f"Passes: {ok}",
              f"Exploratory re-read (added after seeing the failure; drift rho within 1e-3 and same p, since drift rho moves ~1e-5 with PYTHONHASHSEED): passes {ok2}"] + [f"- {x}" for x in c2] + [""]
    cols = ["Voynich", "Bible plain", "Pliny plain", "Timm"] + VARIANTS
    miss = {}
    for L in "AB":
        t = R[L]["Voynich"]
        lines += [f"### Layout {L} (✓ = within the band around Voynich {L})", "", "| Trait | " + " | ".join(cols) + " |", "|---|" + "---:|" * len(cols)]
        for k in T4.KEYS:
            lines.append(f"| {SC.LABEL[k]} | " + " | ".join(T4.fmt(k, R[L][c][k]) + ("" if c == "Voynich" else (" ✓" if SC.match(k, R[L][c][k], t[k]) else " ✗")) for c in cols) + " |")
        for c in cols[1:]: miss[(L, c)] = T4.misses(R[L][c], t)
        lines.append("| Traits missed (of 12) | " + " | ".join("-" if c == "Voynich" else str(len(miss[(L, c)])) for c in cols) + " |")
        lines.append("")
    m = {k: len(v) for k, v in miss.items()}
    fav = all(m[(L, "TableSeq")] <= m[(L, "Timm")] for L in "AB")
    ref = {v: all(m[(L, v)] >= m[(L, "Bible plain")] for L in "AB") for v in VARIANTS}
    favv = {v: all(m[(L, v)] <= m[(L, "Timm")] for L in "AB") for v in VARIANTS}
    pred = {L: {k: SC.match(k, R[L]["TableSeq"][k], R[L]["Voynich"][k]) for k in ("edge", "halves", "MF", "types")} for L in "AB"}
    lines += ["### Decision", "", "| Layout | Timm | Bible plain | " + " | ".join(VARIANTS) + " |", "|---|---:|---:|" + "---:|" * len(VARIANTS)]
    for L in "AB": lines.append(f"| {L} | {m[(L,'Timm')]} | {m[(L,'Bible plain')]} | " + " | ".join(str(m[(L, v)]) for v in VARIANTS) + " |")
    lines += ["", "Per variant: refuted (>= Bible plain in both layouts) / at most Timm in both layouts", ""]
    lines += [f"- {v}: {ref[v]} / {favv[v]}" for v in VARIANTS]
    lines += ["", "Prediction check, TableSeq matches (edge, halves, MF, types): " + "; ".join(f"{L} {pred[L]}" for L in "AB"), ""]
    if not ok: verdict = "control-failed"
    elif fav: verdict = "favored"
    elif all(ref.values()): verdict = "refuted"
    else: verdict = "undecided"
    alt = "favored" if fav else "refuted" if all(ref.values()) else "undecided"
    lines += [f"Verdict (rule as written): {verdict}", f"Exploratory verdict if the drift tolerance is relaxed (control 2 passes: {ok2}): {alt if ok2 else 'control-failed'}"]
    (out / "t450.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl, out, ph = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6]
    out.mkdir(parents=True, exist_ok=True)
    if ph == "controls": sys.exit(0 if controls(out) else 1)
    elif ph in ("A", "B"):
        if not (out / "control1.md").exists() or "Control 1 passes: True" not in (out / "control1.md").read_text(): sys.exit("control 1 not passed")
        run_layout(ph, repo, dl, out)
    else: report(out)
