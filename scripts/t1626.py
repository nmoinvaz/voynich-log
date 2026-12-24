"""T1626: fading ink as a cause of the mid-line glyph drift. Method: results/t1626/plan.md.

Usage: t1626.py check | counts DL | control DL | score DL  [--out DIR]
"""
import json
import math
import random
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import t442_load  # noqa: E402
import t1600  # noqa: E402

PAIRS, LABEL = t1600.GLYPH_PAIRS, t1600.LABEL
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt", "GC2a": "GC2a-n.txt"}
SEED, BOOTSTRAPS, LOW, HIGH = 1626, 1000, 24, 974
DRAWS, FADE, MARK = 20, 0.10, 0.5
MIN_CLEAN, MIN_POSITIVE, MAX_NEGATIVE, MIN_GRADED = 30, 18, 2, 2
MIDPOINTS = (1 / 6, 1 / 2, 5 / 6)
UNIT = re.compile(r"\[([^\]]*)\]|@\d{3};|.")
ARMS = ("shared", "zl_only")


def zl_words(text):
    """(reading, bracket spans, '?' positions) for each word of a ZL locus text."""
    t = re.sub(r"<!.*?>|<@[^>]*>", "", text).replace("{", "").replace("}", "")
    t = t.replace("<%>", "").replace("<$>", "").replace("<->", ".").replace("<~>", ".")
    t = "".join(re.sub(r"<[^>]*>", "", t).split())
    words = []
    for raw in re.split(r"[.,](?![^\[\]]*\])", t):
        read, spans, qs = "", [], []
        for m in UNIT.finditer(raw):
            if m[1] is not None:
                first = m[1].split(":")[0].replace("'", "")
                spans.append((len(read), len(read) + len(first)))
                read += first
            elif m[0] != "'":
                if m[0] == "?":
                    qs.append(len(read))
                read += m[0]
        if read:
            words.append((read, tuple(spans), tuple(qs)))
    return words


def loci(path, table, locators):
    """(page, number) -> (locus text, words as T1607's loader gives them, unreadable ones as None)."""
    out = {}
    with open(path, encoding="utf-8") as f:
        for raw in f:
            m = t1600.LOCUS.match(raw.rstrip("\n"))
            if not m:
                continue
            line = t1600.load([raw], table, locators=locators, keep_places=True)
            if line:
                key = (m[1], int(m[2]))
                if key in out:
                    raise ValueError(f"{path}: locus {key} twice")
                out[key] = (m[5], line[0][2])
    return out


def corpus(dl):
    ivtff = Path(dl) / "ivtff"
    zl = loci(ivtff / FILES["ZL3b"], None, "@+")
    others = [loci(ivtff / FILES["IT2a"], None, "@+*=~&/!"),
              loci(ivtff / FILES["GC2a"], t442_load.tables()["GC"], "@+*=~&/!")]
    lines = []
    for key, (text, plain) in zl.items():
        words = zl_words(text)
        if [None if "?" in w[0] else w[0] for w in words] != plain:
            raise ValueError(f"ZL3b {key}: the two loaders differ: {words} {plain}")
        it, gc = (o.get(key, (None, None))[1] for o in others)
        aligned = it is not None and gc is not None and len(it) == len(gc) == len(words)
        clean = [aligned and not w[1] and not w[2] and "?" not in w[0] and it[i] == w[0] == gc[i]
                 for i, w in enumerate(words)]
        lines.append({"key": key, "zl": words, "it": it if aligned else None, "gc": gc if aligned else None,
                      "aligned": aligned, "clean": clean})
    return lines


def twin_lists():
    stored = json.loads((ROOT / "results" / "t1607" / "pairs.json").read_text())["ZL3b"]["pairs"]
    return {g: [(a, b) for a, b, _, _ in stored[g]] for g in PAIRS}


def occurrences(glyph, word):
    if glyph == "ch":
        return [(0, 2)] if word.startswith(("ch", "sh")) else []
    if glyph == "o":
        return [(0, 2)] if word.startswith("qo") else [(0, 1)] if word.startswith("o") else []
    return [m.span() for m in t1600.GLYPH.finditer(word) if m[0] in ("t", "k", "cth", "ckh")]


