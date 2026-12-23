"""T1592: T378 recounted with the reviewed code's convention for each step the reports left open, then compared.

Own implementation; imports no repository code.
Usage: t1592_recount.py REPO DL OUTDIR
"""

import csv
import html
import math
import random
import re
import statistics
import sys
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

VGLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")
TEXTS = ("latin", "planted", "A+B", "A", "B")
NAMES = {"Latin in the Voynich's lines": "latin", "Latin, u written V at random": "planted",
         "Voynich A+B": "A+B", "Voynich A": "A", "Voynich B": "B"}
SEEDS = 20

# step -> (the reviewed code's way, the plan's way)
STEPS = {
    "ab_pages": ("only lines on pages with language A or B enter every text, Latin included",
                 "Latin poured over all paragraph lines"),
    "page_names": ("page names must be f<number>, so fRos is left out", "every f page"),
    "tilde": ("<~> is deleted, joining the words", "<~> breaks words"),
    "strict_words": ("a word with anything but a-z is dropped", "apostrophes deleted and capitals lowercased"),
    "gap_neighbors": ("no neighbor is counted across a <-> drawing gap", "<-> is an ordinary word break"),
    "round_bins": ("frequency bin is the two rounded log2 counts", "floor of log2"),
    "latin_letters": ("Latin words lose accents, w->uu, j->i, k->c (all Bible words)",
                      "a-z runs as written (first 60,000 words)"),
}
ALL = dict.fromkeys(STEPS, True)


def cosine(a, b):
    if not a or not b:
        return 0.0
    dot = sum(n * b.get(k, 0) for k, n in a.items())
    return dot / (math.sqrt(sum(n * n for n in a.values())) * math.sqrt(sum(n * n for n in b.values())))


def voynich_lines(path, on):
    """(page, language, words, gap-before flags) per paragraph line."""
    page_re = r"<(f\d+[rv]\d?)>\s" if on["page_names"] else r"<(f\w+)>"
    locus_re = (r"<(f\d+[rv]\d?)\.\d+,[@+*=~&]?P\w?>\s*(.*)" if on["page_names"]
                else r"<(f\w+)\.\d+\w*,.P\w?[^>]*>\s*(.*)")
    lines, lang = [], {}
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        head = re.match(page_re, raw)
        if head:
            got = re.search(r"\$L=([AB])", raw)
            lang[head[1]] = got[1] if got else None
            continue
        locus = re.match(locus_re, raw)
        if not locus:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", locus[2]).replace("<->", ".|.")
        if not on["tilde"]:
            text = text.replace("<~>", ".")
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        if not on["strict_words"]:
            text = re.sub(r"\s+", ".", text.replace("'", "").lower())
        words, gaps, gap = [], [], False
        for w in text.split("."):
            if w == "|":
                gap = on["gap_neighbors"]
            elif re.fullmatch("[a-z]+", w):
                gaps.append(gap and bool(words))
                words.append(w)
                gap = False
        language = lang.get(locus[1])
        if words and (language or not on["ab_pages"]):
            lines.append((locus[1], language, words, gaps))
    return lines


def mapped(word):
    word = "".join(c for c in unicodedata.normalize("NFD", word) if unicodedata.category(c) != "Mn")
    table = {"æ": "ae", "œ": "oe", "ð": "d", "þ": "th", "ł": "l", "ß": "ss", "ø": "o"}
    word = "".join(table.get(c, c) for c in word.lower())
    return "".join(c for c in word if c.isalpha()).replace("w", "uu").replace("j", "i").replace("k", "c")


def latin_words(path, on):
    raw = Path(path).read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"""<seg id=['"]b\.\w+\.\d+\.\d+['"][^>]*>(.*?)</seg>""", raw, flags=re.S):
        text = html.unescape(seg).lower()
        words += re.findall(r"[^\W\d_]+" if on["latin_letters"] else "[a-z]+", text)
    if on["latin_letters"]:
        return [w for w in map(mapped, words) if w]
    return words[:60000]


def pour(lines, words):
    out, at = [], 0
    for page, language, line, gaps in lines:
        out.append((page, language, words[at:at + len(line)], gaps))
        at += len(line)
    assert at <= len(words)
    return out


