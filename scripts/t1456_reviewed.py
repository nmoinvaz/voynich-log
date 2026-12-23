#!/usr/bin/env python3
"""T413c recounted under the reviewed code's conventions; writes values, checks and unstated steps.

Each entry of STEPS is a step the report leaves open. True is the reviewed convention, False the
blind choice of results/t1456/plan.md.
"""
import collections
import csv
import html
import math
import random
import re
import unicodedata
from pathlib import Path

from_dl = Path.home() / "Source/voynich-log/dl"
OUT = Path(__file__).resolve().parent.parent / "results/t1456"
FILES = {"ZL": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
UNIT = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
DRAWS = 5000

STEPS = {
    "at_opens": "a paragraph also opens at an @ locus",
    "empty_skipped": "a line with no kept word takes no place in its paragraph",
    "min_words": "a body line needs 3 or more words",
    "inner_gap": "a <-> counts only between two kept words",
    "tilde_joins": "<~> is deleted and does not split words",
    "whole_word": "a word with ? @nnn; or a capital is dropped whole",
    "min_lines": "a page needs 4 or more body lines",
    "all_words_top20": "the 20 units are ranked over all words of all paragraph lines of the layout",
    "sd_n": "sd divides by n, not n - 1",
    "latin_clean": "Latin words keep accents-stripped letters with w=uu j=i k=c",
    "latin_letters": "Latin units are single letters, ch and sh not joined",
    "plant_word": "planted drift: all e of an inner word turn to i with probability .3 j/(n-1)",
    "rng": "one Random(413) over all rows in table order, pages sorted by name, choice((1,-1))",
}
# the planted text's own Random(4133) goes with plant_word
REVIEWED = dict.fromkeys(STEPS, True)

REPORT = {
    ("latin", "A"): (60, 18.6, .5745, .128, .2372, "f:+2.7 i:+1.6 e:-1.2 d:-1.0"),
    ("latin", "B"): (66, 17.8, .6333, -.113, .1254, "r:-1.8 n:-1.7 h:+1.6 p:+1.4"),
    ("planted", "A"): (60, 48.5, .0022, .128, .2344, "i:+4.3 e:-3.9 f:+2.7 d:-1.0"),
    ("planted", "B"): (66, 79.0, .0002, -.113, .1246, "e:-6.8 i:+4.1 r:-1.8 n:-1.7"),
    ("ZL", "A"): (60, 15.7, .7235, -.047, .5133, "i:-1.5 n:-1.5 sh:+1.5 s:-1.4"),
    ("ZL", "B"): (66, 29.4, .1438, -.031, .5911, "d:-2.6 sh:+2.3 ch:-1.9 n:+1.9"),
    ("IT2a", "A"): (58, 18.2, .5999, -.047, .5297, "n:-1.8 i:-1.6 s:-1.5 t:-1.3"),
    ("IT2a", "B"): (66, 35.6, .0618, -.018, .7347, "d:-3.0 n:+2.3 q:-2.1 ch:-1.9"),
}


def words_of(text, o):
    """Kept words of one locus and, per word, whether a <-> sits between it and the word before."""
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".GAP.")
    if not o["tilde_joins"]:
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1", text).replace(",", ".")
    if not o["whole_word"]:
        text = re.sub(r"@\d+;", "", text)
    words, gaps, pending = [], [], False
    for token in text.split("."):
        if token == "GAP":
            pending = True
            continue
        if not o["whole_word"]:
            token = re.sub(r"[^a-z]", "", token.lower())
        if re.fullmatch(r"[a-z]+", token):
            gaps.append(pending and bool(words))
            words.append(tuple(UNIT.findall(token)))
            pending = False
    return words, gaps


