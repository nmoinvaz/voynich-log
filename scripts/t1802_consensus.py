"""Three-reading consensus of ZL3b, IT2a and GC2a; rules in results/t1802/plan.md.

control OUT_CSV --dl DL [--mutate]   toy lines, plants on ZL lines and the identical-copy control
build OUT_DIR --dl DL                consensus.tsv, counts.csv and checks.csv
"""
import argparse
import json
import re
import sys
from collections import Counter
from itertools import accumulate
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t442_ivtff as iv

ROOT = Path(__file__).resolve().parents[1]
NAMES = ("ZL", "IT", "GC")
FILES = ("ZL3b-n.txt", "IT2a-n.txt", "GC2a-n.txt")
GLYPH = re.compile(r"@\d{3};|cth|ckh|cph|cfh|ch|sh|.")
FIELDS = ("locus", "type", "section", "language", "word", "consensus", "flag", "ZL", "IT", "GC",
          "mask", "space", "support", "inner")
MAJORITY = 2


def glyphs(word):
    return tuple(GLYPH.findall(word))


def load(dl):
    table = json.loads((ROOT / "results/t442/t442b_tables.json").read_text())["GC"]
    readings, info = {}, []
    for name, file in zip(NAMES, FILES):
        meta, loci = iv.read(dl / "ivtff" / file)
        lines, seen = {}, set()
        for loc in loci:
            if loc["ltype"][0] not in "PL":
                continue
            key = loc["page"], loc["num"]
            if key in seen:
                raise ValueError(f"duplicate locus {key}")
            seen.add(key)
            words = [iv.eva_word(t, table) if name == "GC" else "".join(t) for t in loc["toks"]]
            if any(c in w for w in words for c in ".+\t"):
                raise ValueError(f"reserved character at {key}")
            if words:
                head = meta.get(loc["page"], {})
                lines[key] = (words, loc["seps"],
                              (loc["ltype"], head.get("I", "none"), head.get("L", "none")))
        readings[name] = lines
        info.append(lines)
    keys = {}
    for lines in info:
        for key, value in lines.items():
            keys.setdefault(key, value[2])
    order = sorted(keys, key=lambda k: (page_order(k[0]), k[1]))
    return readings, [(k, keys[k]) for k in order]


def page_order(page):
    n, side, part = re.fullmatch(r"f(\d+)([rv])(\d?)", page).groups()
    return int(n), side, part


def align(a, b):
    """Pairs (i, j) of a unit-cost alignment; None marks a glyph against nothing."""
    d = [[0] * (len(b) + 1) for _ in range(len(a) + 1)]
    for i in range(len(a) + 1):
        for j in range(len(b) + 1):
            if not i or not j:
                d[i][j] = i + j
            else:
                d[i][j] = min(d[i-1][j-1] + (a[i-1] != b[j-1]), d[i-1][j] + 1, d[i][j-1] + 1)
    i, j, out = len(a), len(b), []
    while i or j:
        if i and j and d[i][j] == d[i-1][j-1] + (a[i-1] != b[j-1]):
            i, j = i - 1, j - 1
            out.append((i, j))
        elif i and d[i][j] == d[i-1][j] + 1:
            i -= 1
            out.append((i, None))
        else:
            j -= 1
            out.append((None, j))
    return out[::-1]


def columns(streams):
    """reading -> column number of each of its glyphs, and the column count."""
    pivot = next(n for n in NAMES if n in streams)
    base = streams[pivot]
    gaps, matched = {}, {}
    for name, stream in streams.items():
        if name == pivot:
            continue
        inserted = [[] for _ in range(len(base) + 1)]
        match, at = {}, 0
        for i, j in align(base, stream):
            if i is None:
                inserted[at].append(j)
            else:
                at = i + 1
                if j is not None:
                    match[i] = j
        gaps[name], matched[name] = inserted, match
    cols = {name: [None] * len(s) for name, s in streams.items()}
    at = 0
    for i in range(len(base) + 1):
        for name, inserted in gaps.items():
            for k, j in enumerate(inserted[i]):
                cols[name][j] = at + k
        at += max((len(g[i]) for g in gaps.values()), default=0)
        if i < len(base):
            cols[pivot][i] = at
            for name, match in matched.items():
                if i in match:
                    cols[name][match[i]] = at
            at += 1
    return cols, at


