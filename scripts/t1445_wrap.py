"""T1445: run one committed Dioscorides loader path with the editor's footnotes kept or removed.
Usage: t1445_wrap.py kept|without PART WORK

Every open of dioscorides.xml is answered by this wrapper; the committed code is unchanged."""
import builtins, contextlib, io, json, math, random, re, runpy, sys, types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ROOT / "scripts"
REPO = Path.home() / "Source/voynich-research"
DL = ROOT / "dl"
BIB = DL / "bible"
served = {"dioscorides.xml": 0}


def strip_notes(raw):
    """T1402's method: replace each outermost <note> element and its content with one space."""
    out, depth, last = [], 0, 0
    for m in re.finditer(r"<(/?)note\b[^>]*>", raw):
        if not m[1]:
            if not depth:
                out += [raw[last:m.start()], " "]
            depth += 1
        else:
            depth -= 1
            if not depth:
                last = m.end()
    assert depth == 0
    return "".join(out) + raw[last:]


def hook(keep):
    real = io.open

    def opener(file, mode="r", *a, **k):
        if isinstance(file, (str, Path)) and Path(file).name in served and "w" not in mode:
            served[Path(file).name] += 1
            with real(file, "rb") as f:
                data = f.read()
            if not keep:
                data = strip_notes(data.decode("utf-8")).encode("utf-8")
            return io.BytesIO(data) if "b" in mode else io.TextIOWrapper(io.BytesIO(data), encoding="utf-8")
        return real(file, mode, *a, **k)
    builtins.open = io.open = opener


class Absent:
    """Placeholder for numpy: importable, and fails if anything calls it."""
    def __call__(self, *a, **k): raise RuntimeError("numpy was called")
    def __getattr__(self, name): return Absent()


def stub_numpy():
    np = types.ModuleType("numpy")
    np.__getattr__ = lambda name: Absent()
    sys.modules["numpy"] = np


def script(name, *args):
    """Run a committed script as its own main and return what it prints."""
    buf, argv = io.StringIO(), sys.argv
    sys.argv = [str(SCRIPTS / name), *map(str, args)]
    with contextlib.redirect_stdout(buf):
        runpy.run_path(str(SCRIPTS / name), run_name="__main__")
    sys.argv = argv
    return buf.getvalue()


def t048(work):
    return script("t048_055_genres.py", REPO, BIB, "scripts", DL)


def t078(work):
    return script("t078_first_line.py", REPO, BIB, "scripts", DL)


def panel(work, arm):
    out = work / f"panel_{arm}.jsonl"
    args = [REPO, BIB, "scripts", DL, out, 1, "all", "Dioscorides"]
    if arm == "t389":
        script("t389_panel.py", *args)
    else:
        script("t821_wrap.py", "id" if arm == "zl" else "it2a", DL, work / arm, SCRIPTS / "t389_panel.py", *args)
    rows = [json.loads(line) for line in out.read_text(encoding="utf-8").splitlines()]
    for r in rows:
        del r["secs"]
    return rows


def t677(work):
    stub_numpy()
    sys.argv = [sys.argv[0], str(REPO), str(BIB), "scripts", str(DL)]  # datatypes_screen reads argv on import
    import t677_prep as prep
    import t677_gate as gating
    import t677_score as scoring
    prep.TEXTS = scoring.TEXTS = [(1, "Dioscorides")]
    with contextlib.redirect_stdout(io.StringIO()):
        prep.main(REPO, BIB, DL, work / "paras.json")
    text = json.loads((work / "paras.json").read_text(encoding="utf-8"))[0]
    text["blind"] = gating.blinded(text["paras"])
    gate = gating.gate(text)
    score = scoring.score(text, [tuple(p["codes"]) for p in gate["pairs"]]) if gate["passed"] else None
    return dict(gate=gate, score=score, same_opening=scoring.openings(REPO, BIB, DL)["Dioscorides"])


def t1266(work):
    import t1266_recount as R
    T = R.texts
    R.check_sampler()
    layout = T.voynich_lines(T.read(REPO / "voynich_20261028/data/ZL3b-n.txt"), keep_gaps=True)
    lines = T.pour(layout, T.stream("Dioscorides", REPO, DL, DL, ROOT))
    classes, paras = T.classify_ranked(T.paragraphs_of(lines))
    pairs, means = R.eligible(paras)
    exact = dict(name="Dioscorides", stage=1, classes=classes, paragraphs=len(paras), lines=sum(map(len, paras)),
                 **R.score(classes, paras, pairs))
    return dict(exact=exact, draws=R.draw_row("Dioscorides", paras, pairs, means), same_opening=T.same_opening(lines))


def average_ranks(values):
    order = sorted(range(len(values)), key=values.__getitem__)
    out, i = [0.0] * len(values), 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in order[i:j + 1]:
            out[k] = (i + j) / 2 + 1
        i = j + 1
    mean = sum(out) / len(out)
    return [v - mean for v in out]


def menzerath(work, name):
    """The committed dios loader, then T834's pooled rho or T843's Fisher-z mean, without numpy."""
    stub_numpy()
    module = __import__(name)
    data = module.dios(DL)
    strata = []
    for book in sorted({b for b, _ in data}):
        words = [w for b, w in data if b == book]
        if len(words) < module.MINSTRAT:
            continue
        x = average_ranks([len(w) for w in words])
        y = average_ranks([sum(map(len, w)) / len(w) for w in words])
        strata.append((x, y))

    def statistic(xs):
        dots = [math.sumprod(x, y) for x, (_, y) in zip(xs, strata)]
        squares = [(math.sumprod(x, x), math.sumprod(y, y)) for x, y in strata]
        if name == "t834_menzerath":
            return sum(dots) / math.sqrt(sum(a for a, _ in squares) * sum(b for _, b in squares))
        zs = [math.atanh(d / math.sqrt(a * b)) for d, (a, b) in zip(dots, squares)]
        weights = [len(x) - 3 for x, _ in strata]
        return math.tanh(math.sumprod(weights, zs) / sum(weights))

    rho = statistic([x for x, _ in strata])
    rand = random.Random(f"1445:{name}")
    xs = [list(x) for x, _ in strata]
    low = 0
    for _ in range(module.DRAWS):
        for x in xs:
            rand.shuffle(x)
        low += statistic(xs) <= rho
    return dict(paragraphs=len(data), strata=len(strata), rho=rho, low=low, p=(1 + low) / (module.DRAWS + 1))


def t1373(work):
    import t1373_blind as B
    report = B.Report()
    B.chapters(DL, report)
    return report.values


PARTS = {"t048": t048, "t078": t078, "t389": lambda w: panel(w, "t389"), "zl": lambda w: panel(w, "zl"),
         "it2a": lambda w: panel(w, "it2a"), "t677": t677, "t1266": t1266,
         "t834": lambda w: menzerath(w, "t834_menzerath"), "t843": lambda w: menzerath(w, "t843_menzerath"),
         "t1373": t1373}


if __name__ == "__main__":
    mode, part, work = sys.argv[1], sys.argv[2], Path(sys.argv[3]).resolve() / sys.argv[1]
    assert mode in ("kept", "without")
    work.mkdir(parents=True, exist_ok=True)
    sys.path.insert(0, str(SCRIPTS))
    hook(mode == "kept")
    result = PARTS[part](work)
    assert served["dioscorides.xml"], f"{part} never read the Dioscorides file"
    (work / f"{part}.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
