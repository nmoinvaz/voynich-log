"""T1620: do v101 letterform variants that share one EVA glyph drift along the line?

Usage: t1620.py check | list DL | control DL | score DL  [--out DIR]
"""
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_ivtff as iv  # noqa: E402
import t442_load  # noqa: E402

SHA = {"ivtff/GC2a-n.txt": "b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f",
       "t744_gc/voyn_101.txt": "f278a451d873c520f7ab509c4af12152698a1d3efd2353924e177a565c17ba7e"}
TABLE_SHA = "688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f"
SEED, SHUFFLES, DRAWS, MIN_TOKENS, PLANT, ALPHA, EPS = 1620, 1000, 20, 100, 0.03, 0.01, 1e-12


def check_that(ok, message):
    if not ok:
        sys.exit(f"check failed: {message}")


def load(raw_lines, table, drop_bang=False):
    """Paragraph lines of 4 or more kept words; a word is (EVA type, [(code, EVA glyph), ...])."""
    meta, out = {}, []
    for raw in raw_lines:
        h = iv.HEAD.match(raw) or re.match(r"<(fRos)>\s*<!(.*)>", raw)
        if h:
            meta[h[1]] = dict(re.findall(r"\$(\w)=(\w+)", h[2]))
            continue
        m = re.match(r"<(f\w+)\.(\d+),([@+*=~&/!]?)([A-Z]\w?)>\s*(.*)", raw.rstrip("\n"))
        if not m or m[3] not in ("@", "+") or not m[4].startswith("P"):
            continue
        words, native = [], []
        for units in iv.tokens(m[5])[0]:
            native.append(units)
            glyphs = [(u, table.get(u, "?")) for u in units]
            eva = "".join(g for _, g in glyphs).replace("'", "")
            if "?" in eva or any("?" in u for u in units) or (drop_bang and "!" in units):
                continue
            words.append((eva, glyphs))
        page = meta.get(m[1], {})
        out.append({"page": m[1], "lang": page.get("L", "?"), "hand": page.get("H", "?"), "words": words,
                    "native": native})
    return out


def kept(lines):
    return [l for l in lines if len(l["words"]) >= 4]


def read(dl, **options):
    with open(Path(dl) / "ivtff" / "GC2a-n.txt", encoding="utf-8") as f:
        return load(f, t442_load.tables()["GC"], **options)


def families_of(table):
    out = defaultdict(list)
    for code, glyph in table.items():
        if glyph != "?":
            out[glyph].append(code)
    return {g: sorted(c) for g, c in sorted(out.items()) if len(c) > 1}


def occurrences(lines, fams):
    """(line, mid-line word, EVA type, glyph, slot, code) for every family glyph."""
    for i, line in enumerate(lines):
        for j, (eva, glyphs) in enumerate(line["words"][1:-1]):
            seen = Counter()
            for code, glyph in glyphs:
                if glyph in fams:
                    yield i, j, eva, glyph, seen[glyph], code
                    seen[glyph] += 1


def twin_strata(lines, variants):
    """glyph -> {(type, slot): [(line, word, code), ...]} holding two or more listed variants."""
    cells = {g: defaultdict(list) for g in variants}
    for i, j, eva, glyph, slot, code in occurrences(lines, variants):
        if code in variants[glyph]:
            cells[glyph][eva, slot].append((i, j, code))
    return {g: {k: v for k, v in sorted(c.items()) if len({t[2] for t in v}) > 1} for g, c in cells.items()}


class Family:
    """U[v] = sum over variant v's tokens of r minus the mean r of the token's (type, slot) stratum."""

    def __init__(self, codes, strata):
        self.codes = codes
        self.n = [0] * len(codes)
        coef = defaultdict(float)
        self.tokens = []
        for tokens in strata.values():
            share = Counter(t[2] for t in tokens)
            for i, j, code in tokens:
                v = codes.index(code)
                self.n[v] += 1
                self.tokens.append((i, j, v))
                for u, other in enumerate(codes):
                    coef[i, j, u] += (u == v) - share[other] / len(tokens)
        self.coef = sorted((i, j, v, c) for (i, j, v), c in coef.items() if c)
        self.strata = strata

    def sums(self, r):
        u = [0.0] * len(self.codes)
        for i, j, v, c in self.coef:
            u[v] += c * r[i][j]
        return u

    def spread(self, u):
        """Token-weighted mean square of the variants' mean within-type rightwardness."""
        return sum(x * x / n for x, n in zip(u, self.n) if n) / sum(self.n)

    def plant(self, v):
        """Change in U from adding PLANT to the rightwardness of every token of variant v."""
        r = defaultdict(dict)
        for i, j, _ in self.tokens:
            r[i].setdefault(j, 0.0)
        for i, j, w in self.tokens:
            if w == v:
                r[i][j] += PLANT
        return self.sums(r)

    def pair_difference(self, u):
        """First code minus second, types weighted by nA nB / (nA + nB)."""
        weight = 0.0
        for tokens in self.strata.values():
            a = sum(t[2] == self.codes[0] for t in tokens)
            weight += a * (len(tokens) - a) / len(tokens)
        return u[0] / weight


