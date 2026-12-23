"""T1686: does a page's run-length lean follow how large the page is written?

Method: results/t1686/plan.md. Cells, twins and margins are T1679's, imported unedited.

Usage: t1686.py check | sizes|forecast|control|score FILE DL [--out DIR]
"""
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1663  # noqa: E402
import t1679  # noqa: E402

SHA = {
    "scripts/t1679.py": "3cf0bb556dfea559be128ff9166d5c7289b672137eeceea2ba7a5392c409d6e1",
    "scripts/t1663.py": "ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137",
}
PERMS, NULL_SEED, FORECAST_SEED, CONTROL_SEED, NULL_ARM_SEED = 10000, 1686, 16861, 16862, 16863
SHIFT, MIN_V, MIN_FULL = 0.6, 4, 4
COPIES, NEED_COPIES, DRAWS, NEED_DRAWS, SLACK = 1000, 970, 20, 18, 1e-9
CLASSES = ("e", "i")
GLYPH = {"IT2a": r"[a-z?]", "GC2a": r"\S"}  # v101 uses most characters as glyphs
HEAD = re.compile(r"^<(f\w+)>\s+<!(.*)>\s*$")
LOCUS = re.compile(r"^<(f\w+)\.(\d+),([@+*=~&!])(P\w*)>\s*(.*)$")


# page sizes: T1630's full-line rule

def words_in(raw, glyph):
    """Words of a line: tokens between . or , that hold a glyph, once <...> markup is gone."""
    text = re.sub(r"<[^>]*>", "", raw)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return sum(1 for token in re.split(r"[.,]", text) if re.search(glyph, token))


def full_lines(lines, glyph):
    """page -> {L, I, words: word count of each full line}, in file order."""
    pages = {}
    for raw in lines:
        raw = raw.rstrip("\n")
        if raw.startswith("#"):
            continue
        head = HEAD.match(raw)
        if head:
            fields = dict(re.findall(r"\$(\w)=(\S+)", head[2]))
            pages[head[1]] = {"L": fields.get("L", "?"), "I": fields.get("I", "?"), "words": []}
            continue
        locus = LOCUS.match(raw)
        if locus and locus[1] in pages:
            text = locus[5]
            if "<$>" in text or "<->" in text or "<~>" in text:
                continue
            pages[locus[1]]["words"].append(words_in(text, glyph))
    return pages


# cells and page scores

def design_of(dl, name):
    """T1679's design, checked against its committed cells. `observed` is removed unless scoring."""
    design = t1663.committed_design(dl, name, ROOT / "results" / "t1679")
    return design


def variance_by_page(cells, variances, cls=None):
    rows = {}
    for c, v in zip(cells, variances):
        if cls is None or c["pair"] == cls:
            rows.setdefault(c["page"], []).append(v)
    return {page: math.fsum(r) for page, r in rows.items()}


def page_set(design, sizes):
    """Pages that are scored: a Currier language, summed V at least MIN_V and enough full lines."""
    total = variance_by_page(design["cells"], design["V"])
    return sorted(p for p, v in total.items()
                  if v >= MIN_V and p in sizes and sizes[p]["language"] != "?"
                  and sizes[p]["full_lines"] >= MIN_FULL)


def signed_scores(design, a_counts, pages, cls=None):
    """Summed O - E over the root of summed V, for each page in `pages` that has a cell."""
    top, bottom = {}, {}
    for c, o, e, v in zip(design["cells"], a_counts, design["E"], design["V"]):
        if cls is None or c["pair"] == cls:
            top.setdefault(c["page"], []).append(o - e)
            bottom.setdefault(c["page"], []).append(v)
    return {p: math.fsum(top[p]) / math.sqrt(math.fsum(bottom[p])) for p in pages if p in top}


# statistic and null

def centered(values):
    mean = math.fsum(values) / len(values)
    out = [v - mean for v in values]
    return out, math.sqrt(math.fsum(v * v for v in out))