def load(path, o):
    lang, out = {}, []
    for raw in path.read_text(encoding="utf-8").splitlines():
        header = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if header:
            lang[header[1]] = header[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m or m[1] not in lang:
            continue
        words, gaps = words_of(m[4], o)
        if not words and o["empty_skipped"]:
            continue
        drawing = any(gaps) if o["inner_gap"] else "<->" in m[4]
        start = "<%>" in m[4] or (o["at_opens"] and m[3] == "@")
        out.append((lang[m[1]], m[1], words, drawing, start, "<$>" in m[4]))
    return out


def body(lines, o):
    paragraphs, current = [], []
    for line in lines:
        if current and (line[4] or current[-1][1] != line[1]):
            paragraphs.append(current)
            current = []
        current.append(line)
        if line[5]:
            paragraphs.append(current)
            current = []
    if current:
        paragraphs.append(current)
    pages = collections.defaultdict(list)
    for paragraph in paragraphs:
        for i, line in enumerate(paragraph):
            long_enough = len(line[2]) >= 3 or not o["min_words"]
            if 2 <= i <= len(paragraph) - 2 and not line[3] and long_enough:
                pages[line[1]].append(line[2])
    need = 4 if o["min_lines"] else 2
    return {page: ls for page, ls in pages.items() if len(ls) >= need}


def latin_words(o):
    xml = (from_dl / "bible/Latin.xml").read_text(encoding="utf-8")
    if not o["latin_clean"]:
        for seg in re.findall(r"<seg [^>]*>(.*?)</seg>", xml, re.S):
            yield from re.findall(r"[a-z]+", seg.lower())
        return
    fold = {"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", xml, re.S):
        for word in re.findall(r"[^\W\d_]+", html.unescape(seg).lower()):
            word = "".join(c for c in unicodedata.normalize("NFD", word)
                           if unicodedata.category(c) != "Mn")
            word = "".join(fold.get(c, c) for c in word.lower())
            word = "".join(c for c in word if c.isalpha())
            word = word.replace("w", "uu").replace("j", "i").replace("k", "c")
            if word:
                yield word


def pour(lines, o):
    source = latin_words(o)
    split = tuple if o["latin_letters"] else lambda w: tuple(UNIT.findall(w))
    return [(lg, pg, [split(next(source)) for _ in ws], gap, st, en)
            for lg, pg, ws, gap, st, en in lines]


def plant(lines, o):
    rng = random.Random(4133 if o["plant_word"] else 1456)
    pages = body(lines, o)
    keys = {page: {tuple(line) for line in ls} for page, ls in pages.items()}
    seen, out = collections.Counter(), []
    for lg, pg, ws, gap, st, en in lines:
        if pg in keys and tuple(ws) in keys[pg]:
            depth = seen[pg] / max(len(pages[pg]) - 1, 1)
            seen[pg] += 1
            new = []
            for j, w in enumerate(ws):
                if 0 < j < len(ws) - 1:
                    if o["plant_word"]:
                        if rng.random() < .3 * depth:
                            w = tuple("i" if c == "e" else c for c in w)
                    else:
                        w = tuple("i" if c == "e" and rng.random() < .25 * depth else c for c in w)
                new.append(w)
            ws = new
        out.append((lg, pg, ws, gap, st, en))
    return out


def t_values(diffs, signs, o):
    n, total, ts = len(diffs), 0.0, []
    for g in range(len(diffs[0])):
        x = [d[g] * k for d, k in zip(diffs, signs)]
        mean = sum(x) / n
        if o["sd_n"]:
            var = sum(v * v for v in x) / n - mean * mean
        else:
            var = (sum(v * v for v in x) - n * mean * mean) / (n - 1)
        t = mean / ((math.sqrt(max(var, 0)) or 1e-12) / math.sqrt(n))
        ts.append(t)
        total += t * t
    return total, ts


def analyze(lines, layout, o, rng, draws):
    mine = [line for line in lines if line[0] == layout]
    pages = body(mine, o)
    if o["all_words_top20"]:
        pool = (u for line in mine for w in line[2] for u in w)
    else:
        pool = (u for ls in pages.values() for line in ls for w in line[1:-1] for u in w)
    glyphs = [g for g, _ in collections.Counter(pool).most_common(20)]
    diffs, lengths = [], []
    for _, ls in sorted(pages.items()):
        h = len(ls) // 2
        sides = []
        for part in (ls[:h], ls[len(ls) - h:]):
            words = [w for line in part for w in line[1:-1]]
            count = collections.Counter(u for w in words for u in w)
            size = sum(count.values()) or 1
            mean_len = sum(map(len, words)) / len(words) if words else 0
            sides.append(([count[g] / size for g in glyphs], mean_len))
        diffs.append([b - a for a, b in zip(sides[0][0], sides[1][0])])
        lengths.append(sides[1][1] - sides[0][1])
    n = len(diffs)
    s_obs, ts = t_values(diffs, [1] * n, o)
    length = sum(lengths) / n
    hits = hits_len = 0
    for _ in range(draws):
        signs = [rng.choice((1, -1)) for _ in diffs]
        hits += t_values(diffs, signs, o)[0] >= s_obs
        hits_len += abs(sum(x * k for x, k in zip(lengths, signs)) / n) >= abs(length)
    columns = dict(zip(glyphs, zip(*diffs)))
    return {
        "pages": n,
        "S": s_obs,
        "p": (hits + 1) / (draws + 1),
        "hits": hits,
        "length": length,
        "p_length": (hits_len + 1) / (draws + 1),
        "hits_length": hits_len,
        "top4": sorted(zip(glyphs, ts), key=lambda x: -abs(x[1]))[:4],
        "units": len(glyphs),
        "share": {g: 100 * sum(c) / n for g, c in columns.items()},
    }


def run(o, draws=DRAWS):
    voynich = {name: load(from_dl / "ivtff" / f, o) for name, f in FILES.items()}
    latin = pour(voynich["ZL"], o)
    texts = {"latin": latin, "planted": plant(latin, o), **voynich}
    shared = random.Random(413 if o["rng"] else 1456)
    out = {}
    for name, lines in texts.items():
        for layout in "AB":
            rng = shared if o["rng"] else random.Random(1456)
            out[name, layout] = analyze(lines, layout, o, rng, draws)
    return out


def top4_text(r):
    return " ".join(f"{g}:{t:+.1f}" for g, t in r["top4"])


def p_tolerance(target, hits, draws=DRAWS):
    p = (hits + 1) / (draws + 1)
    edge = {0.0, 1.0, round(1 / (draws + 1), 4)}
    if round(p, 4) in edge or target in edge:
        target_hits = round(target * (draws + 1)) - 1
        p = (target_hits + hits + 1) / (2 * draws + 2)
    return 4 * math.sqrt(2 * p * (1 - p) / draws) + .00005


def checks(values):
    rows = []

    def add(name, target, got, tolerance, passed):
        rows.append((name, target, got, tolerance, "pass" if passed else "FAIL"))

    for key, (pages, s, p, length, p_length, top4) in REPORT.items():
        line = 7 + list(REPORT).index(key)
        r, label = values[key], f"results/t413c/t413c.md:{line} {key[0]} {key[1]}"
        add(f"{label} pages", pages, r["pages"], "exact", r["pages"] == pages)
        add(f"{label} S", f"{s:.1f}", f"{r['S']:.1f}", "1 decimal", f"{r['S']:.1f}" == f"{s:.1f}")
        add(f"{label} length", f"{length:+.3f}", f"{r['length']:+.3f}", "3 decimals",
            f"{r['length']:+.3f}" == f"{length:+.3f}")
        for field, target, hits in (("p", p, "hits"), ("p_length", p_length, "hits_length")):
            tolerance = p_tolerance(target, r[hits])
            add(f"{label} {field}", f"{target:.4f}", f"{r[field]:.4f}", f"{tolerance:.4f}",
                abs(r[field] - target) <= tolerance)
        add(f"{label} top4", top4, top4_text(r), "same glyphs, t at 1 decimal",
            top4_text(r) == top4)

    for name, layout, target, digits in (
        ("ZL", "A", .72, 2), ("IT2a", "A", .60, 2), ("ZL", "B", .14, 2), ("IT2a", "B", .062, 3),
        ("planted", "A", .002, 3), ("planted", "B", .0002, 4),
    ):
        got, half = values[name, layout]["p"], 0.5 * 10 ** -digits
        add(f"findings.csv:440 F439 {name} {layout} p", f"{target:.{digits}f}", f"{got:.4f}", f"{half:.{digits + 1}f}",
            abs(got - target) <= half)
    for key, r in values.items():
        add(f"findings.csv:440 F439 glyph shares {key[0]} {key[1]}", 20, r["units"], "exact", r["units"] == 20)
    for layout in "AB":
        shift = values["planted", layout]["share"]["i"] - values["latin", layout]["share"]["i"]
        add(f"findings.csv:440 F439 planted drift {layout} (i share, points)", "1.6", f"{shift:.2f}", "1 decimal",
            f"{shift:.1f}" == "1.6")
    for layout in "AB":
        latin, planted = values["latin", layout]["p"], values["planted", layout]["p"]
        add(f"results/t413c/t413c.md:16 control Latin {layout}", "p > .05", f"{latin:.4f}", "outcome", latin > .05)
        add(f"results/t413c/t413c.md:16 control planted {layout}", "p <= .01", f"{planted:.4f}", "outcome", planted <= .01)
        a, b = values["ZL", layout]["p"], values["IT2a", layout]["p"]
        call = ("consistent drift" if a <= .01 and b <= .01
                else "no consistent drift" if a > .05 and b > .05 else "undecided")
        add(f"results/t413c/t413c.md:{17 + (layout == 'B')} call {layout}", "no consistent drift", call, "exact", call == "no consistent drift")
    return rows


def effects(values):
    keys = [(name, layout) for name in ("latin", "planted", "ZL", "IT2a") for layout in "AB"]

    def brief(v):
        return "; ".join(f"{n} {a} {v[n, a]['pages']}/{v[n, a]['S']:.1f}" for n, a in keys)

    rows = []
    for i, (step, text) in enumerate(STEPS.items(), 1):
        o = {**REVIEWED, step: False}
        other = run(o, draws=DRAWS if step == "rng" else 0)
        changed = [k for k in keys if (other[k]["pages"], f"{other[k]['S']:.1f}")
                   != (values[k]["pages"], f"{values[k]['S']:.1f}")]
        if step == "rng":
            effect = "p with the blind seed: " + "; ".join(
                f"{n} {a} {other[n, a]['p']:.4f}" for n, a in keys)
        elif changed:
            effect = f"blind choice changes {len(changed)} of 8 rows (pages/S): {brief(other)}"
        else:
            effect = "none on pages or S"
        rows.append((i, step, text, effect))
    return rows


def drift_readings(values):
    """Sizes of the planted drift, in points of i share, under every reading tried."""
    o = REVIEWED
    latin = pour(load(from_dl / "ivtff" / FILES["ZL"], o), o)
    planted = plant(latin, o)

    def share(units, c):
        return 100 * units.count(c) / len(units)

    rows = []
    for layout in "AB":
        shift = values["planted", layout]["share"]["i"] - values["latin", layout]["share"]["i"]
        rows.append(("bottom - top, planted less unplanted", layout, f"{shift:.2f}"))
        both = []
        for lines in (latin, planted):
            mine = [line for line in lines if line[0] == layout]
            pages = body(mine, o).values()
            halved = []
            for ls in pages:
                h = len(ls) // 2
                halved.append(sum(share([u for line in part for w in line[1:-1] for u in w], "i")
                                  for part in (ls[:h], ls[-h:])) / 2)
            body_lines = [line for ls in pages for line in ls]
            both.append((
                sum(halved) / len(halved),
                share([u for line in body_lines for w in line[1:-1] for u in w], "i"),
                share([u for line in body_lines for w in line for u in w], "i"),
                share([u for line in mine for w in line[2] for u in w], "i"),
            ))
        labels = ("rise, mean over page halves", "rise, pooled inner words of body lines",
                  "rise, pooled words of body lines", "rise, pooled words of all lines")
        rows += [(label, layout, f"{b - a:.2f}") for label, a, b in zip(labels, *both)]
    return rows


def write_csv(name, header, rows):
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    values = run(REVIEWED)
    with open(OUT / "values.tsv", "w", encoding="utf-8") as f:
        f.write("text\tlayout\tpages\tS\tp\tlength\tp_length\ttop4\ti_share\te_share\n")
        for (name, layout), r in values.items():
            f.write(f"{name}\t{layout}\t{r['pages']}\t{r['S']:.1f}\t{r['p']:.4f}\t"
                    f"{r['length']:+.3f}\t{r['p_length']:.4f}\t{top4_text(r)}\t"
                    f"{r['share'].get('i', 0):+.2f}\t{r['share'].get('e', 0):+.2f}\n")
    rows = checks(values)
    write_csv("checks.csv", ["name", "T413", "recount", "tolerance", "pass"], rows)
    write_csv("unstated.csv", ["n", "step", "reviewed_convention", "effect"], effects(values))
    write_csv("drift.csv", ["reading", "layout", "i_share_points"], drift_readings(values))
    failed = [r for r in rows if r[4] == "FAIL"]
    print(f"{len(rows)} checks, {len(failed)} failed")
    for r in failed:
        print(*r, sep=" | ")


if __name__ == "__main__":
    main()
