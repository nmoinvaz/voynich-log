"""T1735: does a page's absolute run-length lean grow with its share of uncertain ZL3b readings?

Method: results/t1735/plan.md. Strata, tokens, cells and plants are T1712's (T1663, T1679, T1696),
imported unedited.

Usage: t1735.py check | counts|calibration|forecast|control|size|score DL [--out DIR]
"""
import json
import math
import random
import re
import sys
from operator import itemgetter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t1600  # noqa: E402
import t1663  # noqa: E402
import t1679  # noqa: E402
import t1696  # noqa: E402
import t1712  # noqa: E402

SHA = {
    "scripts/t1712.py": "815e60029de475514b891e3df763fa2d6f43769e88e48794ec58e8db010ac9b9",
    "results/t1679/score_IT2a.json":
        "69d55d1120d716540f72fdcfd5ac7275179d9b7cf50a6edca3cc52c454b21244",
}
ZL_SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
NAME, CLASSES = "IT2a", ("e", "i")
NULL_SEED, CALIBRATION_SEED, FORECAST_SEED, CONTROL_SEED = 1735, 17351, 17352, 17353
SIZE_SEED, PER_CLASS_SEED = 17354, 17355
ALPHA, BETA, MIN_TOKENS = 0.01, 0.05, 10
SD_LOW, SD_HIGH, FLAT_SD = 0.3, 0.9, 0.6
DRAWS, NEED_DRAWS, MOST_FALSE, COPIES, NEED_COPIES = 20, 18, 1, 1000, 970
TOPS = [round(1.0 + 0.1 * i, 1) for i in range(21)] + [3.5, 4.0, 5.0, 6.0, 8.0]  # 1.0 to 3.0, then coarser


def zl_words(text):
    """[(word, has an alternative reading, has an illegible glyph)] of a ZL3b locus text."""
    text = re.sub(r"<!.*?>|<@[^>]*>|<%>|<\$>", "", text).replace("<->", ".").replace("<~>", ".")
    if "<" in text:
        raise ValueError(f"unknown tag in {text!r}")
    text = re.sub(r"\[[^\]]*\]", "\x02", text)
    words = (w.strip() for w in re.split(r"[.,]", text))
    return [(w, "\x02" in w, "?" in w) for w in words if w]


def legibility(lines):
    """page -> counts over the words of its paragraph loci."""
    out = {}
    for raw in lines:
        m = t1600.LOCUS.match(raw.rstrip("\n"))
        if not m or not m[4].startswith("P"):
            continue
        row = out.setdefault(m[1], {"words": 0, "uncertain": 0, "alternative": 0, "illegible": 0})
        for _, alternative, illegible in zl_words(m[5]):
            row["words"] += 1
            row["uncertain"] += alternative or illegible
            row["alternative"] += alternative
            row["illegible"] += illegible
    return out


def read_zl(dl):
    path = Path(dl) / "ivtff" / "ZL3b-n.txt"
    if t1663.sha(path) != ZL_SHA:
        raise SystemExit("ZL3b: unexpected SHA-256")
    return legibility(path.read_text(encoding="utf-8").splitlines(keepends=True))


def build_pooled(pages, stream):
    """One cell per page over all the twin tokens of `stream`, in T1712's strata."""
    t1663.GLYPHS, t1663.MIN_V = ("all",), 1e-9
    design = t1663.build(pages, iter(stream))
    design["keys"] = sorted({s[2] for s in stream})
    return design


def page_design(dl, name, classes=CLASSES):
    pages = t1663.read_pages(dl, name)
    index = t1679.twin_index(t1679.twin_lists(name))
    stream = [(page, "all", key, label)
              for page, cls, key, label in t1663.tokens(pages, index) if cls in classes]
    design = build_pooled(pages, stream)
    design["number"] = {page: n for n, (page, _, _) in enumerate(pages)}
    return design


def kept_pages(design, share):
    """[(cell id, page)] of the pages scored."""
    return [(i, c["page"]) for i, c in enumerate(design["cells"])
            if c["tokens"] >= MIN_TOKENS and c["page"] in share]


def ranks(values):
    """Twice the tie-averaged rank of each value, so every rank is a whole number."""
    order = sorted(range(len(values)), key=values.__getitem__)
    out, start = [0] * len(values), 0
    while start < len(order):
        end = start
        while end + 1 < len(order) and values[order[end + 1]] == values[order[start]]:
            end += 1
        for k in range(start, end + 1):
            out[order[k]] = start + end + 2
        start = end + 1
    return out