class Frame:
    """A page set with its sizes and the 10,000 permutations of size within language x section."""

    def __init__(self, pages, sizes, perms=PERMS):
        self.langs = {}
        for lang in sorted({sizes[p]["language"] for p in pages}):
            ids = [p for p in pages if sizes[p]["language"] == lang]
            if len(ids) < 3:
                continue
            x, norm = centered(t1663.ranks([sizes[p]["words_per_line"] for p in ids]))
            blocks = {}
            for i, p in enumerate(ids):
                blocks.setdefault(sizes[p]["section"], []).append(i)
            self.langs[lang] = {"pages": ids, "x": x, "norm": norm,
                                "blocks": [blocks[s] for s in sorted(blocks)], "perms": []}
        rng = random.Random(NULL_SEED)
        for _ in range(perms):
            for frame in self.langs.values():
                out = list(frame["x"])
                for block in frame["blocks"]:
                    values = [out[i] for i in block]
                    rng.shuffle(values)
                    for i, v in zip(block, values):
                        out[i] = v
                frame["perms"].append(out)

    def measure(self, scores):
        """Rho per language and pooled, observed and under each permutation, as Fisher z."""
        per = {}
        for lang, frame in self.langs.items():
            y, norm = centered(t1663.ranks([scores[p] for p in frame["pages"]]))
            scale = frame["norm"] * norm
            per[lang] = [math.atanh(math.sumprod(x, y) / scale) for x in (frame["x"], *frame["perms"])]
        total = sum(len(f["pages"]) for f in self.langs.values())
        pooled = [math.fsum(len(self.langs[lang]["pages"]) * z[i] for lang, z in per.items()) / total
                  for i in range(len(next(iter(per.values()))))]
        return {"pooled": pooled, **{f"language {lang}": z for lang, z in per.items()}}


def judge(values):
    """values[0] is observed, the rest the null. p is twice the smaller tail."""
    observed, null = values[0], values[1:]
    n = len(null)
    high = (1 + sum(v >= observed - SLACK for v in null)) / (1 + n)
    low = (1 + sum(v <= observed + SLACK for v in null)) / (1 + n)
    wide = (1 + sum(abs(v) >= abs(observed) - SLACK for v in null)) / (1 + n)
    ordered = sorted(null)
    return {"rho": math.tanh(observed), "p": min(1.0, 2 * min(high, low)), "p_upper": high, "p_lower": low,
            "p_absolute": wide, "null_mean_rho": math.tanh(math.fsum(null) / n),
            "null_rho_2.5": math.tanh(t1663.quantile(ordered, 2.5)),
            "null_rho_97.5": math.tanh(t1663.quantile(ordered, 97.5))}


def readings(frame, scores):
    out = {}
    for key, values in frame.measure(scores).items():
        pages = (sum(len(f["pages"]) for f in frame.langs.values()) if key == "pooled"
                 else len(frame.langs[key.split()[1]]["pages"]))
        out[key] = {"pages": pages, **judge(values)}
    return out


# planted copies

def standardized(pages, sizes):
    x, norm = centered([sizes[p]["words_per_line"] for p in pages])
    sd = norm / math.sqrt(len(pages))
    return {p: v / sd for p, v in zip(pages, x)}


def intercept(shifts, total):
    """c with sum of logistic(c + shift) equal to total."""
    low, high = -40.0, 40.0
    for _ in range(60):
        mid = (low + high) / 2
        if sum(1 / (1 + math.exp(-mid - s)) for s in shifts) < total:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def plant_chances(design, shift_of_page):
    """Per stratum: (cell ids, A total, chance per token). The intercept does not change the law
    given the total, it only makes the rejection draw below quick."""
    out = []
    for ids, pages, ones in design["strata"]:
        if ones == 0 or ones == len(ids):
            out.append((ids, ones, None))
            continue
        shifts = [shift_of_page.get(p, 0.0) for p in pages]
        c = intercept(shifts, ones)
        out.append((ids, ones, [1 / (1 + math.exp(-c - s)) for s in shifts]))
    return out


def planted(design, chances, rng):
    """A redeal with each token's odds of the longer form moved by its page's shift, margins kept."""
    out = [0] * (len(design["cells"]) + 1)
    random_ = rng.random
    for ids, ones, probs in chances:
        if probs is None:
            if ones:
                for c in ids:
                    out[c] += 1
            continue
        while True:
            hits = [c for c, q in zip(ids, probs) if random_() < q]
            if len(hits) == ones:
                break
        for c in hits:
            out[c] += 1
    return out


def shifts_for(design, pages, sizes):
    """page number in the design -> planted log-odds shift."""
    z = standardized(pages, sizes)
    names = design["page_names"]
    return {i: SHIFT * z[name] for i, name in enumerate(names) if name in z}


# phases

def load(dl, name, scoring=False):
    for path, want in SHA.items():
        if t1663.sha(ROOT / path) != want:
            raise SystemExit(f"{path}: unexpected SHA-256")
    t1679.apply_rule()
    design = design_of(dl, name)
    design["page_names"] = [page for page, _, _ in t1663.read_pages(dl, name)]
    if not scoring:
        del design["observed"]
    return design