def touched(occurrence, word):
    start, end = occurrence
    _, spans, qs = word
    return (any(s < end and e > start or s == e and start <= s <= end for s, e in spans)
            or any(q in (start - 1, end) for q in qs))


def fade(word, r, rnd):
    """(word as a reader of faded ink sees it, whether it was altered, whether it got a doubt mark)."""
    read, spans, qs = word
    p = FADE * r
    chars, altered = list(read), []
    if read.startswith("sh") and rnd.random() < p:
        chars[0] = "c"
        altered.append((0, 2))
    for i, c in enumerate(chars):
        if c == "k" and rnd.random() < p:
            chars[i] = "t"
            altered.append((i, i + 1))
    drop = read.startswith("qo") and rnd.random() < p
    if drop:
        chars = chars[1:]
        spans = tuple((max(s - 1, 0), max(e - 1, 0)) for s, e in spans)
        qs = tuple(q - 1 for q in qs if q)
        altered = [(s - 1, e - 1) for s, e in altered] + [(0, 1)]
    if not altered:
        return word, False, False
    marked = rnd.random() < MARK
    if marked:
        spans += tuple(altered)
    return ("".join(chars), spans, qs), True, marked


def planted(lines, seed, arm):
    rnd = random.Random(seed)
    out = []
    for line in lines:
        words, clean = list(line["zl"]), list(line["clean"])
        last = len(words) - 1
        for i in range(1, last):
            words[i], altered, marked = fade(words[i], i / last, rnd)
            if not altered:
                continue
            if arm == "shared":
                clean[i] = clean[i] and not marked
            else:
                w = words[i]
                clean[i] = (line["aligned"] and not w[1] and not w[2] and "?" not in w[0]
                            and line["it"][i] == w[0] == line["gc"][i])
        out.append({**line, "zl": words, "clean": clean})
    return out


def shuffled_places(lines, seed):
    rnd = random.Random(seed)
    out = []
    for line in lines:
        mid = line["zl"][1:-1]
        rnd.shuffle(mid)
        out.append({**line, "zl": [line["zl"][0], *mid, line["zl"][-1]]})
    return out


def shuffled_clean(lines, seed):
    rnd = random.Random(seed)
    out = []
    for line in lines:
        clean = list(line["clean"])
        places = [i for i in range(1, len(clean) - 1) if "?" not in line["zl"][i][0]]
        flags = [clean[i] for i in places]
        rnd.shuffle(flags)
        for i, flag in zip(places, flags):
            clean[i] = flag
        out.append({**line, "clean": clean})
    return out


DRAWN = {}


def draws(n):
    """Line multiplicities of each bootstrap draw."""
    if n not in DRAWN:
        rnd = random.Random(SEED)
        out = []
        for _ in range(BOOTSTRAPS):
            counts = [0] * n
            for i in rnd.choices(range(n), k=n):
                counts[i] += 1
            out.append(counts)
        DRAWN[n] = out
    return DRAWN[n]


def interval(low_values, high_values):
    return sorted(low_values)[LOW], sorted(high_values)[HIGH]


def least_squares(n, x, y, xy, xx):
    return (n * xy - x * y) / (n * xx - x * x)


