"""T103 recount under the reviewed convention, written out afresh. Usage: t1603_reviewed.py OUTDIR"""
import csv, html, json, math, random, re, sys, unicodedata
from collections import Counter
from pathlib import Path

DL = Path.home() / "Source/voynich-log/dl"
ROOT = Path(__file__).resolve().parent.parent


def latin_words(blind_letters=False):
    raw = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        if blind_letters:
            text = unicodedata.normalize("NFD", seg).lower().replace("æ", "ae").replace("œ", "oe")
            words += re.findall(r"[a-z]+", "".join(c for c in text if not unicodedata.combining(c)))
        else:
            cur = ""
            for ch in unicodedata.normalize("NFC", html.unescape(seg).lower()):
                if unicodedata.category(ch)[0] in "LM":
                    cur += ch
                elif cur:
                    words.append(cur)
                    cur = ""
            if cur:
                words.append(cur)
        if len(words) >= 30000:
            break
    return words[:30000]


def chunk(units, size=8):
    return [units[i:i + size] for i in range(0, len(units), size)]


def recut(words, seed):
    s, rnd, out, i = "".join(words), random.Random(seed), [], 0
    lengths = [len(w) for w in words]
    while i < len(s):
        k = rnd.choice(lengths)
        out.append(s[i:i + k])
        i += k
    return out


def recut_per_line(words, seed):
    rng, out = random.Random(seed), []
    for line in chunk(words):
        s = "".join(line)
        cuts = sorted(rng.sample(range(1, len(s)), len(line) - 1))
        out += [s[a:b] for a, b in zip([0] + cuts, cuts + [len(s)])]
    return out


def syllables(w):
    onset = re.compile(r"^([bcdfgkpt][lr]|qu|ch|th|ph|gn|sc|sch|st|sp|pf|tz|gl)$")
    parts = re.findall(r"[^aeiouy]*[aeiouy]+", w)
    if not parts:
        return [w]
    parts[-1] += w[len("".join(parts)):]
    out = [parts[0]]
    for part in parts[1:]:
        cons, rest = re.match(r"([^aeiouy]*)(.*)", part).groups()
        if len(cons) <= 1:
            out.append(cons + rest)
            continue
        k = 2 if onset.match(cons[-2:]) else 1
        if len(cons) >= 3 and onset.match(cons[-3:]):
            k = 3
        out[-1] += cons[:-k]
        out.append(cons[-k:] + rest)
    return out


def syllables_blind(word):
    onsets = {a + b for a in "pbtdcgf" for b in "lr"} | {"ch", "ph", "th", "qu"}
    nuclei = [m.span() for m in re.finditer(r"[aeiouy]+", word)]
    cuts = [0]
    for (_, end), (start, _) in zip(nuclei, nuclei[1:]):
        cluster = word[end:start]
        cuts.append(end if len(cluster) <= 1 else start - 2 if cluster[-2:] in onsets else start - 1)
    cuts.append(len(word))
    return [word[a:b] for a, b in zip(cuts, cuts[1:])]


def voynich(braces):
    """Lines as (page, language, words). braces: 'drop' (as logged) or 'keep' (committed reader)."""
    language, out = {}, []
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if head:
            language[head[1]] = head[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[3]).replace("<->", ".")
        if braces == "keep":
            t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t))
        else:
            t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t)
        words = [w for w in t.replace(",", ".").split(".") if re.fullmatch(r"[a-z]+", w)]
        if words:
            out.append((m[1], language.get(m[1]), words))
    return out


GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


def voynich_lines(language, braces):
    return [[GLYPH.findall(w) for w in words] for _, lang, words in voynich(braces) if lang == language]


def voynich_pages(language, braces):
    pages = {}
    for page, lang, words in voynich(braces):
        if lang == language:
            pages.setdefault(page, []).extend(GLYPH.findall(w) for w in words)
    return list(pages.values())


def ranks(v, ties):
    order = sorted(range(len(v)), key=v.__getitem__)
    out, i = [0.0] * len(v), 0
    if ties == "ordinal":
        for k, i in enumerate(order):
            out[i] = k
        return out
    while i < len(order):
        j = i
        while j + 1 < len(order) and v[order[j + 1]] == v[order[i]]:
            j += 1
        for k in range(i, j + 1):
            out[order[k]] = (i + j) / 2
        i = j + 1
    return out


def spearman(x, y, ties):
    a, b = ranks(x, ties), ranks(y, ties)
    mean = (len(x) - 1) / 2
    num = sum((p - mean) * (q - mean) for p, q in zip(a, b))
    return num / math.sqrt(sum((p - mean) ** 2 for p in a) * sum((q - mean) ** 2 for q in b))