def plant(lines, seed):
    rng = random.Random(seed)
    return [(page, language,
             [tuple("V" if c == "u" and rng.random() < .5 else c for c in w) for w in line], gaps)
            for page, language, line, gaps in lines]


def analyze(lines, split, on):
    count, vec = Counter(), defaultdict(lambda: (Counter(), Counter(), Counter()))
    for page, _, raw, gaps in lines:
        words = [tuple(split(w)) for w in raw]
        for i, w in enumerate(words):
            count[w] += 1
            if i and not gaps[i]:
                vec[w][0][words[i - 1]] += 1
            if i + 1 < len(words) and not gaps[i + 1]:
                vec[w][1][words[i + 1]] += 1
            vec[w][2][page] += 1

    groups = defaultdict(list)
    for w, n in count.items():
        if n >= 5:
            for i in range(len(w)):
                groups[w[:i], w[i + 1:]].append((w[i], w))

    level = round if on["round_bins"] else math.floor
    pairs = []
    for (before, after), members in groups.items():
        where = 0 if not before else 2 if not after else 1
        for x, (ga, a) in enumerate(members):
            for gb, b in members[x + 1:]:
                sim = statistics.mean(cosine(vec[a][s], vec[b][s]) for s in range(3))
                key = tuple(sorted((level(math.log2(count[a])), level(math.log2(count[b])))))
                pairs.append((tuple(sorted((ga, gb))), where, key, sim, a, b))

    bins = defaultdict(list)
    for p in pairs:
        bins[p[2]].append(p[3])
    mean = {key: statistics.mean(v) for key, v in bins.items()}
    res = [p[3] - mean[p[2]] for p in pairs]
    sd = statistics.pstdev(res)

    by = defaultdict(list)
    for p, r in zip(pairs, res):
        by[p[0]].append((r, p[1], p[4], p[5]))
    rows = []
    for glyphs, got in by.items():
        k = len(got)
        if k >= 10:
            m = statistics.mean(g[0] for g in got)
            at = Counter(g[1] for g in got)
            rows.append(("/".join(glyphs), {"pairs": k, "residual": m, "z": m / (sd / math.sqrt(k)),
                                            "first": at[0], "inside": at[1], "last": at[2]}))
    rows.sort(key=lambda r: -r[1]["z"])
    members = {"/".join(g): [("".join(a), "".join(b)) for _, _, a, b in got] for g, got in by.items()}
    return {"total": len(pairs), "order": [r[0] for r in rows], "rows": dict(rows), "members": members}


def recount(source, bible, on, seeds, texts=TEXTS):
    lines = voynich_lines(source, on)
    latin = pour(lines, latin_words(bible, on))
    out = {}
    if "latin" in texts:
        out["latin"] = analyze(latin, list, on)
    if "planted" in texts:
        out["planted"] = {seed: analyze(plant(latin, seed), list, on) for seed in seeds}
    for text, langs in (("A+B", "AB"), ("A", "A"), ("B", "B")):
        if text in texts:
            part = [x for x in lines if x[1] and x[1] in langs]
            out[text] = analyze(part, VGLYPH.findall, on)
    return out


def call(res, seed):
    """The T378 rule on one plant draw: (control passed, candidates)."""
    planted = res["planted"][seed]
    top = planted["order"][0]
    ctl = top == "V/u" and planted["rows"][top]["z"] >= 5
    zbar = max(5, res["latin"]["rows"][res["latin"]["order"][0]]["z"] + 2)
    bar = .5 * planted["rows"]["V/u"]["residual"]
    ab = res["A+B"]["rows"]
    return ctl, [g for g in res["A+B"]["order"] if ab[g]["z"] >= zbar and ab[g]["residual"] >= bar]