def size_table(dl, name):
    path = Path(dl) / "ivtff" / f"{name}-n.txt"
    if t1663.sha(path) != t1663.SHA[name]:
        raise SystemExit(f"{name}: unexpected SHA-256")
    out = {}
    for page, row in full_lines(path.read_text(encoding="utf-8").splitlines(), GLYPH[name]).items():
        if row["words"]:
            out[page] = {"language": row["L"], "section": row["I"], "full_lines": len(row["words"]),
                         "words": sum(row["words"]), "words_per_line": sum(row["words"]) / len(row["words"])}
    return out


def sizes_record(dl, name, design):
    sizes = size_table(dl, name)
    pages = page_set(design, sizes)
    total = variance_by_page(design["cells"], design["V"])
    return {"sizes": sizes, "scored_pages": pages, "summed_V": {p: total[p] for p in pages},
            "pages_by_language": {lang: sum(sizes[p]["language"] == lang for p in pages)
                                  for lang in sorted({sizes[p]["language"] for p in pages})},
            "dropped": {
                "V_below_4": sum(v < MIN_V for v in total.values()),
                "fewer_than_4_full_lines": sum(v >= MIN_V and (p not in sizes or sizes[p]["full_lines"] < MIN_FULL)
                                               for p, v in total.items()),
                "no_language": sum(v >= MIN_V and p in sizes and sizes[p]["full_lines"] >= MIN_FULL
                                   and sizes[p]["language"] == "?" for p, v in total.items())}}


def committed_sizes(dl, name, design, out):
    stored = t1663.load_json(out, f"sizes_{name}.json")
    if stored != sizes_record(dl, name, design):
        raise ValueError("sizes differ from the committed file")
    return stored["sizes"], stored["scored_pages"]


def run_sizes(dl, name, out):
    t1663.dump(out, f"sizes_{name}.json", sizes_record(dl, name, load(dl, name)))


def copies(design, pages, sizes, frame, chances, seed, count):
    rng = random.Random(seed)
    out = []
    for _ in range(count):
        counts = planted(design, chances, rng)
        got = judge(frame.measure(signed_scores(design, counts, pages))["pooled"])
        out.append((got["rho"], got["p"]))
    return out


def run_forecast(dl, name, out):
    design = load(dl, name)
    sizes, pages = committed_sizes(dl, name, design, out)
    frame = Frame(pages, sizes)
    chances = plant_chances(design, shifts_for(design, pages, sizes))
    got = copies(design, pages, sizes, frame, chances, FORECAST_SEED, COPIES)
    below = sum(p < .01 for _, p in got)
    rhos = sorted(r for r, _ in got)
    t1663.dump(out, f"forecast_{name}.json", {
        "copies": COPIES, "p_below_01": below, "need": NEED_COPIES, "pass": below >= NEED_COPIES,
        "rho_min": rhos[0], "rho_median": t1663.quantile(rhos, 50), "rho_max": rhos[-1],
        "p_max": max(p for _, p in got)})


def run_control(dl, name, out):
    if not t1663.load_json(out, f"forecast_{name}.json")["pass"]:
        raise SystemExit(f"{name}: the forecast failed, so nothing more is run")
    design = load(dl, name)
    sizes, pages = committed_sizes(dl, name, design, out)
    frame = Frame(pages, sizes)
    chances = plant_chances(design, shifts_for(design, pages, sizes))
    got = copies(design, pages, sizes, frame, chances, CONTROL_SEED, DRAWS)
    below = sum(p < .01 for _, p in got)
    t1663.dump(out, f"control_{name}.json", {
        "draws": [{"rho": r, "p": p} for r, p in got], "p_below_01": below, "need": NEED_DRAWS,
        "pass": below >= NEED_DRAWS})
    flat = plant_chances(design, {})
    got = copies(design, pages, sizes, frame, flat, NULL_ARM_SEED, DRAWS)
    t1663.dump(out, f"null_arm_{name}.json", {
        "draws": [{"rho": r, "p": p} for r, p in got],
        "p_below_01": sum(p < .01 for _, p in got), "p_below_05": sum(p < .05 for _, p in got)})


def t1663_scores(name, pages):
    """T1663's signed score of each page with summed V at least MIN_V, from its committed files."""
    old = json.loads(t1679.checked(f"results/t1663/cells_{name}.json").read_text())["cells"]
    zs = json.loads(t1679.checked(f"results/t1663/score_{name}.json").read_text())["cells"]
    v = {(c["page"], c["pair"]): c["V"] for c in old}
    top, bottom = {}, {}
    for c in zs:
        var = v[c["page"], c["pair"]]
        top.setdefault(c["page"], []).append(c["z"] * math.sqrt(var))
        bottom.setdefault(c["page"], []).append(var)
    return {p: math.fsum(top[p]) / math.sqrt(math.fsum(bottom[p]))
            for p in pages if p in top and math.fsum(bottom[p]) >= MIN_V}