def rho(lines, blind_cells=False, ties="ordinal", shuffle=None):
    across, within = Counter(), Counter()
    for line in lines:
        across.update((a[-1], b[0]) for a, b in zip(line, line[1:]))
        for w in line:
            within.update(zip(w, w[1:]))
    al, ar, wl, wr = Counter(), Counter(), Counter(), Counter()
    for (x, y), n in across.items():
        al[x] += n
        ar[y] += n
    for (x, y), n in within.items():
        wl[x] += n
        wr[y] += n
    na, nw = sum(across.values()), sum(within.values())
    cells = [(x, y) for x in al for y in ar] if blind_cells else list(across)
    if shuffle is not None:
        random.Random(shuffle).shuffle(cells)
    xs, ys = [], []
    for x, y in cells:
        e = al[x] * ar[y] / na
        if e < 20 or not wl[x] or not wr[y] or (blind_cells and wl[x] * wr[y] / nw < 20):
            continue
        xs.append(across[x, y] / e)
        ys.append(within[x, y] / (wl[x] * wr[y] / nw))
    return spearman(xs, ys, ties), len(xs)


def mi(pairs):
    n = len(pairs)
    a, b = Counter(x for x, _ in pairs), Counter(y for _, y in pairs)
    return sum(c / n * math.log2(c * n / (a[x] * b[y])) for (x, y), c in Counter(pairs).items())


def r_value(pages, seeds):
    def pairs(ps):
        return [(p[i][-1], p[i + 1][0]) for p in ps for i in range(len(p) - 1)]
    null = []
    for s in seeds:
        rnd = random.Random(s)
        null.append(mi(pairs([rnd.sample(p, len(p)) for p in pages])))
    inside = mi([(x, y) for p in pages for w in p for x, y in zip(w, w[1:])])
    return (mi(pairs(pages)) - sum(null) / len(null)) / inside


def mean_sd(v):
    mean = math.fsum(v) / len(v)
    return mean, math.sqrt(math.fsum((x - mean) ** 2 for x in v) / (len(v) - 1))


def latin_texts(words, syl=syllables, size_by_words=False, blocks_by_line=False):
    if size_by_words:
        sy = [[s for w in line for s in syl(w)] for line in chunk(words)]
    else:
        sy = chunk([s for w in words for s in syl(w)])
    if blocks_by_line:
        bl = [chunk("".join(line), 4) for line in chunk(words)]
    elif size_by_words:
        stream = chunk("".join(words), 4)
        per = len(stream) / len(chunk(words))
        bl = [stream[round(i * per):round((i + 1) * per)] for i in range(len(chunk(words)))]
    else:
        bl = chunk(chunk("".join(words), 4))
    return {"words": chunk(words), "syllables": sy, "blocks": bl}