def read_report(path):
    cells, extra = [], {}
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        row = re.match(r"\| (.+?) \| (\d+) \| (.*) \|$", line)
        if row and row[1] in NAMES:
            text = NAMES[row[1]]
            cells.append((n, text, "*", "total", row[2]))
            for rank, c in enumerate(row[3].split("; `"), 1):
                m = re.match(r"`?(\w+)`/`(\w+)` (\S+) \((\d+), (\S+); (\d+)/(\d+)/(\d+)\)", c)
                pair = f"{m[1]}/{m[2]}"
                cells.append((n, text, pair, "rank", str(rank)))
                for stat, val in zip(("residual", "pairs", "z", "first", "inside", "last"), m.groups()[2:]):
                    cells.append((n, text, pair, stat, val))
        rule = re.search(r"z >= ([\d.]+) \(the larger.*planted pair's \(\+([\d.]+)\)", line)
        if rule:
            extra["zbar"], extra["bar"] = (n, rule[1]), (n, rule[2])
        if line.startswith("- Verdict: "):
            extra["verdict"] = (n, line[len("- Verdict: "):])
    return cells, extra


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, name, target, mine, tol, ok, deciding, source):
        self.rows.append((name, target, mine, tol, "yes" if ok else "NO", "yes" if deciding else "no", source))

    def exact(self, name, target, value, deciding, source):
        digits = len(target.split(".")[1]) if "." in target else 0
        mine = f"{value:+.{digits}f}" if target[0] in "+-" else f"{value:.{digits}f}"
        self.add(name, target, mine, "equal", mine == target, deciding, source)

    def draw(self, name, target, values, deciding, source):
        digits = len(target.split(".")[1]) if "." in target else 0
        mean, sd = statistics.mean(values), statistics.stdev(values)
        tol = 4 * math.sqrt(sd ** 2 + sd ** 2 / len(values)) + .5 * 10 ** -digits
        self.add(name, target, f"{mean:.{digits + 2}f}", f"{tol:.{digits + 2}f}",
                 abs(float(target) - mean) <= tol, deciding, source)

    def gate(self, name, hits, n, deciding, source, target=1):
        pbar = (target + hits + 1) / (1 + n + 2)
        tol = 4 * math.sqrt(pbar * (1 - pbar) * (1 + 1 / n))
        self.add(name, f"{target}/1", f"{hits}/{n}", f"{tol:.3f}", abs(target - hits / n) <= tol,
                 deciding, source)


F387 = [  # transcription, text, pair, stat, value as F387 prints it
    ("ZL3b-n", "A+B", "*", "total", "2586"),
    ("ZL3b-n", "A+B", "k/t", "residual", "+0.048"), ("ZL3b-n", "A+B", "k/t", "pairs", "128"),
    ("ZL3b-n", "A+B", "k/t", "z", "7.9"), ("ZL3b-n", "A+B", "k/t", "first", "29"),
    ("ZL3b-n", "A+B", "k/t", "inside", "97"), ("ZL3b-n", "A+B", "k/t", "last", "2"),
    ("ZL3b-n", "A+B", "l/r", "residual", "+0.035"), ("ZL3b-n", "A+B", "l/r", "pairs", "117"),
    ("ZL3b-n", "A+B", "l/r", "z", "5.5"), ("ZL3b-n", "A+B", "l/r", "last", "87"),
    ("ZL3b-n", "A+B", "ch/sh", "residual", "+0.035"), ("ZL3b-n", "A+B", "ch/sh", "pairs", "101"),
    ("ZL3b-n", "A+B", "ch/sh", "z", "5.1"), ("ZL3b-n", "A+B", "ckh/cth", "residual", "+0.067"),
    ("ZL3b-n", "A+B", "ckh/cth", "pairs", "18"), ("ZL3b-n", "A+B", "ckh/cth", "z", "4.2"),
    ("IT2a-n", "A+B", "k/t", "residual", "+0.038"), ("IT2a-n", "A+B", "k/t", "pairs", "130"),
    ("IT2a-n", "A+B", "k/t", "z", "6.3"), ("IT2a-n", "A+B", "l/r", "z", "5.3"),
    ("IT2a-n", "A+B", "ch/sh", "z", "4.3"),
    ("ZL3b-n", "A", "l/r", "z", "3.9"), ("ZL3b-n", "A", "k/t", "z", "3.2"),
    ("ZL3b-n", "B", "k/t", "z", "5.2"), ("ZL3b-n", "B", "a/o", "z", "3.3"),
    ("IT2a-n", "B", "a/o", "z", "4.0"),
    ("ZL3b-n", "latin", "s/t", "z", "4.9"), ("IT2a-n", "latin", "s/t", "z", "5.2"),
    ("ZL3b-n", "planted", "V/u", "z", "9.8"), ("ZL3b-n", "planted", "V/u", "residual", "+0.093"),
]