class Study:
    """Spearman rho of page lean and share, against shares permuted within Currier language."""

    def __init__(self, shares, languages):
        self.share = ranks(shares)
        self.n = len(shares)
        blocks = {}
        for i, language in enumerate(languages):
            blocks.setdefault(language, []).append(i)
        blocks = [blocks[k] for k in sorted(blocks)]
        rng = random.Random(NULL_SEED)
        self.perms = []
        for _ in range(t1663.PERMS):
            moved = self.share[:]
            for ids in blocks:
                values = [self.share[i] for i in ids]
                rng.shuffle(values)
                for i, v in zip(ids, values):
                    moved[i] = v
            self.perms.append(moved)
        self.mean = self.n + 1  # of the doubled ranks
        self.spread = sum(r * r for r in self.share) - self.n * self.mean ** 2

    def judge(self, leans):
        z = ranks(leans)
        observed = math.sumprod(self.share, z)
        sums = sorted(math.sumprod(p, z) for p in self.perms)
        base = self.n * self.mean ** 2
        scale = math.sqrt(self.spread * (sum(r * r for r in z) - base))
        hits = sum(s >= observed for s in sums)
        return {"rho": (observed - base) / scale, "hits": hits, "p": (1 + hits) / (1 + len(sums)),
                "null_mean": (sum(sums) / len(sums) - base) / scale,
                "null_q99": (t1663.quantile(sums, 99) - base) / scale,
                "null_max": (sums[-1] - base) / scale}


def z_of(design, counts, ids):
    return [(counts[i] - design["E"][i]) / math.sqrt(design["V"][i]) for i in ids]


class Bench:
    """A page design with the shares of its scored pages."""

    def __init__(self, design, share, fields):
        rows = kept_pages(design, share)
        self.design = design
        self.ids = [i for i, _ in rows]
        self.pages = [p for _, p in rows]
        self.shares = [share[p] for p in self.pages]
        self.low, self.high = min(self.shares), max(self.shares)
        if len(rows) < 20 or self.high <= self.low:
            raise SystemExit("undecided: under 20 pages or every share alike")
        self.all_shares = [share.get(p, self.low) for p in fields]
        self.study = Study(self.shares, [fields[p].get("L", "?") for p in self.pages])

    def growth(self, top):
        """Lean SD per page number, linear in the share from SD_LOW to `top`."""
        span = self.high - self.low
        return [SD_LOW + (top - SD_LOW) * min(1.0, max(0.0, (s - self.low) / span))
                for s in self.all_shares]

    def judged(self, counts):
        return self.study.judge([abs(z) for z in z_of(self.design, counts, self.ids)])

    def copies(self, seed, number, sds, per_class=False):
        design = self.design
        twins = sorted({(cls, twin) for _, cls, twin, _ in design["keys"]})
        rng = random.Random(seed)
        rows = []
        for _ in range(number):
            draws = {}
            for p, sd in enumerate(sds):
                if per_class:
                    by_class = {cls: rng.gauss(0, 1) * sd for cls in CLASSES}
                else:
                    by_class = dict.fromkeys(CLASSES, rng.gauss(0, 1) * sd)
                for cls, twin in twins:
                    draws[p, cls, twin] = by_class[cls]
            result = self.judged(t1696.planted(design, rng, draws))
            rows.append({"rho": result["rho"], "p": result["p"]})
        return rows


def summary(rows):
    values = sorted(r["rho"] for r in rows)
    return {"copies": len(rows), "below_alpha": sum(r["p"] < ALPHA for r in rows),
            "above_beta": sum(r["p"] > BETA for r in rows), "rho_min": values[0],
            "rho_median": t1663.quantile(values, 50), "rho_max": values[-1]}


def fields_of(dl, name):
    return {page: f for page, f, _ in t1663.read_pages(dl, name)}


def shares_of(rows):
    return {page: r["uncertain"] / r["words"] for page, r in rows.items() if r["words"]}


def counts_record(dl):
    zl = read_zl(dl)
    share, fields = shares_of(zl), fields_of(dl, NAME)
    design = page_design(dl, NAME)
    tokens = {c["page"]: c["tokens"] for c in design["cells"]}
    bench = Bench(design, share, fields)
    scored = set(bench.pages)
    pages = [{"page": p, "language": fields[p].get("L", "?"), "twin_tokens": tokens.get(p, 0),
              "scored": p in scored, **zl.get(p, {"words": 0, "uncertain": 0, "alternative": 0,
                                                  "illegible": 0})} for p in fields]
    used = sorted(bench.shares)
    by_language = {}
    for page, s in zip(bench.pages, bench.shares):
        by_language.setdefault(fields[page].get("L", "?"), []).append(s)
    return {"pages": pages, "scored_pages": len(bench.pages),
            "tokens_on_scored_pages": sum(tokens[p] for p in bench.pages),
            "pages_10_tokens_without_zl_words": [p for p in fields
                                                 if tokens.get(p, 0) >= MIN_TOKENS and p not in share],
            "share": {"min": used[0], "q25": t1663.quantile(used, 25), "median": t1663.quantile(used, 50),
                      "q75": t1663.quantile(used, 75), "max": used[-1], "zero_pages": used.count(0.0)},
            "by_language": {k: {"pages": len(v), "median": t1663.quantile(sorted(v), 50)}
                            for k, v in sorted(by_language.items())}}


