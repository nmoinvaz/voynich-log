"""T1421: the recount under T342's conventions, the effect of each unstated step, and the checks."""

import csv
import re
import sys
from collections import Counter
from math import sqrt
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1421_recount as blind  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "results/t1421"
PAGE = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
LOCUS = re.compile(r"<(f\d+[rv]\d?)\.\d+,([@+*=~&]?)P\w?>\s*(.*)")

# step name, blind choice, T342's choice
STEPS = [
    ("para_break", "paragraph ends at <$>, a new one starts at <%> or a new page",
     "a new one starts at <%>, any @ locus or a new page; <$> is ignored; a line with no kept "
     "word is skipped with its marks"),
    ("tilde", "<~> breaks a word", "<~> is removed, joining the two sides"),
    ("word_filter", "drop words with ?; keep @NNN; as one glyph; remove '",
     "keep only words that are all a-z: @NNN;, ', digits and capitals drop the word"),
    ("window_order", "pair with the nearest of the 3 previous words",
     "pair with the farthest of the 3 previous words"),
    ("indel_position", "first mismatch from the left, so a repeated glyph counts at the run's end",
     "first if dropping the first glyph gives the shorter word, else last if dropping the final "
     "one does, else inside"),
    ("interval_index", "upper end is sorted value 1949", "upper end is sorted value 1950"),
]


def paragraphs(on):
    if not on & {"para_break", "tilde", "word_filter"}:
        yield from blind.paragraphs()
        return
    lang = page = None
    words = []
    owner = None
    for line in blind.DATA.read_text(encoding="utf-8").splitlines():
        header = PAGE.match(line)
        if header:
            lang, page = header[2], header[1]
            continue
        if line.startswith("<") and re.match(r"<f[^.,>]+>", line):
            lang = None
            continue
        locus = LOCUS.match(line)
        if not locus:
            continue
        name, marker, raw = locus.groups()
        start = "<%>" in raw or ("para_break" in on and marker == "@")
        end = "<$>" in raw
        text = raw.replace("<->", ".")
        if "tilde" not in on:
            text = text.replace("<~>", ".")
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", text).replace("{", "").replace("}", "")
        split = re.split(r"[.,\s]+", text if "word_filter" in on else text.replace("'", ""))
        keep = [w for w in split if w and (re.fullmatch("[a-z]+", w) if "word_filter" in on
                                           else "?" not in w)]
        line_words = [tuple(blind.GLYPH.findall(w)) for w in keep]
        if "para_break" in on and not line_words:
            continue
        if words and (lang is None or name != owner[1] or lang != owner[0] or start):
            yield owner[0], words
            words = []
        if lang is None:
            continue
        owner = (lang, name)
        words += line_words
        if end and "para_break" not in on and words:
            yield lang, words
            words = []
    if words:
        yield owner[0], words


position_blind = blind.position


def position(a, b, i, on):
    if "indel_position" not in on or len(a) == len(b):
        return position_blind(a, b, i)
    short, long = sorted((a, b), key=len)
    if long[1:] == short:
        return "first"
    return "last" if long[:-1] == short else "inside"


def local_pairs(paras, on):
    found = []
    for words in paras:
        for k, word in enumerate(words):
            if len(word) < 2:
                continue
            window = words[max(0, k - 3):k]
            if "window_order" not in on:
                window = window[::-1]
            for prev in window:
                i = blind.one_edit(word, prev) if len(prev) >= 2 else None
                if i is not None:
                    found.append(position(word, prev, i, on))
                    break
    return found


def recount(on):
    paras = list(paragraphs(on))
    texts = {lang: [w for l, w in paras if l == lang] for lang in "AB"}
    texts["A+B"] = texts["A"] + texts["B"]
    local = {lang: local_pairs(texts[lang], on) for lang in "AB"}
    local["A+B"] = local["A"] + local["B"]
    blind.position = lambda a, b, i: position(a, b, i, on)  # background() calls it
    rows = {}
    try:
        for lang in texts:
            where = Counter(local[lang])
            n = len(local[lang])
            flags = [int(p != "inside") for p in local[lang]]
            bg = blind.background(texts[lang])[0]
            low, high, se = blind.bootstrap(flags, bg)
            if "interval_index" in on:
                rng = blind.random.Random(blind.SEED)
                diffs = sorted(100 * sum(rng.choices(flags, k=n)) / n - bg
                               for _ in range(blind.RESAMPLES))
                high = diffs[1950]
            rows[lang] = dict(count=n, first=100 * where["first"] / n,
                              last=100 * where["last"] / n, bg=bg,
                              diff=100 * sum(flags) / n - bg, low=low, high=high, se=se)
    finally:
        blind.position = position_blind
    return rows