def check_against_t1679(name, design):
    """The observed counts must give T1679's committed page z values."""
    stored = json.loads((ROOT / "results" / "t1679" / f"score_{name}.json").read_text())["cells"]
    mine = [(c["page"], c["pair"], (o - e) / math.sqrt(v))
            for c, o, e, v in zip(design["cells"], design["observed"], design["E"], design["V"])]
    if mine != [(c["page"], c["pair"], c["z"]) for c in stored]:
        raise ValueError("page scores differ from T1679's")


def run_score(dl, name, out):
    for gate in {"IT2a", name}:
        if not t1663.load_json(out, f"control_{gate}.json")["pass"]:
            raise SystemExit(f"{gate}: the positive control failed, so {name} is not scored")
    design = load(dl, name, scoring=True)
    check_against_t1679(name, design)
    sizes, pages = committed_sizes(dl, name, design, out)
    scores = signed_scores(design, design["observed"], pages)
    result = readings(Frame(pages, sizes), scores)
    p = result["pooled"]["p"]
    classes = {}
    for cls in CLASSES:
        got = signed_scores(design, design["observed"], pages, cls)
        classes[cls] = readings(Frame(sorted(got), sizes), got)
    other = t1663_scores(name, pages)
    t1663.dump(out, f"score_{name}.json", {
        "pooled": result["pooled"], "by_language": {k: v for k, v in result.items() if k != "pooled"},
        "verdict": "supported" if p < .01 else "refuted" if p > .05 else "mixed",
        "classes_not_deciding": classes,
        "t1663_not_deciding": readings(Frame(sorted(other), sizes), other),
        "points": [{"page": p_, "language": sizes[p_]["language"], "section": sizes[p_]["section"],
                    "words_per_line": sizes[p_]["words_per_line"], "score": scores[p_]} for p_ in pages]})


def check():
    lines = ["<f1r>      <! $I=H $L=A>", "<f1r.1,@P0>      <%>aa.bb,cc<!x>.dd", "<f1r.2,+P0>      aa.bb.[cc:dd]",
             "<f1r.3,+P0>      aa<->bb", "<f1r.4,+P0>      aa.bb<$>", "<f1r.5,@Lz>      aa.bb"]
    assert full_lines(lines, GLYPH["IT2a"]) == {"f1r": {"L": "A", "I": "H", "words": [4, 3]}}
    sizes = {f"p{i}": {"language": "AB"[i // 12], "section": "XY"[i % 2], "words_per_line": i % 12 + (i % 2)}
             for i in range(24)}
    pages = sorted(sizes)
    frame = Frame(pages, sizes, 200)
    for f in frame.langs.values():
        for perm in f["perms"]:
            for block in f["blocks"]:
                assert sorted(perm[i] for i in block) == sorted(f["x"][i] for i in block)
    scores = {p: sizes[p]["words_per_line"] + .001 * int(p[1:]) for p in pages}
    got = readings(frame, scores)
    for key in ("language A", "language B"):
        ids = frame.langs[key[-1]]["pages"]
        want = t1663.spearman([sizes[p]["words_per_line"] for p in ids], [scores[p] for p in ids])
        assert abs(got[key]["rho"] - want) < 1e-12
    assert got["pooled"]["p"] < .02 and got["pooled"]["pages"] == 24
    assert judge([0.0, 0.0, 0.0])["p"] == 1.0
    assert judge([3.0, *[0.0] * 99])["p"] == .02 and judge([-3.0, *[0.0] * 99])["p"] == .02
    assert abs(sum(1 / (1 + math.exp(-intercept([0, 1, -1, 2], 2.5) - s)) for s in (0, 1, -1, 2)) - 2.5) < 1e-9
    design = {"cells": [0, 1], "strata": [([0] * 10 + [1] * 10, [0] * 10 + [1] * 10, 10)]}
    rng = random.Random(5)
    chances = plant_chances(design, {0: 1.0, 1: -1.0})
    draws = [planted(design, chances, rng) for _ in range(500)]
    assert all(d[0] + d[1] == 10 for d in draws) and sum(d[0] for d in draws) / 500 > 6.5
    z = standardized(["p0", "p1", "p2"], sizes)
    assert abs(sum(z.values())) < 1e-12 and abs(sum(v * v for v in z.values()) - 3) < 1e-12
    print("t1686 check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1686"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, name, dl = args
    {"sizes": run_sizes, "forecast": run_forecast, "control": run_control, "score": run_score}[phase](dl, name, out)


if __name__ == "__main__":
    main()