def choose(spelled):
    """Consensus glyphs among the present readings' glyph tuples, and whether two gave them."""
    counts = Counter(spelled.values())
    for name in NAMES:
        if name in spelled and counts[spelled[name]] >= MAJORITY:
            return spelled[name], True
    for name in NAMES:
        if spelled.get(name):
            return spelled[name], False
    return (), False


def mask(word, spelled):
    hits = [0] * len(word)
    for other in spelled.values():
        for i, j in align(word, other):
            if i is not None and j is not None and word[i] == other[j]:
                hits[i] += 1
    return "".join(map(str, hits))


def space(support, comma):
    return "doubtful" if comma else "all" if support == 3 else "some"


def row(spelled, written, after, support, inner):
    word, agreed = choose(spelled)
    return dict(consensus="".join(word), flag="" if agreed else "noagree",
                **{n: written.get(n, "-") for n in NAMES}, mask=mask(word, spelled),
                space=after, support=support, inner=";".join(inner),
                spelled=spelled)


def by_index(line):
    n = len(next(iter(line.values()))[0])
    rows = []
    for i in range(n):
        spelled = {name: glyphs(words[i]) for name, (words, _) in line.items()}
        written = {name: words[i] for name, (words, _) in line.items()}
        last = i == n - 1
        comma = not last and any(seps[i+1] == "," for _, seps in line.values())
        rows.append(row(spelled, written, "end" if last else space(len(line), comma),
                        "" if last else len(line), []))
    return rows


def by_span(line):
    tokens = {name: [glyphs(w) for w in words] for name, (words, _) in line.items()}
    streams = {name: tuple(g for t in words for g in t) for name, words in tokens.items()}
    cols, width = columns(streams)
    breaks = []
    for rank, name in enumerate(NAMES):
        if name in line:
            seps = line[name][1]
            for i, k in enumerate(list(accumulate(map(len, tokens[name])))[:-1]):
                breaks.append((cols[name][k], rank, cols[name][k-1] + 1, name, seps[i+1] == ","))
    points = []
    for high, _, low, name, comma in sorted(breaks):
        if not points or points[-1][0] < low:
            points.append((high, {}))
        points[-1][1][name] = comma
    need = min(MAJORITY, len(line))
    cuts = [(p, who) for p, who in points if len(who) >= need]
    inside = [(p, who) for p, who in points if len(who) < need]
    edges = [0, *(p for p, _ in cuts), width]
    rows = []
    for k, (a, b) in enumerate(zip(edges, edges[1:])):
        spelled, written, inner = {}, {}, []
        here = [(p, who) for p, who in inside if a < p < b]
        for name in line:
            own = [(c, g) for c, g in zip(cols[name], streams[name]) if a <= c < b]
            spelled[name] = tuple(g for _, g in own)
            text, previous = "", 0
            for p, who in here:
                if name in who:
                    upto = sum(c < p for c, _ in own)
                    text += "".join(spelled[name][previous:upto]) + "."
                    previous = upto
            text += "".join(spelled[name][previous:])
            runs = (k < len(cuts) and name not in cuts[k][1]
                    and any(c < b for c in cols[name]) and any(c >= b for c in cols[name]))
            written[name] = text + "+" * runs
        for p, who in here:
            for name, comma in who.items():
                offset = sum(a <= c < p for c in cols[name])
                inner.append(f"{offset}:{name}:{space(len(who), comma)}")
        if k < len(cuts):
            who = cuts[k][1]
            rows.append(row(spelled, written, space(len(who), any(who.values())), len(who), inner))
        else:
            rows.append(row(spelled, written, "end", "", inner))
    return rows


def consensus(line):
    """line: reading -> (words, separators) for the readings present at one locus."""
    if len({len(words) for words, _ in line.values()}) == 1:
        return "index", by_index(line)
    return "span", by_span(line)


def recover(rows, name):
    words, current = [], ""
    for r in rows:
        text = r[name]
        if text == "-":
            continue
        runs = text.endswith("+")
        parts = text.rstrip("+").split(".")
        current += parts[0]
        for part in parts[1:]:
            if current:
                words.append(current)
            current = part
        if not runs:
            if current:
                words.append(current)
            current = ""
    return words + [current] * bool(current)


def checked(line):
    kind, rows = consensus(line)
    for name, (words, _) in line.items():
        if recover(rows, name) != words:
            raise ValueError("a reading cannot be recovered from the rows")
    return kind, rows


