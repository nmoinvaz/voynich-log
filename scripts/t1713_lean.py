"""T1713: do a page's ch/sh lean (toward sh) and run-length lean go together?

Method: results/t1713/plan.md. Cells and z are T1663's build over T1663's and T1679's twins.

Usage: t1713_lean.py check | calibration|forecast|control|score FILE DL [--out DIR]
"""
import json
import math
import random
import sys
from operator import itemgetter, mul
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1679  # noqa: E402
import t1696  # noqa: E402

SHA = {
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
    "scripts/t1679.py": "3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1",
    "scripts/t1696.py": "2fd19feb3fc109669358e652b5eaddcf0c568fed9a869760475a0dad35207f9a",
    "scripts/t1600.py": "d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237",
    "scripts/t442_ivtff.py": "0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4",
    "scripts/t442_load.py": "06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339",
    "results/t442/t442b_tables.json": "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f",
}
KINDS = {"plume": ("ch",), "run": ("e", "i")}
FLOORS = {"ch": 2, "e": 1, "i": 1}  # T1663's and T1679's cell floors, not used by the deciding reading
OWN, SHARED = {"plume": 0.4, "run": 0.6}, 0.4
NULL_SEED, CALIBRATION_SEED, FORECAST_SEED, CONTROL_SEED, BOTH_SEED = 1713, 17131, 17132, 17133, 17134
PERMS, MIN_TOKENS, ALPHA, BETA = 10000, 10, 0.01, 0.05
DRAWS, NEED_DRAWS, MOST_FALSE, COPIES, NEED_COPIES, BOTH_COPIES = 20, 18, 1, 1000, 970, 200
SIZE_GRID = [round(0.4 + 0.05 * i, 2) for i in range(1, 53)]  # .45 to 3.0
GLYPH_PAIRS = t1663.GLYPHS


def checked():
    for name, digest in SHA.items():
        if t1663.sha(ROOT / name) != digest:
            raise SystemExit(f"{name}: unexpected SHA-256")


def plume_index():
    """word -> [("ch", twin number, 1 for sh)]: T1663's ch/sh twins with the plumed form as A."""
    t1663.GLYPHS = GLYPH_PAIRS  # build() narrows it and twin_index() reads it
    out = {}
    for word, entries in t1663.twin_index().items():
        for glyph, number, label in entries:
            if glyph == "ch":
                out[word] = [(glyph, number, 1 - label)]
    return out


def build(pages, stream, kinds):
    """T1663's cells with no variance floor."""
    t1663.GLYPHS, t1663.MIN_V = kinds, 0
    return t1663.build(pages, iter(stream))


def designs(dl, name, disjoint=False, section_hand=False):
    pages = t1663.read_pages(dl, name)
    index = {"plume": plume_index(), "run": t1679.twin_index(t1679.twin_lists(name))}
    if disjoint:
        both = set(index["plume"]) & set(index["run"])
        index = {side: {w: e for w, e in words.items() if w not in both} for side, words in index.items()}
    out = {side: build(pages, t1663.tokens(pages, index[side], section_hand), KINDS[side])
           for side in KINDS}
    fields = {page: f for page, f, _ in pages}
    return out, fields


def page_z(design, counts, kinds, floored=False):
    """page -> (z of the A count, tokens) for pages with MIN_TOKENS or more tokens."""
    rows = {}
    for i, c in enumerate(design["cells"]):
        if c["pair"] in kinds and (not floored or c["V"] >= FLOORS[c["pair"]]):
            row = rows.setdefault(c["page"], [0, 0.0, 0.0, 0])
            row[0] += counts[i]
            row[1] += design["E"][i]
            row[2] += c["V"]
            row[3] += c["tokens"]
    return {page: ((o - e) / math.sqrt(v), n) for page, (o, e, v, n) in rows.items()
            if v > 0 and n >= MIN_TOKENS}