def committed_bench(dl, out):
    if t1663.load_json(out, "counts.json") != counts_record(dl):
        raise ValueError("counts differ from the committed file")
    return Bench(page_design(dl, NAME), shares_of(read_zl(dl)), fields_of(dl, NAME))


def require(out, gate):
    if not t1663.load_json(out, f"{gate}.json")["pass"]:
        raise SystemExit(f"{gate} failed, so this phase is not run")


def run_counts(dl, out):
    t1696.dump(out, "counts.json", counts_record(dl))


def run_calibration(dl, out):
    bench = committed_bench(dl, out)
    rows = bench.copies(CALIBRATION_SEED, DRAWS, [FLAT_SD] * len(bench.all_shares))
    record = {**summary(rows), "draws": rows, "most": MOST_FALSE}
    t1696.dump(out, "calibration.json", {**record, "pass": record["below_alpha"] <= MOST_FALSE})


def run_forecast(dl, out):
    require(out, "calibration")
    bench = committed_bench(dl, out)

    def power(top, seed=FORECAST_SEED, per_class=False):
        return summary(bench.copies(seed, COPIES, bench.growth(top), per_class))

    main_arm = power(SD_HIGH)
    result = {**main_arm, "sd_low": SD_LOW, "sd_high": SD_HIGH, "need": NEED_COPIES,
              "pass": main_arm["below_alpha"] >= NEED_COPIES,
              "per_class_leans_not_deciding": power(SD_HIGH, PER_CLASS_SEED, True)}
    if not result["pass"]:
        tried, low, high = {}, 0, len(TOPS)
        while low < high:  # smallest top SD reaching the bar, power rising with it
            mid = (low + high) // 2
            count = power(TOPS[mid])["below_alpha"]
            tried[f"{TOPS[mid]:.1f}"] = count
            if count >= NEED_COPIES:
                high = mid
            else:
                low = mid + 1
        result["top_sd_needed"] = TOPS[low] if low < len(TOPS) else None
        result["top_sd_tried"] = tried
    t1696.dump(out, "forecast.json", result)


def run_control(dl, out):
    require(out, "forecast")
    bench = committed_bench(dl, out)
    rows = bench.copies(CONTROL_SEED, DRAWS, bench.growth(SD_HIGH))
    record = {**summary(rows), "draws": rows, "need": NEED_DRAWS}
    t1696.dump(out, "control.json", {**record, "pass": record["below_alpha"] >= NEED_DRAWS})


def run_size(dl, out):
    bench = committed_bench(dl, out)
    rows = bench.copies(SIZE_SEED, COPIES, [FLAT_SD] * len(bench.all_shares))
    t1696.dump(out, "size.json", summary(rows))


def observed(bench):
    z = z_of(bench.design, bench.design["observed"], bench.ids)
    return {**bench.study.judge([abs(x) for x in z]), "pages": len(z)}, z


def check_t1679(dl):
    """The e and i designs give T1679's committed page z."""
    stored = json.loads((ROOT / "results/t1679/score_IT2a.json").read_text(encoding="utf-8"))
    for cls in CLASSES:
        design = page_design(dl, NAME, (cls,))
        mine = {c["page"]: z for c, z, v in zip(design["cells"],
                                                z_of(design, design["observed"], range(len(design["cells"]))),
                                                design["V"]) if v >= 1}
        theirs = {r["page"]: r["z"] for r in stored["cells"] if r["pair"] == cls}
        if sorted(mine) != sorted(theirs) or any(abs(mine[p] - theirs[p]) > 1e-9 for p in mine):
            raise ValueError(f"{cls}: page z differs from T1679's")