def places(lines):
    return [[i / (len(l["words"]) - 1) for i in range(1, len(l["words"]) - 1)] for l in lines]


def shuffled(base, rnd):
    out = []
    for row in base:
        row = row[:]
        rnd.shuffle(row)
        out.append(row)
    return out


def percentile99(values):
    return sorted(values)[(99 * len(values) + 99) // 100 - 1]


def holm(ps, alpha=ALPHA):
    """Names passing Holm's step-down procedure."""
    out = []
    for k, (p, name) in enumerate(sorted((p, n) for n, p in ps.items())):
        if p > alpha / (len(ps) - k):
            break
        out.append(name)
    return out


def verdict(decidable, passing):
    if len(decidable) < 2:
        return "undecided"
    return "supported" if passing else "refuted"


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def inputs(dl):
    for name, sha in SHA.items():
        check_that(digest(Path(dl) / name) == sha, f"digest of {name}")
    check_that(digest(ROOT / "results/t442/t442b_tables.json") == TABLE_SHA, "digest of the table")


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def write(out, name, md):
    (out / name).write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def code_names(codes):
    return " ".join(f"`{c}`" for c in codes)


def native_bytes(units):
    return bytes(int(u[1:-1]) if len(u) > 1 else ord(u) for u in units)


def alignment(dl, lines):
    """GC2a paragraph lines whose code string occurs inside a voyn_101 line of the same page."""
    source = defaultdict(list)
    for row in (Path(dl) / "t744_gc/voyn_101.txt").read_bytes().split(b"\r\n"):
        if not row:
            continue
        tag, _, text = row.partition(b">")
        page = "f" + tag[1:].decode("ascii").split(".")[0]
        source[page].append(bytes(b for b in text[:-1] if b not in b".,"))
    same, other = 0, []
    for line in lines:
        needle = b"".join(native_bytes(w) for w in line["native"])
        if any(needle in s for s in source.get(line["page"], [])):
            same += 1
        elif any(needle in s for rows in source.values() for s in rows):
            other.append((line["page"], "other page"))
        else:
            other.append((line["page"], "not found"))
    return same, other


def run_list(dl, out):
    inputs(dl)
    table = t442_load.tables()["GC"]
    everything = read(dl)
    lines = kept(everything)
    same, other = alignment(dl, lines)
    strict = kept(read(dl, drop_bang=True))
    fams = families_of(table)
    counts = Counter((glyph, code) for *_, glyph, _, code in occurrences(lines, fams))
    listed = {g: [c for c in codes if counts[g, c] >= MIN_TOKENS] for g, codes in fams.items()}
    variants = {g: c for g, c in listed.items() if len(c) > 1}
    strata = twin_strata(lines, variants)
    single = defaultdict(list)
    for code, glyph in table.items():
        single[glyph].append(code)
    codes_mid = Counter(u for l in lines for units in l["native"] for u in units)
    unmapped = {u: n for u, n in sorted(codes_mid.items()) if table.get(u, "?") == "?" and n >= MIN_TOKENS}
    data = {"lines": len(lines), "mid_words": sum(len(l["words"]) - 2 for l in lines),
            "lines_without_bang": len(strict), "mid_words_without_bang": sum(len(l["words"]) - 2 for l in strict),
            "aligned": same, "not_aligned": Counter(why for _, why in other), "unmapped_100_all_positions": unmapped,
            "all": {g: {c: counts[g, c] for c in codes} for g, codes in fams.items()}, "families": {}}
    for g, codes in variants.items():
        fam = Family(codes, strata[g])
        data["families"][g] = {"codes": codes, "mid": [counts[g, c] for c in codes], "twin": fam.n,
                               "types": len({k[0] for k in strata[g]}), "strata": len(strata[g])}
    dump(out, "families.json", data)
    md = ["# T1620 families", "", "Counts only; no position is read.", "",
          f"{data['lines']:,} paragraph lines of 4 or more kept words, {data['mid_words']:,} mid-line words. "
          f"Dropping words with `!`, as T1607 did: {data['lines_without_bang']:,} lines, "
          f"{data['mid_words_without_bang']:,} mid-line words.", "",
          f"Code strings found in `voyn_101.txt` on the same page: {same:,} of {len(lines):,} lines. "
          f"Found only under a tag naming the page another way (rosettes, joint panels): "
          f"{data['not_aligned'].get('other page', 0)}. Not found: {data['not_aligned'].get('not found', 0)}.", "",
          f"Unmapped codes with 100 or more uses in these lines: {unmapped or 'none'}.", "",
          "## Every EVA glyph with two or more v101 codes", "",
          "| EVA | Code | Mid-line tokens | Listed (100 or more) |", "|---|---|---:|---|"]
    for g, codes in fams.items():
        for c in codes:
            md.append(f"| {g} | `{c}` | {counts[g, c]:,} | {'yes' if counts[g, c] >= MIN_TOKENS else 'no'} |")
    md += ["", "## Families with two or more listed variants", "",
           "Twin tokens are those in an EVA word type (and place in the word) that holds two or more of the "
           "variants.", "", "| Family | Variant | Mid-line tokens | Twin tokens | Twin types |", "|---|---|---:|---:|---:|"]
    for g, row in data["families"].items():
        for c, n, t in zip(row["codes"], row["mid"], row["twin"]):
            md.append(f"| {g} | `{c}` | {n:,} | {t:,} | {row['types']:,} |")
    write(out, "families.md", md)


def build(dl, out):
    inputs(dl)
    lines = kept(read(dl))
    listed = json.loads((out / "families.json").read_text())["families"]
    variants = {g: row["codes"] for g, row in sorted(listed.items())}
    strata = twin_strata(lines, variants)
    fams = {g: Family(codes, strata[g]) for g, codes in variants.items()}
    check_that(all(fams[g].n == listed[g]["twin"] for g in fams), "committed family list differs")
    return lines, fams


def null_of(lines, fams):
    base, rnd = places(lines), random.Random(SEED)
    out = {g: [] for g in fams}
    for _ in range(SHUFFLES):
        r = shuffled(base, rnd)
        for g, fam in fams.items():
            out[g].append(fam.spread(fam.sums(r)))
    return out


def run_control(dl, out):
    lines, fams = build(dl, out)
    null = null_of(lines, fams)
    base = places(lines)
    data = {}
    for g, fam in fams.items():
        v = fam.n.index(min(fam.n))
        shift = fam.plant(v)
        q99 = percentile99(null[g])
        row = {"planted_code": fam.codes[v], "q99": q99}
        for arm in ("planted", "unplanted"):
            values = []
            for k in range(DRAWS):
                u = fam.sums(shuffled(base, random.Random(f"{SEED}:{arm}:{g}:{k}")))
                if arm == "planted":
                    u = [a + b for a, b in zip(u, shift)]
                values.append(fam.spread(u))
            row[arm] = {"passes": sum(x > q99 for x in values), "values": values}
        row["decidable"] = row["planted"]["passes"] >= 18 and row["unplanted"]["passes"] <= 1
        data[g] = row
    dump(out, "control.json", data)
    md = ["# T1620 control", "", "Counts are of 20 shuffled copies. Bar: at least 18 planted pass the null's 99th "
          "percentile and at most 1 unplanted.", "",
          "| Family | Planted variant | Null q99 of S | Planted pass | Unplanted pass | Decidable |",
          "|---|---|---:|---:|---:|---|"]
    for g, row in data.items():
        md.append(f"| {g} | `{row['planted_code']}` | {row['q99']:.3e} | {row['planted']['passes']} | "
                  f"{row['unplanted']['passes']} | {'yes' if row['decidable'] else 'no'} |")
    write(out, "control.md", md)


def describe(lines, fams, groups):
    r = places(lines)
    out = {}
    for name, keep in groups.items():
        sub = {g: {k: v for k, v in ((k, [t for t in v if keep(lines[t[0]])]) for k, v in f.strata.items())
                   if len({t[2] for t in v}) > 1} for g, f in fams.items()}
        mids = defaultdict(lambda: [0, 0.0])
        for i, j, _, g, _, code in occurrences(lines, {g: f.codes for g, f in fams.items()}):
            if code in fams[g].codes and keep(lines[i]):
                mids[g, code][0] += 1
                mids[g, code][1] += r[i][j]
        out[name] = {}
        for g, f in fams.items():
            part = Family(f.codes, sub[g])
            u = part.sums(r)
            row = {"mid": [mids[g, c][0] for c in f.codes],
                   "mean": [mids[g, c][1] / mids[g, c][0] if mids[g, c][0] else None for c in f.codes],
                   "twin": part.n, "within": [x / n if n else None for x, n in zip(u, part.n)]}
            if len(f.codes) == 2:
                row["difference"] = part.pair_difference(u) if sum(part.n) else None
            out[name][g] = row
    return out


def num(v, sign=""):
    return "-" if v is None else format(v, f"{sign}.4f")


def run_score(dl, out):
    control = json.loads((out / "control.json").read_text())
    lines, fams = build(dl, out)
    null = null_of(lines, fams)
    base = places(lines)
    decidable = sorted(g for g in fams if control[g]["decidable"])
    tests = {}
    for g in decidable:
        fam = fams[g]
        check_that(percentile99(null[g]) == control[g]["q99"], f"{g}: null differs from the control's")
        s = fam.spread(fam.sums(base))
        ordered = sorted(null[g])
        tests[g] = {"S": s, "q99": control[g]["q99"], "median": ordered[SHUFFLES // 2], "max": ordered[-1],
                    "p": (1 + sum(x >= s - EPS * EPS for x in null[g])) / (1 + SHUFFLES)}
    passing = holm({g: t["p"] for g, t in tests.items()})
    for k, g in enumerate(sorted(tests, key=lambda g: (tests[g]["p"], g))):
        tests[g]["holm_bar"] = ALPHA / (len(tests) - k)
        tests[g]["passes"] = g in passing
    groups = {"all": lambda l: True}
    for field, label in (("lang", "Currier"), ("hand", "hand")):
        for value in sorted({l[field] for l in lines}):
            groups[f"{label} {value}"] = lambda l, f=field, v=value: l[f] == v
    data = {"tests": tests, "decidable": decidable, "passing": sorted(passing),
            "verdict": verdict(decidable, passing), "groups": describe(lines, fams, groups)}
    dump(out, "score.json", data)
    md = ["# T1620 score", "", f"Verdict: **{data['verdict']}**. Decidable: {', '.join(decidable) or 'none'}. "
          f"Passing after Holm at .01: {', '.join(data['passing']) or 'none'}.", "",
          "| Family | S | Null median | Null q99 | p | Holm bar | Passes |", "|---|---:|---:|---:|---:|---:|---|"]
    for g, t in tests.items():
        md.append(f"| {g} | {t['S']:.3e} | {t['median']:.3e} | {t['q99']:.3e} | {t['p']:.4f} | {t['holm_bar']:.4f} | "
                  f"{'yes' if t['passes'] else 'no'} |")
    md += ["", "## Variants (not deciding)", "",
           "Mean is over all mid-line tokens. Within is the mean rightwardness of the variant's twin tokens minus that "
           "of their word type. Difference, for two variants, is the first minus the second within word types.", "",
           "| Group | Family | Variant | Mid-line tokens | Mean | Twin tokens | Within | Difference | Decidable |",
           "|---|---|---|---:|---:|---:|---:|---:|---|"]
    for name, rows in data["groups"].items():
        for g, row in rows.items():
            for k, c in enumerate(fams[g].codes):
                diff = num(row.get("difference"), "+") if k == 0 else ""
                md.append(f"| {name} | {g} | `{c}` | {row['mid'][k]:,} | {num(row['mean'][k])} | {row['twin'][k]:,} | "
                          f"{num(row['within'][k], '+')} | {diff} | {'yes' if g in decidable else 'no'} |")
    write(out, "score.md", md)


def check():
    toy = ["<f1r>      <! $L=A $H=1>", "<f1r.1,@P0>  <%>o.8o.o8.8A.o<$>", "<f1r.2,*P0>  o.o.o.o",
           "<f1r.3,+P0>  o.!o.?.o.@200;.o"]
    table = {"o": "o", "A": "o", "8": "d", "!": "sh"}
    lines = load(toy, table)
    assert [w[0] for w in lines[0]["words"]] == ["o", "do", "od", "do", "o"]
    assert [w[0] for w in lines[1]["words"]] == ["o", "sho", "o", "o"]
    assert [w[0] for w in load(toy, table, drop_bang=True)[1]["words"]] == ["o", "o", "o"]
    assert families_of(table) == {"o": ["A", "o"]}
    strata = twin_strata(lines[:1], {"o": ["A", "o"]})
    assert list(strata["o"]) == [("do", 0)]
    fam = Family(["A", "o"], strata["o"])
    u = fam.sums(places(lines[:1]))
    assert abs(u[0] - 0.25) < 1e-9 and abs(u[1] + 0.25) < 1e-9
    assert abs(fam.pair_difference(u) - 0.5) < 1e-9 and abs(fam.spread(u) - 0.0625) < 1e-9
    shift = fam.plant(0)
    assert abs(shift[0] - PLANT / 2) < 1e-9 and abs(shift[1] + PLANT / 2) < 1e-9
    assert percentile99(list(range(1000))) == 989
    assert holm({"a": 0.001, "b": 0.004, "c": 0.02}) == ["a", "b"] and holm({"a": 0.006, "b": 0.006}) == []
    assert verdict(["a"], ["a"]) == "undecided" and verdict(["a", "b"], []) == "refuted"
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1620"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"list": run_list, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