def third(i, last):
    return min(2, 3 * i // last)


def slope(lines, glyph):
    """Doubt share by third of the pair's glyph occurrences, its slope and the bootstrap interval."""
    columns = [[0] * len(lines) for _ in range(5)]
    cells = [[0, 0] for _ in range(3)]
    for k, line in enumerate(lines):
        last = len(line["zl"]) - 1
        for i in range(1, last):
            word = line["zl"][i]
            t = third(i, last)
            x = MIDPOINTS[t]
            for occurrence in occurrences(glyph, word[0]):
                y = int(touched(occurrence, word))
                cells[t][0] += 1
                cells[t][1] += y
                for column, value in zip(columns, (1, x, y, x * y, x * x)):
                    column[k] += value
    point = least_squares(*(sum(c) for c in columns))
    boot = [least_squares(*(math.sumprod(m, c) for c in columns)) for m in draws(len(lines))]
    low, high = interval(boot, boot)
    return {"cells": cells, "slope": point, "low": low, "high": high}


def d_of(pairs, names, count, total):
    sums = {w: (n, s) for w, n, s in zip(names, count, total) if n}
    return t1600.statistic(pairs, sums)[0]


def ratio(lines, pairs):
    """D on clean words over D on all words, with the bootstrap interval. `lines` are aligned lines."""
    names = sorted({w for p in pairs for w in p})
    ids = {w: i for i, w in enumerate(names)}
    entries = []
    for k, line in enumerate(lines):
        last = len(line["zl"]) - 1
        for i in range(1, last):
            word = ids.get(line["zl"][i][0])
            if word is not None:
                entries.append((k, word, i / last, line["clean"][i]))

    def both(m):
        n_all, s_all = [0] * len(names), [0.0] * len(names)
        n_clean, s_clean = [0] * len(names), [0.0] * len(names)
        for k, word, r, clean in entries:
            w = m[k]
            if w:
                n_all[word] += w
                s_all[word] += w * r
                if clean:
                    n_clean[word] += w
                    s_clean[word] += w * r
        return d_of(pairs, names, n_all, s_all), d_of(pairs, names, n_clean, s_clean)

    d_all, d_clean = both([1] * len(lines))
    low_values, high_values, undefined = [], [], 0
    for m in draws(len(lines)):
        a, c = both(m)
        if a is None or a <= 0 or c is None:
            undefined += 1
            low_values.append(-math.inf)
            high_values.append(math.inf)
        else:
            low_values.append(c / a)
            high_values.append(c / a)
    low, high = interval(low_values, high_values)
    defined = d_all is not None and d_all > 0 and d_clean is not None
    return {"D_all": d_all, "D_clean": d_clean, "ratio": d_clean / d_all if defined else None,
            "low": low if defined and math.isfinite(low) else None,
            "high": high if defined and math.isfinite(high) else None, "undefined_draws": undefined}


def below_one(r):
    return r["high"] is not None and r["high"] < 1


def above_zero(s):
    return s["low"] > 0


def kept(r):
    low, high = r["low"], r["high"]
    return low is not None and high is not None and low <= 1 <= high and (low > 0.5 or high < 0.5)


def status(r, s):
    return "kept" if kept(r) else "faded" if below_one(r) and above_zero(s) else "neither"


def verdict(statuses):
    values = list(statuses.values())
    ungraded = [v for v in values if v in ("undecided", "control-failed")]
    if values.count("kept") >= MIN_GRADED:
        return "supported"
    if values.count("faded") >= MIN_GRADED:
        return "refuted"
    if len(ungraded) >= MIN_GRADED:
        return "control-failed" if "control-failed" in ungraded else "undecided"
    return "mixed"


def clean_counts(lines, pairs):
    sides = [{p[0] for p in pairs}, {p[1] for p in pairs}]
    out = {"all": [0, 0], "clean": [0, 0]}
    for line in lines:
        if not line["aligned"]:
            continue
        for i in range(1, len(line["zl"]) - 1):
            for side, words in enumerate(sides):
                if line["zl"][i][0] in words:
                    out["all"][side] += 1
                    out["clean"][side] += line["clean"][i]
    return out


def dump(out, name, data):
    (out / name).write_text(json.dumps(data, indent=1, sort_keys=True) + "\n", encoding="utf-8")


def markdown(out, name, md):
    (out / name).write_text("\n".join(md).rstrip() + "\n", encoding="utf-8")


def run_counts(dl, out):
    lines, lists = corpus(dl), twin_lists()
    aligned = [l for l in lines if l["aligned"]]
    mid = [c for l in aligned for c in l["clean"][1:-1]]
    data = {"lines": len(lines), "aligned_lines": len(aligned), "aligned_mid_words": len(mid),
            "clean_mid_words": sum(mid), "lines_clean_throughout": sum(all(l["clean"]) for l in aligned),
            "pairs": {}}
    for g in PAIRS:
        c = clean_counts(lines, lists[g])
        data["pairs"][g] = {**c, "powered": min(c["clean"]) >= MIN_CLEAN}
    dump(out, "counts.json", data)
    md = ["# T1626 counts", "", "Token counts only; no position is read.", "",
          f"{data['lines']:,} ZL3b paragraph lines, {data['aligned_lines']:,} aligned in all three readers, "
          f"{data['lines_clean_throughout']:,} of them clean throughout. {data['clean_mid_words']:,} of "
          f"{data['aligned_mid_words']:,} mid-line words on aligned lines are clean.", "",
          f"| Pair | A twins | B twins | Clean A | Clean B | At least {MIN_CLEAN} each |", "|---|---:|---:|---:|---:|---|"]
    md += [f"| {LABEL[g]} | {r['all'][0]:,} | {r['all'][1]:,} | {r['clean'][0]:,} | {r['clean'][1]:,} | "
           f"{'yes' if r['powered'] else 'no'} |" for g, r in data["pairs"].items()]
    markdown(out, "counts.md", md)


def fmt(v, signed=False):
    return "-" if v is None else f"{v:+.4f}" if signed else f"{v:.3f}"


def run_control(dl, out):
    counts = json.loads((out / "counts.json").read_text())
    lines, lists = corpus(dl), twin_lists()
    graded = [g for g in PAIRS if counts["pairs"][g]["powered"]]
    data = {g: {arm: [] for arm in (*ARMS, "sham_slope", "sham_ratio")} for g in graded}
    for k in range(DRAWS):
        for arm in ARMS:
            copy = planted(lines, f"{SEED}:plant:{k}", arm)
            aligned = [l for l in copy if l["aligned"]]
            for g in graded:
                s, r = slope(copy, g), ratio(aligned, lists[g])
                data[g][arm].append({"slope": s, "ratio": r, "pass": above_zero(s) and below_one(r)})
        moved = shuffled_places(lines, f"{SEED}:slope:{k}")
        sham = [l for l in shuffled_clean(lines, f"{SEED}:ratio:{k}") if l["aligned"]]
        for g in graded:
            s, r = slope(moved, g), ratio(sham, lists[g])
            data[g]["sham_slope"].append({"slope": s, "pass": above_zero(s)})
            data[g]["sham_ratio"].append({"ratio": r, "pass": below_one(r)})
        print(f"draw {k + 1} of {DRAWS}", file=sys.stderr, flush=True)
    for g, row in data.items():
        row["passes"] = {arm: sum(d["pass"] for d in row[arm]) for arm in (*ARMS, "sham_slope", "sham_ratio")}
        row["gate"] = (row["passes"]["shared"] >= MIN_POSITIVE
                       and max(row["passes"]["sham_slope"], row["passes"]["sham_ratio"]) <= MAX_NEGATIVE)
    dump(out, "control.json", data)
    md = ["# T1626 control", "", f"Counts are of {DRAWS} draws.", "",
          f"| Pair | Arm | Slope above 0 | Ratio below 1 | Both (bar {MIN_POSITIVE}) | Mean slope | Mean ratio |",
          "|---|---|---:|---:|---:|---:|---:|"]
    for g, row in data.items():
        for arm in ARMS:
            ratios = [d["ratio"]["ratio"] for d in row[arm] if d["ratio"]["ratio"] is not None]
            md.append(f"| {LABEL[g]} | {arm.replace('_only', '-only')} | "
                      f"{sum(above_zero(d['slope']) for d in row[arm])} | "
                      f"{sum(below_one(d['ratio']) for d in row[arm])} | {row['passes'][arm]} | "
                      f"{fmt(sum(d['slope']['slope'] for d in row[arm]) / DRAWS, True)} | "
                      f"{fmt(sum(ratios) / len(ratios) if ratios else None)} |")
    md += ["", f"| Pair | Sham slope above 0 (at most {MAX_NEGATIVE}) | Sham ratio below 1 (at most {MAX_NEGATIVE}) "
           "| Gate (shared arm) |", "|---|---:|---:|---|"]
    md += [f"| {LABEL[g]} | {row['passes']['sham_slope']} | {row['passes']['sham_ratio']} | "
           f"{'passes' if row['gate'] else '**control-failed**'} |" for g, row in data.items()]
    markdown(out, "control.md", md)


def disagreement(lines):
    """By third: ZL ch/sh-initial words that another reader reads with the other one, or differently at all."""
    out = {name: [[0, 0, 0] for _ in range(3)] for name in ("it", "gc")}
    for line in lines:
        if not line["aligned"]:
            continue
        last = len(line["zl"]) - 1
        for i in range(1, last):
            read = line["zl"][i][0]
            if not read.startswith(("ch", "sh")) or "?" in read:
                continue
            opposite = "sh" if read.startswith("ch") else "ch"
            for name in out:
                other = line[name][i]
                cell = out[name][third(i, last)]
                cell[0] += 1
                cell[1] += other is not None and other.startswith(opposite)
                cell[2] += other != read
    return out


def doubt_kinds(lines, glyph):
    """By third: [occurrences, touched by a bracket, touched by '?']."""
    out = [[0, 0, 0] for _ in range(3)]
    for line in lines:
        last = len(line["zl"]) - 1
        for i in range(1, last):
            read, spans, qs = line["zl"][i]
            for occurrence in occurrences(glyph, read):
                cell = out[third(i, last)]
                cell[0] += 1
                cell[1] += touched(occurrence, (read, spans, ()))
                cell[2] += touched(occurrence, (read, (), qs))
    return out


def run_score(dl, out):
    counts = json.loads((out / "counts.json").read_text())
    control = json.loads((out / "control.json").read_text())
    lines, lists = corpus(dl), twin_lists()
    aligned = [l for l in lines if l["aligned"]]
    graded = [g for g in PAIRS if g in control and control[g]["gate"]]
    scored = graded if len(graded) >= MIN_GRADED else []
    statuses, data = {}, {"pairs": {}, "disagreement": disagreement(lines)}
    for g in PAIRS:
        if not counts["pairs"][g]["powered"]:
            statuses[g] = "undecided"
        elif g not in graded:
            statuses[g] = "control-failed"
        elif g not in scored:
            statuses[g] = "not scored"
        else:
            s, r = slope(lines, g), ratio(aligned, lists[g])
            statuses[g] = status(r, s)
            data["pairs"][g] = {"slope": s, "ratio": r, "slope_aligned": slope(aligned, g),
                                "kinds": doubt_kinds(lines, g)}
    data["statuses"], data["verdict"] = statuses, verdict(statuses)
    dump(out, "score.json", data)
    md = ["# T1626 score", "", f"Verdict: **{data['verdict']}**. " +
          ", ".join(f"{LABEL[g]} {v}" for g, v in statuses.items()) + ".", ""]
    if scored:
        md += ["| Pair | D all | D clean | Ratio | 95% interval | Doubt slope | 95% interval | Status |",
               "|---|---:|---:|---:|---|---:|---|---|"]
        for g, row in data["pairs"].items():
            r, s = row["ratio"], row["slope"]
            md.append(f"| {LABEL[g]} | {fmt(r['D_all'], True)} | {fmt(r['D_clean'], True)} | {fmt(r['ratio'])} | "
                      f"{fmt(r['low'])} to {fmt(r['high'])} | {fmt(s['slope'], True)} | "
                      f"{fmt(s['low'], True)} to {fmt(s['high'], True)} | {statuses[g]} |")
        md += ["", "## Doubt share by third (reported)", "",
               "| Pair | Third | Occurrences | Touched | By bracket | By `?` |", "|---|---|---:|---:|---:|---:|"]
        for g, row in data["pairs"].items():
            for name, (n, hit), (_, bracket, q) in zip(("left", "middle", "right"), row["slope"]["cells"], row["kinds"]):
                md.append(f"| {LABEL[g]} | {name} | {n:,} | {hit / n:.2%} | {bracket / n:.2%} | {q / n:.2%} |")
        md += ["", "Slope on aligned lines only: " + ", ".join(
            f"{LABEL[g]} {row['slope_aligned']['slope']:+.4f} ({row['slope_aligned']['low']:+.4f} to "
            f"{row['slope_aligned']['high']:+.4f})" for g, row in data["pairs"].items()) + ".", ""]
    md += ["## ch / sh disagreement by third (reported)", "",
           "Mid-line words on aligned lines that ZL3b reads with an initial `ch` or `sh`.", "",
           "| Reader | Third | Words | Reads the other of ch/sh | Reads differently at all |", "|---|---|---:|---:|---:|"]
    for reader, key in (("IT2a", "it"), ("GC2a", "gc")):
        for name, (n, swap, differ) in zip(("left", "middle", "right"), data["disagreement"][key]):
            md.append(f"| {reader} | {name} | {n:,} | {swap / n:.2%} | {differ / n:.2%} |")
    markdown(out, "score.md", md)


def check():
    t1600.check()
    text = "<%>o.[sh:ch]ol<->qo{ck}y,a?ky.[?:ch]o<!x>.d'y<$>"
    words = zl_words(text)
    assert [w[0] for w in words] == ["o", "shol", "qocky", "a?ky", "?o", "dy"], words
    assert words[1][1] == ((0, 2),) and words[3][2] == (1,) and words[4][1] == ((0, 1),)
    assert [occurrences("ch", "shol"), occurrences("o", "qocky"), occurrences("o", "ol")] == [[(0, 2)], [(0, 2)], [(0, 1)]]
    assert occurrences("t", "okcthy") == [(1, 2), (2, 5)]
    assert touched((0, 2), words[1]) and touched((2, 3), words[3]) and not touched((3, 4), words[3])

    class Always(random.Random):
        def random(self):
            return 0.0

    assert fade(("qokshy", (), ()), 0.5, Always()) == (("otshy", ((1, 2), (0, 1)), ()), True, True)
    assert fade(("shky", ((0, 2),), ()), 0.5, Always())[0] == ("chty", ((0, 2), (0, 2), (2, 3)), ())
    assert fade(("dy", (), ()), 0.5, Always()) == (("dy", (), ()), False, False)
    line = lambda reads, clean: {"zl": [(w, (), ()) for w in reads], "clean": clean, "aligned": True,
                                 "it": list(reads), "gc": list(reads)}
    lines = [line(["x", "shy", "chy", "x"], [False, True, True, False])] * 5
    got = ratio(lines, [("chy", "shy")])
    assert abs(got["D_all"] - 1 / 3) < 1e-9 and got["ratio"] == got["low"] == got["high"] == 1 and kept(got)
    marked = [{**line(["x", "chy", "a", "chy", "x"], [False] * 5),
               "zl": [("x", (), ()), ("chy", (), ()), ("a", (), ()), ("chy", ((0, 2),), ()), ("x", (), ())]}]
    s = slope(marked * 3, "ch")
    assert abs(s["slope"] - 1.5) < 1e-9 and abs(s["low"] - 1.5) < 1e-9 and s["cells"] == [[3, 0], [0, 0], [3, 3]]
    assert [third(1, 3), third(2, 3), third(1, 4)] == [1, 2, 0]
    assert not kept({"low": 0.4, "high": 1.2}) and not kept({"low": 0.7, "high": 0.9})
    assert status({"low": 0.6, "high": 0.9}, {"low": 0.1}) == "faded"
    assert status({"low": 0.6, "high": 0.9}, {"low": -0.1}) == "neither"
    assert verdict({"ch": "kept", "o": "kept", "t": "faded"}) == "supported"
    assert verdict({"ch": "kept", "o": "control-failed", "t": "undecided"}) == "control-failed"
    assert verdict({"ch": "kept", "o": "control-failed", "t": "faded"}) == "mixed"
    plain = line(["x", "shy", "chy", "x"], [False, True, True, False])
    assert planted([plain], "s", "shared")[0]["zl"][0] == ("x", (), ())
    print("check passed")


def main():
    args = sys.argv[1:]
    out = ROOT / "results" / "t1626"
    if "--out" in args:
        i = args.index("--out")
        out = Path(args[i + 1])
        del args[i:i + 2]
    if args == ["check"]:
        return check()
    phase, dl = args
    out.mkdir(parents=True, exist_ok=True)
    {"counts": run_counts, "control": run_control, "score": run_score}[phase](dl, out)


if __name__ == "__main__":
    main()