def main(outdir):
    out = Path(outdir)
    out.mkdir(parents=True, exist_ok=True)
    words = latin_words()
    res = {}
    for name, lines in latin_texts(words).items():
        res[name] = dict(zip(("rho", "cells"), rho(lines)))
    draws = []
    for seed in range(40):
        cut = recut(words, seed)
        draws.append((*rho(chunk(cut)), r_value(chunk(cut, 300), range(5))))
    for i, key in enumerate(("rho", "cells", "R")):
        res.setdefault("recut", {})[key], res["recut"][key + "_sd"] = mean_sd([d[i] for d in draws])
    res["recut_seed1"] = dict(zip(("rho", "cells", "R"), draws[1]))
    for braces in ("drop", "keep"):
        for lang in "AB":
            lines = voynich_lines(lang, braces)
            pages = voynich_pages(lang, braces)
            d = dict(zip(("rho", "cells"), rho(lines)))
            d["units"] = sum(map(len, lines))
            d["R"] = r_value(pages, range(5))
            d["R_mean"], d["R_sd"] = mean_sd([r_value(pages, range(5 * k, 5 * k + 5)) for k in range(40)])
            res[f"voynich_{lang}_{braces}"] = d

    checks = []

    def row(name, target, value, digits, deciding, source, sd=None):
        half = 0.5 * 10 ** -digits
        if sd is None:
            tol, ok = "exact at printed digits", f"{value:.{digits}f}" == f"{target:.{digits}f}"
        else:
            t = 4 * math.sqrt(sd ** 2 + sd ** 2 / 40) + half
            tol, ok = f"{t:.5f}", abs(value - target) <= t
        checks.append([name, f"{target:.{digits}f}", f"{value:.{digits + 2 if digits else 2}f}", tol,
                       "yes" if deciding else "no", "yes" if ok else "no", source])

    report = "results/t101_104.md:"
    text = (ROOT / "results/t101_104.md").read_text().splitlines()

    def line_of(start):
        return report + str(next(i for i, l in enumerate(text, 1) if l.startswith(start)))

    for key, start, r, k in (("words", "| Latin words", .09, 193), ("recut", "| Latin re-cut", .99, 266),
                             ("syllables", "| Latin syllables", .14, 252),
                             ("blocks", "| Latin 4-letter", .99, 289)):
        sd = key == "recut"
        row(f"Latin {key} rho", r, res[key]["rho"], 2, True, line_of(start), res[key]["rho_sd"] if sd else None)
        row(f"Latin {key} cells", k, res[key]["cells"], 0, True, line_of(start),
            res[key]["cells_sd"] if sd else None)
    finding = "findings.csv:" + str(next(
        i for i, l in enumerate((ROOT / "findings.csv").read_text().splitlines(), 1) if l.startswith("F100,")))
    for key, target in (("words", .09), ("syllables", .14), ("blocks", .99)):
        row(f"F100 {key} rho", target, res[key]["rho"], 2, True, finding)
    row("F100 re-cut rho", .99, res["recut"]["rho"], 2, True, finding, res["recut"]["rho_sd"])
    for lang, r, ratio in (("A", .46, .08), ("B", .62, .14)):
        d = res[f"voynich_{lang}_drop"]
        row(f"F100 Voynich {lang} rho", r, d["rho"], 2, True, finding)
        row(f"F100 Voynich {lang} R (note)", ratio, d["R_mean"], 2, False, finding, d["R_sd"])
    row("F100 re-cut R (note)", .98, res["recut"]["R"], 2, False, finding, res["recut"]["R_sd"])
    average = dict(latin_texts(words))
    average = {k: rho(v, ties="average")[0] for k, v in average.items()}
    average["recut"] = mean_sd([rho(chunk(recut(words, s)), ties="average")[0] for s in range(40)])[0]
    for lang in "AB":
        average[lang] = rho(voynich_lines(lang, "drop"), ties="average")[0]
    for key, target, label in (("words", .09, "Latin words"), ("recut", .99, "Latin re-cut"),
                               ("syllables", .14, "Latin syllables"), ("blocks", .99, "Latin blocks"),
                               ("A", .46, "Voynich A"), ("B", .62, "Voynich B")):
        row(f"{label} rho, average ties", target, average[key], 2, False, finding,
            res["recut"]["rho_sd"] if key == "recut" else None)
    with open(out / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T103", "recount", "tolerance", "deciding", "pass", "source"])
        w.writerows(checks)

    effects = []

    def effect(step, blind, code, text_name, logged, other):
        effects.append([step, code, blind, text_name, f"{logged[0]:+.4f}", logged[1],
                        f"{other[0]:+.4f}", other[1]])

    base = latin_texts(words)
    variants = [
        ("lines of syllables and blocks", "8 words per line", "8 units per line",
         latin_texts(words, size_by_words=True), ("syllables", "blocks")),
        ("block boundaries", "blocks cut inside each 8-word line", "whole letter stream",
         latin_texts(words, blocks_by_line=True), ("blocks",)),
        ("syllabifier", "onsets stop/f+l/r ch ph th qu", "also gn sc sch st sp pf tz gl",
         latin_texts(words, syl=syllables_blind), ("syllables",)),
        ("Latin letters", "a-z after removing marks", "all Unicode letters, NFC",
         latin_texts(latin_words(True)), ("words", "syllables", "blocks")),
    ]
    for step, blind, code, other, names in variants:
        for n in names:
            effect(step, blind, code, "Latin " + n, rho(base[n]), rho(other[n]))
    all_texts = {f"Latin {n}": v for n, v in base.items()}
    all_texts["Latin re-cut (seed 1)"] = chunk(recut(words, 1))
    for lang in "AB":
        all_texts[f"Voynich {lang}"] = voynich_lines(lang, "drop")
    for n, lines in all_texts.items():
        effect("cells kept", "both expected >= 20, all cells", "across expected >= 20, observed cells only",
               n, rho(lines), rho(lines, True))
    for n, lines in all_texts.items():
        effect("tied ranks", "average ranks", "ordinal ranks in first-seen cell order", n,
               rho(lines), rho(lines, ties="average"))
    effect("re-cut method", "same number of spaces per line, random positions, seed 1",
           "lengths drawn from the word lengths over the whole stream, seed 1", "Latin re-cut",
           rho(chunk(recut(words, 1))), rho(chunk(recut_per_line(words, 1))))
    for lang in "AB":
        effect("brace letters", "kept (committed reader)", "deleted (reader as logged)", f"Voynich {lang}",
               rho(voynich_lines(lang, "drop")), rho(voynich_lines(lang, "keep")))
    with open(out / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_code", "blind_choice", "text", "rho_reviewed", "cells_reviewed",
                    "rho_blind_step", "cells_blind_step"])
        w.writerows(effects)
    res["exploratory_random_tie_order"] = {}
    for n, lines in all_texts.items():
        values = [rho(lines, shuffle=s)[0] for s in range(200)]
        res["exploratory_random_tie_order"][n] = {
            "min": min(values), "mean": math.fsum(values) / 200, "max": max(values)}
    (out / "reviewed.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n")


main(sys.argv[1])