def spelling_differs(r):
    return len(r["spelled"]) < 3 or len(set(r["spelled"].values())) > 1


def toys():
    def line(*texts):
        out = {}
        for name, text in zip(NAMES, texts):
            if text is not None:
                parts = re.split(r"([.,])", text)
                out[name] = parts[::2], ["", *parts[1::2]]
        return out

    cases = [
        ("substitution", ("kal.dor", "kal.dor", "kal.dur"), "kal dor", "all end", ["", ""]),
        ("one splits", ("kaldor.m", "kaldor.m", "kal.dor.m"), "kaldor m", "all end", ["3:GC:some", ""]),
        ("two split", ("kaldor.m", "kal.dor.m", "kal.dor.m"), "kal dor m", "some all end", ["", "", ""]),
        ("one merges", ("kal.dor.m", "kal.dor.m", "kaldor.m"), "kal dor m", "some all end", ["", "", ""]),
        ("comma", ("kal,dor", "kal.dor", "kal.dor"), "kal dor", "doubtful end", ["", ""]),
        ("insertion", ("kal.dor", "kal.dor", "kal.do.yr"), "kal dor", "all end", ["", "2:GC:some"]),
        ("missing", ("kal.dor", "kal.dor", None), "kal dor", "some end", ["", ""]),
        ("compound", ("chal.m", "chal.m", "c.hal.m"), "chal m", "all end", ["1:GC:some", ""]),
        ("unreadable", ("ka?.dor", "kal.dor", "kal.dor"), "kal dor", "all end", ["", ""]),
        ("shifted", ("kal.dom.r", "kal.do.mr", "kal.dom.r"), "kal dom r", "all all end", ["", "", ""]),
    ]
    for label, texts, words, spaces, inner in cases:
        try:
            _, rows = checked(line(*texts))
            good = ([r["consensus"] for r in rows] == words.split()
                    and [r["space"] for r in rows] == spaces.split()
                    and [r["inner"] for r in rows] == inner)
        except ValueError:
            good = False
        yield "toy " + label, 1, int(good)


def plant(words, kind, rng):
    """One change to a word list as (words, position), or None where it cannot be made."""
    parts = [glyphs(w) for w in words]
    if kind == "substitution":
        i = rng.randrange(len(words))
        g = list(parts[i])
        g[rng.randrange(len(g))] = "Z"
        return [*words[:i], "".join(g), *words[i+1:]], i
    if kind == "added break":
        able = [i for i, g in enumerate(parts) if len(g) > 1]
        if not able:
            return None
        i = rng.choice(able)
        k = rng.randrange(1, len(parts[i]))
        return [*words[:i], "".join(parts[i][:k]), "".join(parts[i][k:]), *words[i+1:]], i
    able = [i for i in range(len(words) - 1)
            if glyphs(words[i] + words[i+1]) == parts[i] + parts[i+1]]
    if not able:
        return None
    i = rng.choice(able)
    return [*words[:i], words[i] + words[i+1], *words[i+2:]], i


def changed(words, seps, new, kind, i):
    seps = list(seps)
    if kind == "added break":
        seps.insert(i + 1, ".")
    elif kind == "removed break":
        del seps[i + 1]
    return new, seps


def plants(zl):
    rng = Random(1802)
    keys = [k for k in sorted(zl) if len(zl[k][0]) > 1]
    for copies in (1, 2):
        for kind in ("substitution", "added break", "removed break"):
            done = good = 0
            order = rng.sample(keys, len(keys))
            for key in order:
                words, seps, _ = zl[key]
                made = plant(words, kind, rng)
                if made is None:
                    continue
                new = changed(words, seps, made[0], kind, made[1])
                who = rng.sample(NAMES, copies)
                line = {n: new if n in who else (words, seps) for n in NAMES}
                try:
                    _, rows = checked(line)
                    ok = [r["consensus"] for r in rows] == (words if copies == 1 else made[0])
                    if copies == 1 and kind == "added break":
                        ok = ok and sum(bool(r["inner"]) for r in rows) == 1
                except ValueError:
                    ok = False
                done, good = done + 1, good + ok
                if done == 200:
                    break
            yield f"plant {kind} in {copies}", done, good