class Reading:
    """Token-weighted correlation of the two page z, with the same permutations for every manuscript."""

    def __init__(self, design, fields, kinds=KINDS["run"], language=None, floored=False,
                 within=("L",)):
        self.design, self.kinds, self.floored = design, kinds, floored
        plume, run = self.sides({s: design[s]["observed"] for s in KINDS})
        self.pages = [p for p in fields if p in plume and p in run
                      and language in (None, fields[p].get("L", "?"))]
        self.weights = [plume[p][1] + run[p][1] for p in self.pages]
        self.total = sum(self.weights)
        blocks = {}
        for i, p in enumerate(self.pages):
            blocks.setdefault(tuple(fields[p].get(f, "?") for f in within), []).append(i)
        self.blocks = [blocks[k] for k in sorted(blocks)]
        rng = random.Random(NULL_SEED)
        source = list(range(len(self.pages)))
        self.getters = []
        for _ in range(PERMS):
            for ids in self.blocks:
                moved = ids[:]
                rng.shuffle(moved)
                for i, j in zip(ids, moved):
                    source[i] = j
            self.getters.append(itemgetter(*source))

    def sides(self, counts):
        return (page_z(self.design["plume"], counts["plume"], KINDS["plume"], self.floored),
                page_z(self.design["run"], counts["run"], self.kinds, self.floored))

    def vectors(self, counts):
        plume, run = self.sides(counts)
        return [plume[p][0] for p in self.pages], [run[p][0] for p in self.pages]

    def correlations(self, x, y):
        """(r of the pages as they are, sorted r of the permutations)."""
        w, total = self.weights, self.total
        mx = math.fsum(map(mul, w, x)) / total
        wx = [a * (b - mx) for a, b in zip(w, x)]
        sxx = math.fsum(a * (b - mx) for a, b in zip(wx, x))
        squares = [v * v for v in y]

        def r(values, square):
            s = sum(map(mul, w, values))
            return sum(map(mul, wx, values)) / math.sqrt(sxx * (sum(map(mul, w, square)) - s * s / total))

        null = sorted(r(get(y), get(squares)) for get in self.getters)
        return r(y, squares), null

    def judge(self, counts):
        observed, null = self.correlations(*self.vectors(counts))
        low = sum(v <= observed + t1663.SLACK for v in null)
        return {**t1696.judge(observed, null), "pages": len(self.pages),
                "p_lower_tail": (1 + low) / (1 + len(null))}


def planted(design, rng, lean):
    """A counts per cell of a redeal with each token's odds moved by exp(lean of its page)."""
    out = [0] * (len(design["cells"]) + 1)
    random_ = rng.random
    for ids, pages, ones in design["strata"]:
        n = len(ids)
        if ones == 0 or ones == n:
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        base = math.log(ones / (n - ones))
        probs = t1696.centered([base + lean[p] for p in pages], ones)
        while True:  # rejecting draws with the wrong total gives the noncentral hypergeometric
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def made_up(design, rng, own, shared):
    """One manuscript: per page a shared coin lean on both sides and a separate coin lean on each."""
    pages = design["plume"]["pages"]

    def coins(size):
        return [size * rng.choice((-1, 1)) for _ in range(pages)]

    common = coins(shared)
    leans = {side: [a + b for a, b in zip(common, coins(own[side]))] for side in KINDS}
    return {side: planted(design[side], rng, leans[side]) for side in KINDS}


def arm(reading, seed, copies, own, shared):
    """[(r, p)] of `copies` made-up manuscripts."""
    rng = random.Random(seed)
    rows = []
    for _ in range(copies):
        row = reading.judge(made_up(reading.design, rng, own, shared))
        rows.append((row["observed"], row["p"]))
    return rows


NONE = {"plume": 0, "run": 0}


def summary(rows):
    return t1696.summary(rows)


def record(rows):
    return {**summary(rows), "draws": [{"r": r, "p": p} for r, p in rows]}


def require(out, kind, name):
    """A phase of `name` runs only when IT2a and `name` passed the gate before it."""
    for gate in sorted({"IT2a", name}):
        if not t1663.load_json(out, f"{kind}_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: {kind} failed, so this phase of {name} is not run")


def run_calibration(dl, name, out):
    reading = Reading(*designs(dl, name))
    rows = record(arm(reading, CALIBRATION_SEED, DRAWS, OWN, 0))
    t1696.dump(out, f"calibration_{name}.json", {
        **rows, "pages": len(reading.pages), "most": MOST_FALSE,
        "pass": rows["below_alpha"] <= MOST_FALSE})


def run_forecast(dl, name, out):
    require(out, "calibration", name)
    reading = Reading(*designs(dl, name))
    rows = summary(arm(reading, FORECAST_SEED, COPIES, NONE, SHARED))
    result = {**rows, "pages": len(reading.pages), "need": NEED_COPIES,
              "pass": rows["below_alpha"] >= NEED_COPIES}
    if not result["pass"]:
        tried, low, high = {}, 0, len(SIZE_GRID)
        while low < high:  # smallest grid size reaching the bar, power rising with size
            mid = (low + high) // 2
            count = summary(arm(reading, FORECAST_SEED, COPIES, NONE, SIZE_GRID[mid]))["below_alpha"]
            tried[f"{SIZE_GRID[mid]:.2f}"] = count
            if count >= NEED_COPIES:
                high = mid
            else:
                low = mid + 1
        result["size_needed"] = SIZE_GRID[low] if low < len(SIZE_GRID) else None
        result["sizes_tried"] = tried
    apart = Reading(*designs(dl, name, disjoint=True))
    result["not_deciding"] = {
        "shared_beside_own_leans": summary(arm(reading, BOTH_SEED, BOTH_COPIES, OWN, SHARED)),
        "without_shared_tokens": {**summary(arm(apart, FORECAST_SEED, COPIES, NONE, SHARED)),
                                  "pages": len(apart.pages)}}
    t1696.dump(out, f"forecast_{name}.json", result)