# steps the report, task row and F341 leave open where the blind choice already agreed with T342
AGREED = [
    ("locus_types", "every P-type locus"),
    ("page_language", "pages without $L are left out"),
    ("marks", "[a:b] gives a, {xyz} keeps xyz, <-> and commas break words"),
    ("glyph_units", "cth ckh cph cfh ch sh, then single letters"),
    ("identical_words", "not a near-repeat"),
    ("short_words", "take a window slot but cannot pair; background types also need 2 glyphs"),
    ("count_unit", "one per word, however many of the 3 previous words match"),
    ("pooling", "A+B joins the two sets of paragraphs, so its background uses pooled counts"),
]

TARGET = {
    "A": dict(count="1146", first="53.5", last="20.9", bg="77.7", diff="-3.3", low="-5.8",
              high="-0.9"),
    "B": dict(count="2197", first="44.9", last="12.5", bg="55.3", diff="+2.1", low="+0.1",
              high="+4.1"),
    "A+B": dict(count="3343", first="47.8", last="15.3", bg="63.1", diff="+0.0", low="-1.6",
                high="+1.7"),
}


def shown(key, value):
    if key == "count":
        return str(value)
    signed = key in ("diff", "low", "high")
    return f"{value:+.1f}" if signed else f"{value:.1f}"


def passes(key, target, row):
    """Return (tolerance text, passed)."""
    if key in ("low", "high"):
        limit = 4 * sqrt(2) * row["se"] + 0.05
        return f"{limit:.4f}", abs(float(target) - row[key]) <= limit
    if key == "count":
        return "0", int(target) == row[key]
    return "1 decimal", round(row[key], 1) == float(target)


def call(row):
    if row["diff"] >= 10 and row["low"] > 0:
        return "supported"
    return "refuted" if row["high"] < 10 else "undecided"


def main():
    every = {name for name, _, _ in STEPS}
    judged = recount(every)
    plain = recount(set())

    with open(OUT / "checks.csv", "w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(["name", "T342", "recount", "tolerance", "pass", "deciding", "blind",
                      "source"])
        failed = 0
        for line, lang in zip((7, 8, 9), TARGET):
            for key, target in TARGET[lang].items():
                limit, ok = passes(key, target, judged[lang])
                failed += not ok
                out.writerow([f"{lang} {key}", target, shown(key, judged[lang][key]), limit,
                              "yes" if ok else "no", "yes", shown(key, plain[lang][key]),
                              f"results/t342.md:{line}"])
        mine = call(judged["A+B"])
        failed += mine != "refuted"
        out.writerow(["call", "refuted", mine, "same", "yes" if mine == "refuted" else "no", "yes",
                      call(plain["A+B"]), "results/t342.md:16"])
        for name, target in (("planted-copier difference", "+13.5 (+11.8 to +15.2)"),
                             ("T331 seeds 8 difference", "+0.6 (-1.7 to +2.7)"),
                             ("T331 seeds 9 difference", "-1.5 (-3.6 to +0.8)")):
            out.writerow([name, target, "not recounted", "", "out of scope", "no", "", ""])

    with open(OUT / "unstated.csv", "w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(["step", "blind choice", "T342 choice", "effect of reverting to blind",
                      "deciding checks that then fail"])
        for name, mine, theirs in STEPS:
            other = recount(every - {name})
            changes, fails = [], 0
            for lang in TARGET:
                for key in TARGET[lang]:
                    old, new = shown(key, judged[lang][key]), shown(key, other[lang][key])
                    if old != new:
                        changes.append(f"{lang} {key} {old} to {new}")
                    fails += not passes(key, TARGET[lang][key], other[lang])[1]
            out.writerow([name, mine, theirs, "; ".join(changes) or "none shown", fails])
        out.writerow(["seed", "random.Random(1421), fresh for each text",
                      "random.Random(342), shared with the three control runs before it",
                      "not reverted: judged on own draws within the Monte Carlo tolerance", ""])
        for name, choice in AGREED:
            out.writerow([name, choice, "same", "none", ""])

    for lang, row in judged.items():
        print(lang, " ".join(f"{k} {v:.4f}" if isinstance(v, float) else f"{k} {v}"
                             for k, v in row.items()))
    print("failed_deciding", failed)


if __name__ == "__main__":
    sys.exit(main())