def main(repo, dl, outdir):
    repo, dl, outdir = Path(repo), Path(dl), Path(outdir)
    bible = dl / "bible" / "Latin.xml"
    results, sources = {}, {}
    for name in ("ZL3b-n", "IT2a-n"):
        sources[name] = dl / "ivtff" / f"{name}.txt"
        results[name] = recount(sources[name], bible, ALL, [378, *range(SEEDS)])

    f387_line = next(n for n, line in enumerate((repo / "findings.csv").read_text().splitlines(), 1)
                     if line.startswith("F387,"))
    checks = Checks()

    for name, res in results.items():
        report = f"results/t378/t378_{name}.md"
        cells, extra = read_report(repo / report)
        for n, text, pair, stat, val in cells:
            label, src = f"{name} {text} {pair} {stat}", f"{report}:{n}"
            if text == "planted":
                one = res[text][378]
                if stat == "rank":
                    mine = one["order"].index(pair) + 1
                    checks.add(f"{label} (seed 378)", val, str(mine), "equal", str(mine) == val, False, src)
                else:
                    value = one["total"] if stat == "total" else one["rows"][pair][stat]
                    checks.exact(f"{label} (seed 378)", val, value, False, src)
                got = [res[text][s] for s in range(SEEDS)]
                if stat == "rank":
                    if val == "1":
                        checks.gate(f"{label} is {pair}", sum(g["order"][0] == pair for g in got), SEEDS,
                                    pair == "V/u", src)
                    continue
                values = [g["total"] if stat == "total" else g["rows"][pair][stat]
                          for g in got if stat == "total" or pair in g["rows"]]
                checks.draw(label, val, values, False, src)
            elif stat == "rank":
                mine = res[text]["order"].index(pair) + 1
                checks.add(label, val, str(mine), "equal", str(mine) == val, False, src)
            else:
                value = res[text]["total"] if stat == "total" else res[text]["rows"][pair][stat]
                checks.exact(label, val, value, False, src)
        checks.exact(f"{name} z bar", extra["zbar"][1],
                     max(5, res["latin"]["rows"][res["latin"]["order"][0]]["z"] + 2), True,
                     f"{report}:{extra['zbar'][0]}")
        checks.draw(f"{name} residual bar", extra["bar"][1],
                    [.5 * res["planted"][s]["rows"]["V/u"]["residual"] for s in range(SEEDS)], True,
                    f"{report}:{extra['bar'][0]}")
        want = ["k/t"] if extra["verdict"][1].startswith("supported") else []
        src = f"{report}:{extra['verdict'][0]}"
        checks.gate(f"{name} planted u/V top at z >= 5", sum(call(res, s)[0] for s in range(SEEDS)), SEEDS,
                    True, src)
        checks.gate(f"{name} candidates are {want}", sum(call(res, s)[1] == want for s in range(SEEDS)),
                    SEEDS, True, src)
        replay = call(res, 378)
        checks.add(f"{name} call on the code's seed 378", str(want), str(replay[1]), "equal",
                   replay == (True, want), True, src)

    src = f"findings.csv:{f387_line}"
    for name, text, pair, stat, val in F387:
        label = f"F387 {name} {text} {pair} {stat}"
        res = results[name]
        if text == "planted":
            checks.draw(label, val, [res[text][s]["rows"][pair][stat] for s in range(SEEDS)], True, src)
        else:
            value = res[text]["total"] if stat == "total" else res[text]["rows"][pair][stat]
            checks.exact(label, val, value, True, src)
    for name, res in results.items():
        ab, latin = res["A+B"], res["latin"]
        kt = ab["rows"]["k/t"]["z"]
        checks.add(f"F387 {name} k/t is the top A+B pair by z", "k/t", ab["order"][0], "equal",
                   ab["order"][0] == "k/t", True, src)
        top = latin["rows"][latin["order"][0]]["z"]
        checks.add(f"F387 {name} k/t z above every plain Latin pair", "yes", f"{kt:.2f} > {top:.2f}", "order",
                   kt > top, True, src)
        checks.add(f"F387 {name} best plain Latin pair", "s/t", latin["order"][0], "equal",
                   latin["order"][0] == "s/t", True, src)
        for a, b in (("se", "te"), ("sibi", "tibi")):
            found = (a, b) in latin["members"]["s/t"] or (b, a) in latin["members"]["s/t"]
            checks.add(f"F387 {name} {a}/{b} is an s/t minimal pair", "yes", "yes" if found else "no", "equal",
                       found, True, src)
    it = results["IT2a-n"]["A+B"]["rows"]["k/t"]["residual"]
    checks.exact("F387 IT2a-n k/t residual as the finding text prints it", "0.038", it, True, src)

    with open(outdir / "checks.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(("name", "T378", "recount", "tolerance", "pass", "deciding", "source"))
        out.writerows(checks.rows)

    for name, res in results.items():
        out = ["text,seed,pair,pairs,residual,z,first,inside,last"]
        for text in TEXTS:
            got = res[text] if text == "planted" else {"": res[text]}
            for seed, one in got.items():
                out.append(f"{text},{seed},*,{one['total']},,,,,")
                for pair in one["order"]:
                    r = one["rows"][pair]
                    out.append(f"{text},{seed},{pair},{r['pairs']},{r['residual']:.6f},{r['z']:.4f},"
                               f"{r['first']},{r['inside']},{r['last']}")
        (outdir / f"recount_{name}.csv").write_text("\n".join(out) + "\n")

    effects(results, sources, bible, outdir)

    bad = [r for r in checks.rows if r[4] == "NO"]
    print("checks", len(checks.rows), "deciding", sum(r[5] == "yes" for r in checks.rows), "failed", len(bad))
    for r in bad:
        print("FAIL", r)
    for name, res in results.items():
        print(name, "seed 378 call", call(res, 378))
        print(name, "seeds 0-19 candidates", Counter(str(call(res, s)[1]) for s in range(SEEDS)))
        lr = res["A+B"]["members"]["l/r"]
        final = [(a, b) for a, b in lr if a[:-1] == b[:-1] and {a[-1], b[-1]} == {"l", "r"}]
        print(name, "l/r pairs", len(lr), "word-final", len(final), "of which -ol/-or",
              sum(a[-2:-1] == "o" for a, _ in final))


def headline(res):
    latin = res["latin"]
    ab = res["A+B"]["rows"]["k/t"]
    planted = res["planted"][378]
    return {"latin pairs": str(latin["total"]),
            "latin top z": f"{latin['rows'][latin['order'][0]]['z']:.1f}",
            "planted pairs": str(planted["total"]),
            "u/V z": f"{planted['rows']['V/u']['z']:.1f}",
            "A+B pairs": str(res["A+B"]["total"]),
            "k/t residual": f"{ab['residual']:+.3f}",
            "k/t z": f"{ab['z']:.1f}"}


def effects(results, sources, bible, outdir):
    """Each step alone put back the plan's way, everything else the code's way."""
    with open(outdir / "unstated.csv", "w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(("step", "reviewed code", "plan", "effect of the plan's way (code value -> plan value)"))
        for step, (code, plan) in STEPS.items():
            moved = []
            for name, source in sources.items():
                other = recount(source, bible, {**ALL, step: False}, [378], ("latin", "planted", "A+B"))
                base, alt = headline(results[name]), headline(other)
                moved += [f"{name} {k} {base[k]} -> {alt[k]}" for k in base if base[k] != alt[k]]
            out.writerow((step, code, plan, "; ".join(moved) or "no change in the headline values"))
        out.writerow(("plant_seed", "random.Random(378), one draw", "seeds 0 to 19",
                      "planted rows are draw-based; seed 378 is replayed beside the 20 seeds"))


main(*sys.argv[1:])