def floored(dl, share, fields):
    """Page z pooled over T1712's qualifying twin cells only (V of 1 or more each)."""
    t1712.setup()
    cells = t1712.committed_design(dl, NAME)
    rows = {}
    for c, o, e, v in zip(cells["cells"], cells["observed"], cells["E"], cells["V"]):
        row = rows.setdefault(c["page"], [0, 0.0, 0.0, 0])
        for k, x in enumerate((o, e, v, c["tokens"])):
            row[k] += x
    pages = [p for p in fields if p in rows and p in share and rows[p][3] >= MIN_TOKENS]
    study = Study([share[p] for p in pages], [fields[p].get("L", "?") for p in pages])
    leans = [abs((rows[p][0] - rows[p][1]) / math.sqrt(rows[p][2])) for p in pages]
    return {**study.judge(leans), "pages": len(pages)}


def run_score(dl, out):
    require(out, "control")
    bench = committed_bench(dl, out)
    check_t1679(dl)
    share = shares_of(read_zl(dl))
    result, z = observed(bench)
    p = result["p"]
    tokens = [bench.design["cells"][i]["tokens"] for i in bench.ids]
    languages = [fields_of(dl, NAME)[page].get("L", "?") for page in bench.pages]
    size = Study([float(t) for t in tokens], languages)
    extra = {}
    for name in (NAME, "GC2a"):
        fields = fields_of(dl, name)
        for label, classes in (("pooled", CLASSES), ("e", ("e",)), ("i", ("i",))):
            if (name, label) != (NAME, "pooled"):
                other = Bench(page_design(dl, name, classes), share, fields)
                extra[f"{name} {label}"] = observed(other)[0]
    extra["IT2a qualifying twin cells only"] = floored(dl, share, fields_of(dl, NAME))
    extra["IT2a twin tokens against lean"] = size.judge([abs(x) for x in z])
    extra["IT2a twin tokens against share"] = size.judge(bench.shares)
    t1696.dump(out, "score.json", {
        "deciding": result,
        "verdict": "supported" if p < ALPHA else "refuted" if p > BETA else "mixed",
        "pages": [{"page": page, "share": s, "z": x, "twin_tokens": t, "language": lang}
                  for page, s, x, t, lang in zip(bench.pages, bench.shares, z, tokens, languages)],
        "not_deciding": extra})


def check():
    t1712.check()
    assert zl_words("<%>a.b,c<->d<~>e<!corr?>.<@H=2>f<$>") == [(w, False, False) for w in "abcdef"]
    got = zl_words("ab[c:o].{ck}y.@192;x.d?n.???.[{cto}:@194;]y,c'y")
    assert [(a, i) for _, a, i in got] == [(1, 0), (0, 0), (0, 0), (0, 1), (0, 1), (1, 0), (0, 0)], got
    got = legibility(["<f1r.1,@P0>       a.b?.[c:d]\n", "<f1r.2,*Pt>  e\n", "<f1r.3,@Lc>  ?\n"])
    assert got == {"f1r": {"words": 4, "uncertain": 2, "alternative": 1, "illegible": 1}}, got
    assert ranks([5, 1, 5, 2]) == [7, 2, 7, 4]
    study = Study([float(i) for i in range(30)], ["A", "B"] * 15)
    assert abs(study.judge(list(range(30)))["rho"] - 1) < 1e-12
    assert study.judge(list(range(30)))["p"] < 0.001 and study.judge(list(range(30, 0, -1)))["p"] > 0.99
    home = sorted(study.share)
    for moved in study.perms[:50]:
        assert sorted(moved) == home and sorted(moved[::2]) == sorted(study.share[::2])
    fields = {str(p): {"L": "AB"[p % 2]} for p in range(60)}
    pages = [(p, f, []) for p, f in fields.items()]
    stream = [(int(p), "all", ("AB"[int(p) % 2], cls, 0, 0), int(t < 10))
              for p in fields for cls in CLASSES for t in range(20)]
    design = build_pooled(pages, stream)
    bench = Bench(design, {p: int(p) / 100 for p in fields}, fields)
    assert len(bench.ids) == 60 and bench.growth(SD_HIGH)[0] == SD_LOW
    assert abs(bench.growth(SD_HIGH)[-1] - SD_HIGH) < 1e-12
    strong = summary(bench.copies(1, 20, bench.growth(4.0)))
    flat = summary(bench.copies(2, 20, [FLAT_SD] * 60))
    assert strong["below_alpha"] >= 15 and flat["below_alpha"] <= 2, (strong, flat)
    print("t1735 check passed")


def main():
    t1696.below_normal()
    args = sys.argv[1:]
    out = ROOT / "results" / "t1735"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    for name, known in SHA.items():
        if t1663.sha(ROOT / name) != known:
            raise SystemExit(f"{name}: unexpected SHA-256")
    t1712.setup()
    {"counts": run_counts, "calibration": run_calibration, "forecast": run_forecast,
     "control": run_control, "size": run_size, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