def run_control(dl, name, out):
    require(out, "forecast", name)
    reading = Reading(*designs(dl, name))
    rows = record(arm(reading, CONTROL_SEED, DRAWS, NONE, SHARED))
    t1696.dump(out, f"control_{name}.json",
               {**rows, "need": NEED_DRAWS, "pass": rows["below_alpha"] >= NEED_DRAWS})


def check_committed(name, design):
    """Cells above T1663's and T1679's floors must carry their committed z, ch/sh with the sign turned."""
    for side, task, sign in (("plume", "t1663", -1), ("run", "t1679", 1)):
        stored = json.loads((ROOT / "results" / task / f"score_{name}.json").read_text(encoding="utf-8"))
        theirs = {(c["page"], c["pair"]): c["z"] for c in stored["cells"] if c["pair"] in KINDS[side]}
        d = design[side]
        mine = {(c["page"], c["pair"]): sign * (o - e) / math.sqrt(c["V"])
                for c, o, e in zip(d["cells"], d["observed"], d["E"]) if c["V"] >= FLOORS[c["pair"]]}
        if mine.keys() != theirs.keys() or any(abs(mine[k] - theirs[k]) > 1e-9 for k in mine):
            raise ValueError(f"{name} {side}: cell z differ from {task}'s")


def judged(reading):
    return reading.judge({s: reading.design[s]["observed"] for s in KINDS})


def run_score(dl, name, out):
    require(out, "control", name)
    design, fields = designs(dl, name)
    check_committed(name, design)
    reading = Reading(design, fields)
    result = judged(reading)
    x, y = reading.vectors({s: design[s]["observed"] for s in KINDS})
    p = result["p"]
    split, _ = designs(dl, name, section_hand=True)
    t1696.dump(out, f"score_{name}.json", {
        "all": result,
        "verdict": "supported" if p < ALPHA else "refuted" if p > BETA else "mixed",
        "not_deciding": {
            "e_runs_only": judged(Reading(design, fields, kinds=("e",))),
            "i_runs_only": judged(Reading(design, fields, kinds=("i",))),
            "currier_B_only": judged(Reading(design, fields, language="B")),
            "without_shared_tokens": judged(Reading(*designs(dl, name, disjoint=True))),
            "cell_floors_of_t1663_t1679": judged(Reading(design, fields, floored=True)),
            "permuted_within_section_hand": judged(Reading(design, fields, within=("L", "I", "H"))),
            "section_hand_strata": judged(Reading(split, fields, within=("L", "I", "H")))},
        "pages": [{"page": page, "language": fields[page].get("L", "?"), "plume_z": a, "run_z": b,
                   "tokens": w} for page, a, b, w in zip(reading.pages, x, y, reading.weights)]})


def check():
    plume = plume_index()
    assert plume["shedy"][0][2] == 1 and plume["chedy"][0][2] == 0
    rng = random.Random(1)
    pages = [(f"p{p}", {"L": "AB"[p % 2]}, []) for p in range(80)]
    design = {}
    for side, kinds in KINDS.items():
        stream = [(p, k, ("AB"[p % 2], k, 0, t % 5), int(rng.random() < 0.4))
                  for p in range(80) for k in kinds for t in range(40)]
        design[side] = build(pages, stream, kinds)
    assert plume_index() == plume
    fields = {page: f for page, f, _ in pages}
    reading = Reading(design, fields)
    assert len(reading.pages) == 80 and reading.weights[0] == 120
    labels = list(range(80))
    for get in reading.getters[:50]:
        taken = get(labels)
        assert sorted(taken) == labels and all(i % 2 == j % 2 for i, j in enumerate(taken))
    x = [rng.gauss(0, 1) for _ in range(80)]
    y = [rng.gauss(0, 1) for _ in range(80)]
    w = reading.weights
    mx, my = (sum(map(mul, w, v)) / sum(w) for v in (x, y))
    direct = (sum(c * (a - mx) * (b - my) for c, a, b in zip(w, x, y))
              / math.sqrt(sum(c * (a - mx) ** 2 for c, a in zip(w, x))
                          * sum(c * (b - my) ** 2 for c, b in zip(w, y))))
    observed, null = reading.correlations(x, y)
    assert abs(observed - direct) < 1e-12 and len(null) == PERMS
    assert abs(reading.correlations(x, x)[0] - 1) < 1e-12
    counts = made_up(design, rng, NONE, 0.8)
    for side in KINDS:
        assert sum(counts[side]) == sum(design[side]["observed"])
    assert reading.judge(counts)["p"] < ALPHA
    apart = [p for _, p in arm(reading, 7, 20, {"plume": 0.8, "run": 0.8}, 0)]
    assert sum(p < ALPHA for p in apart) <= 2 and sum(p > 0.2 for p in apart) >= 10, apart
    print("t1713 check passed")


def main():
    t1696.below_normal()
    args = sys.argv[1:]
    out = ROOT / "results" / "t1713"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    checked()
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"calibration": run_calibration, "forecast": run_forecast, "control": run_control,
     "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