def identical(zl):
    good = 0
    for words, seps, _ in zl.values():
        _, rows = checked({n: (words, seps) for n in NAMES})
        good += ([r["consensus"] for r in rows] == words
                 and all(not r["inner"] and not r["flag"] and not spelling_differs(r)
                         and set(r["mask"]) <= {"3"} for r in rows))
    yield "identical copies", len(zl), good


def control(args):
    global MAJORITY
    if args.mutate:
        MAJORITY = 3
    zl = load(args.dl)[0]["ZL"]
    results = [*toys(), *plants(zl), *identical(zl)]
    text = "control,cases,passed\n" + "".join(f"{a},{b},{c}\n" for a, b, c in results)
    print(text, end="")
    ok = all(n == good and n for _, n, good in results)
    if not args.mutate:
        args.out.write_text(text)
    print("controls passed" if ok else "control-failed")
    return 0 if ok else 1


def spans(words):
    ends = list(accumulate((len(glyphs(w)) for w in words), initial=0))
    return list(zip(ends, ends[1:]))


def build(args):
    readings, keys = load(args.dl)
    args.out.mkdir(parents=True, exist_ok=True)
    output = ["\t".join(FIELDS)]
    counts, checks = {}, Counter()
    for key, (ltype, section, language) in keys:
        line = {n: readings[n][key][:2] for n in NAMES if key in readings[n]}
        kind, rows = checked(line)
        for i, r in enumerate(rows):
            values = dict(r, locus=f"{key[0]}.{key[1]}", type=ltype, section=section,
                          language=language, word=i)
            output.append("\t".join(str(values[f]) for f in FIELDS))
        for group in ((section, language), ("all", language), ("all", "all")):
            c = counts.setdefault(group, Counter())
            c["loci"] += 1
            c[kind + "_loci"] += 1
            c["loci_" + str(len(line)) + "_readings"] += 1
            for r in rows:
                inner = r["inner"].split(";") if r["inner"] else []
                differs = spelling_differs(r)
                c["words"] += 1
                c["words_spelling_differs"] += differs
                c["words_any_disagreement"] += bool(differs or inner or r["space"] in ("some", "doubtful"))
                c["words_noagree"] += bool(r["flag"])
                c["space_" + r["space"]] += 1
                for item in inner:
                    c["inner_" + item.rsplit(":", 1)[1]] += 1
        # Both checks read the readings back from the rows.
        back = {n: recover(rows, n) for n in line}
        if len(line) == 3 and back["ZL"] == back["IT"] == back["GC"]:
            checks["c1_loci"] += 1
            checks["c1_equal"] += [r["consensus"] for r in rows] == back["ZL"]
        if "ZL" in back and "IT" in back:
            a, b = back["ZL"], back["IT"]
            if len(a) == len(b) and [g for w in a for g in glyphs(w)] == [g for w in b for g in glyphs(w)]:
                same = sum(x == y for x, y in zip(spans(a), spans(b)))
                for label, use in (("c2", True), ("c2_az", all(re.fullmatch("[a-z]+", w) for w in a + b))):
                    if use:
                        checks[label + "_loci"] += 1
                        checks[label + "_slots"] += len(a)
                        checks[label + "_equal"] += same
    (args.out / "consensus.tsv").write_text("\n".join(output) + "\n")
    names = ("loci", "index_loci", "span_loci", "loci_3_readings", "loci_2_readings", "loci_1_readings",
             "words", "words_spelling_differs", "words_any_disagreement", "words_noagree", "space_all",
             "space_some", "space_doubtful", "space_end", "inner_some", "inner_doubtful")
    table = [",".join(("section", "language", *names))]
    for group in sorted(counts):
        table.append(",".join((*group, *(str(counts[group][n]) for n in names))))
    (args.out / "counts.csv").write_text("\n".join(table) + "\n")
    (args.out / "checks.csv").write_text(
        "count,value\n" + "".join(f"{k},{checks[k]}\n" for k in sorted(checks)))
    return 0


def main():
    p = argparse.ArgumentParser()
    p.add_argument("mode", choices=("control", "build"))
    p.add_argument("out", type=Path)
    p.add_argument("--dl", type=Path, required=True)
    p.add_argument("--mutate", action="store_true")
    args = p.parse_args()
    return control(args) if args.mode == "control" else build(args)


if __name__ == "__main__":
    sys.exit(main())
