"""T1351 second pass: the recount under T159's code conventions, its checks and unstated steps.
Usage: t1351_checks.py OUTDIR"""
import csv
import html
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1351_recount as first_pass  # noqa: E402

DATA, DRAWS = first_pass.DATA, first_pass.DRAWS
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
CODE = {"later_drops_first": True, "latin": True, "az_words": True, "tilde_joins": True,
        "at_starts": True, "numbered_pages": True, "glyph_pf": True}
PLAN = dict.fromkeys(CODE, False)
ROWS = [("Latin (negative control)", "all", "latin"), ("Voynich A", "all", "A"),
        ("Voynich A", "no p or f", "A"), ("Voynich B", "all", "B"), ("Voynich B", "no p or f", "B")]


def words_of(text, conv):
    text = text.replace("<->", ".")
    text = text.replace("<~>", "" if conv["tilde_joins"] else ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    words = [w for w in re.split(r"[.,\s]+", text) if w]
    if conv["az_words"]:
        return [w for w in words if re.fullmatch(r"[a-z]+", w)]
    return [w for w in words if "?" not in w]


def voynich(language, conv):
    page_tag = r"<(f\d+[rv]\d?)>\s.*\$L=" if conv["numbered_pages"] else r"<(f\w+)>\s.*\$L="
    pages, paragraphs, current, last = {}, [], None, None
    for raw in (DATA / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(page_tag + r"(\w)", raw)
        if head:
            pages[head[1]], current = head[2], None
            continue
        locus = re.match(r"<(f\w+)\.\d+,([@+*=~&/]?)P\w?>\s*(.*)", raw)
        if not locus or pages.get(locus[1]) != language:
            continue
        page, locator, text = locus.groups()
        words = words_of(text, conv)
        if conv["at_starts"]:
            if not words:
                continue
            opens = "<%>" in text or locator == "@" or current is None or page != last
        else:
            opens = "<%>" in text or current is None
        if opens:
            current = []
            paragraphs.append(current)
        if words:
            current.append(words)
            last = page
        if not conv["at_starts"] and "<$>" in text:
            current = None
    return [p for p in paragraphs if len(p) >= 2]


def latin(conv, count=60_000, per=5, width=8):
    if not conv["latin"]:
        return first_pass.latin_paragraphs()
    raw = (DATA / "bible/Latin.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        text = unicodedata.normalize("NFC", html.unescape(seg).lower())
        words += "".join(c if unicodedata.category(c)[0] in "LM" else " " for c in text).split()
        if len(words) >= count:
            break
    size = per * width
    return [[words[i + j * width:i + (j + 1) * width] for j in range(per)]
            for i in range(0, count - size, size)]


def keeper(kept, conv):
    if kept == "all":
        return first_pass.everything
    if not conv["glyph_pf"]:
        return first_pass.no_p_or_f
    return lambda word: not {"p", "f"} & set(GLYPH.findall(word))


def split_counts(paragraphs, picks, keep, conv):
    first, later = Counter(), Counter()
    skip = 1 if conv["later_drops_first"] else 0
    for lines, pick in zip(paragraphs, picks):
        for index, line in enumerate(lines):
            if index == pick:
                first.update(filter(keep, line[1:]))
            else:
                later.update(filter(keep, line[skip:]))
    return first, later


def measure(conv, seed=None):
    texts = {"latin": latin(conv), "A": voynich("A", conv), "B": voynich("B", conv)}
    result = []
    for text, kept, source in ROWS:
        paragraphs, keep = texts[source], keeper(kept, conv)
        first, later = split_counts(paragraphs, [0] * len(paragraphs), keep, conv)
        row = {"text": text, "kept": kept, "js": first_pass.divergence(first, later),
               "paragraphs": len(paragraphs), "lines": sum(map(len, paragraphs)),
               "first_words": sum(first.values()), "later_words": sum(later.values())}
        if seed is not None:
            rng = random.Random(seed)
            null = [first_pass.divergence(*split_counts(
                paragraphs, [rng.randrange(len(p)) for p in paragraphs], keep, conv))
                for _ in range(DRAWS)]
            row["null_mean"] = math.fsum(null) / DRAWS
            row["null_sd"] = math.sqrt(math.fsum((x - row["null_mean"]) ** 2 for x in null) / (DRAWS - 1))
            row["p"] = (1 + sum(x >= row["js"] for x in null)) / (DRAWS + 1)
        result.append(row)
    return result


# (JS, null mean, p) as the report prints them
FULL = [(0.20720638228040555, 0.20885849367762213, 0.7711442786069652),
        (0.4289840025291324, 0.3258743689486405, 0.004975124378109453),
        (0.3827959432473119, 0.3092645234593448, 0.004975124378109453),
        (0.32397846808248065, 0.23181208560164795, 0.004975124378109453),
        (0.26866907910225357, 0.21320096656532084, 0.004975124378109453)]
TABLE = [("0.207", "0.209", "0.771"), ("0.429", "0.326", "0.005"), ("0.383", "0.309", "0.005"),
         ("0.324", "0.232", "0.005"), ("0.269", "0.213", "0.005")]
FINDING = [("0.207", "0.209", "0.77"), *TABLE[1:]]


def checks(result):
    out = []

    def add(name, target, own, tolerance, passed, where):
        out.append([name, target, own, tolerance, "yes" if passed else "NO", where])

    for n, row in enumerate(result):
        label = f"{row['text']}, {row['kept']}"
        sources = [("line 46", [repr(x) for x in FULL[n]], "results/t156_161.md:46"),
                   ("table", TABLE[n], f"results/t156_161.md:{40 + n}"),
                   ("F161", FINDING[n], "findings.csv:162")]
        se_null = row["null_sd"] / math.sqrt(DRAWS)
        se_p = math.sqrt(row["p"] * (1 - row["p"]) / DRAWS)
        for source, (js, mean, p), where in sources:
            full = source == "line 46"
            digits = {k: 0 if full else len(v.split(".")[1]) for k, v in (("js", js), ("mean", mean), ("p", p))}
            if full:
                add(f"{label}: JS ({source})", js, repr(row["js"]), "1e-12",
                    abs(row["js"] - float(js)) <= 1e-12, where)
            else:
                own = f"{row['js']:.{digits['js']}f}"
                add(f"{label}: JS ({source})", js, own, "exact", own == js, where)
            for kind, target, own, se in (("null mean", mean, row["null_mean"], se_null),
                                          ("p", p, row["p"], se_p)):
                decimals = digits["mean" if kind == "null mean" else "p"]
                half = 0 if full else 0.5 * 10 ** -decimals
                tolerance = 4 * math.sqrt(2) * se + half
                floor = kind == "p" and round(float(target), 3) == 0.005 and row["p"] == 1 / (DRAWS + 1)
                add(f"{label}: {kind} ({source})", target, f"{own:.6f}",
                    "both at floor" if floor else f"{tolerance:.6f}",
                    floor or abs(own - float(target)) <= tolerance, where)
        latin_row = row["text"].startswith("Latin")
        add(f"{label}: call", "not distinct" if latin_row else "distinct",
            "distinct" if row["p"] < 0.01 else "not distinct", "p >= 0.05" if latin_row else "p < 0.01",
            row["p"] >= 0.05 if latin_row else row["p"] < 0.01, "tasks.csv:160")
    return out


STEPS = [
    ("later_drops_first", "lines 2 on keep every word", "lines 2 on also drop their first word",
     "scripts/t156_161.py:120"),
    ("latin", "700 paragraphs, letter runs", "first 60,000 words, 1,499 paragraphs, letters and marks",
     "scripts/t156_161.py:21-25"),
    ("az_words", "drop words holding ?", "keep only words of a-z", "scripts/t130_133.py:20"),
    ("tilde_joins", "<~> separates words", "<~> is removed, joining words", "scripts/t130_133.py:19"),
    ("at_starts", "<%> opens and <$> closes a paragraph",
     "a paragraph opens at <%>, an @ locator or a new page; <$> unused",
     "scripts/t130_133.py:18; scripts/t156_161.py:17"),
    ("numbered_pages", "every page with $L", "only f<number> pages (no fRos)", "scripts/t130_133.py:13"),
    ("glyph_pf", "drop words with the letter p or f", "drop glyph p or f only; cph and cfh words stay",
     "scripts/t156_161.py:113"),
]


def short(result, key="js", digits=4):
    return "/".join(f"{r[key]:.{digits}f}" for r in result)


def platform_words():
    """What the glyph reading keeps in the no p or f rows, and those rows without it (not deciding)."""
    notes = {}
    conv = {**CODE, "glyph_pf": False}
    for language in "AB":
        paragraphs = voynich(language, CODE)
        first, later = split_counts(paragraphs, [0] * len(paragraphs), keeper("no p or f", CODE), CODE)
        notes[language] = {side: sum(n for w, n in c.items() if "p" in w or "f" in w)
                           for side, c in (("first", first), ("later", later))}
    for row in measure(conv, seed=first_pass.SEED):
        if row["kept"] == "no p or f":
            notes[row["text"][-1]].update({k: row[k] for k in ("js", "null_mean", "p")})
    return notes


def main(out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    coded = measure(CODE, seed=first_pass.SEED)
    (out / "coded.json").write_text(json.dumps(coded, indent=1) + "\n")
    (out / "platform.json").write_text(json.dumps(platform_words(), indent=1) + "\n")
    with open(out / "checks.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T159", "recount", "tolerance", "pass", "where"])
        writer.writerows(checks(coded))
    with open(out / "unstated.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "plan", "code", "code_at",
                         "effect (rows: Latin/A all/A no p f/B all/B no p f)"])
        for key, plan, code, where in STEPS:
            other = measure({**CODE, key: False})
            changed = [k for k in ("js", "paragraphs", "first_words", "later_words")
                       if any(a[k] != b[k] for a, b in zip(other, coded))]
            effect = f"JS {short(coded)}; with the plan's step {short(other)}" if "js" in changed else (
                "JS unchanged" + (f"; {', '.join(changed)} differ" if changed else ""))
            writer.writerow([key, plan, code, where, effect])
        seeded = measure(CODE, seed=4)
        furthest = max(abs(row[k] - v) for row, full in zip(seeded, FULL)
                       for k, v in zip(("js", "null_mean", "p"), full))
        writer.writerow(["seed", "Random(1351)", "Random(4), one per row", "scripts/t156_161.py:122",
                         f"null means {short(coded, 'null_mean')} with 1351, {short(seeded, 'null_mean')} "
                         f"with 4; p {short(coded, 'p')} and {short(seeded, 'p')}; with 4 all 15 values "
                         f"on line 46 are within {furthest:.0e}"])


if __name__ == "__main__":
    main(sys.argv[1])
