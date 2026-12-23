"""Independent recount of T168.

Usage: t1367_recount.py DATA_DIR OUT_DIR
CODE holds the reviewed code's convention for each step the report leaves unstated. BLIND is the
first pass. unstated.csv undoes one CODE convention at a time.
"""
import csv
import ctypes
import json
import math
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

CODE = {"pages": "quire", "paragraphs": "start_marks", "tilde": "join", "apostrophe": "drop_word",
        "comma": "split", "braces": "keep", "empty_lines": "drop", "candidate_min_words": 2,
        "other_min_words": 2, "glyphs": "units", "others": "all", "other_last_word": "removed",
        "change": "ratio_of_means", "sides": 2}
BLIND = dict(CODE, pages="all", paragraphs="open_close", tilde="split", apostrophe="remove",
             candidate_min_words=1, other_min_words=1)
VARIANTS = [
    ("pages", "all", "Pages f<n>r/v only, so fRos is skipped"),
    ("paragraphs", "open_close", "A paragraph opens at <%>, an @ locus or a new page; <$> is ignored"),
    ("tilde", "split", "<~> is removed, joining the words on both sides"),
    ("apostrophe", "remove", "A word with an apostrophe is dropped"),
    ("comma", "join", "A comma splits words"),
    ("braces", "delete", "Letters inside {...} are kept"),
    ("empty_lines", "keep", "A line with no readable word is dropped before paragraphs are built"),
    ("candidate_min_words", 1, "A candidate line needs at least two words"),
    ("other_min_words", 1, "A comparison line needs at least two words"),
    ("glyphs", "letters", "cth ckh cph cfh ch sh are one glyph each"),
    ("others", "not_lone", "Comparison lines include other lines that end in a one-glyph word"),
    ("other_last_word", "kept", "Comparison lines are counted without their last word"),
    ("change", "mean_of_ratios", "Change is mean glyphs before over mean comparison, minus 1"),
    ("sides", 1, "The sign-flip p is two-sided"),
]
UNITS = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LETTERS = re.compile(r"[a-z]")
LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),([@+*=~&/!]?)P\w?>\s*(.*)$")
PAGE = re.compile(r"^<(f[^.>]+)>\s*<!(.*)>")
QUIRE_PAGE = re.compile(r"f\d+[rv]\d?")
DRAWS, SEED = 20000, 1367


def words_of(text, conv):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
    text = text.replace("<->", ".")
    if conv["tilde"] == "split":
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\{([^}]*)\}", r"\1" if conv["braces"] == "keep" else "", text)
    if conv["apostrophe"] == "remove":
        text = text.replace("'", "")
    text = text.replace(",", "." if conv["comma"] == "split" else "")
    return [w for w in (part.strip() for part in text.split(".")) if re.fullmatch(r"[a-z]+", w)]


def read_lines(path, conv):
    lang = {}
    with open(path, encoding="utf-8") as handle:
        for number, raw in enumerate(handle, 1):
            raw = raw.rstrip("\r\n")
            head = PAGE.match(raw)
            if head:
                found = re.search(r"\$L=([AB])", head.group(2))
                if found and (conv["pages"] == "all" or QUIRE_PAGE.fullmatch(head.group(1))):
                    lang[head.group(1)] = found.group(1)
                continue
            locus = LOCUS.match(raw)
            if not locus or locus.group(1) not in lang:
                continue
            page, unit, marker, text = locus.groups()
            yield {"lang": lang[page], "page": page, "locus": f"{page}.{unit}", "number": number,
                   "at": marker == "@", "open": "<%>" in text, "close": "<$>" in text,
                   "words": words_of(text, conv)}


def paragraphs(path, lang, conv):
    out, current, page = [], None, None
    for line in read_lines(path, conv):
        if line["lang"] != lang or (conv["empty_lines"] == "drop" and not line["words"]):
            continue
        if line["page"] != page:
            current, page = None, line["page"]
        if conv["paragraphs"] == "start_marks":
            if current is None or line["open"] or line["at"]:
                current = []
                out.append(current)
            current.append(line)
        else:
            if line["open"]:
                current = []
                out.append(current)
            if current is not None:
                current.append(line)
                if line["close"]:
                    current = None
    return out


def count(words, conv):
    pattern = UNITS if conv["glyphs"] == "units" else LETTERS
    return sum(len(pattern.findall(w)) for w in words)


def candidates(path, lang, conv):
    rows, tally = [], {"lone_lines": 0, "one_word": 0, "no_other_line": 0}
    for para in paragraphs(path, lang, conv):
        body = para[:-1]
        for line in body:
            words = line["words"]
            if not words or count(words[-1:], conv) != 1:
                continue
            tally["lone_lines"] += 1
            if len(words) < conv["candidate_min_words"]:
                tally["one_word"] += 1
                continue
            others = [o["words"] for o in body
                      if o is not line and len(o["words"]) >= conv["other_min_words"]]
            if conv["others"] == "not_lone":
                others = [w for w in others if not w or count(w[-1:], conv) != 1]
            if not others:
                tally["no_other_line"] += 1
                continue
            if conv["other_last_word"] == "removed":
                others = [w[:-1] for w in others]
            other = Fraction(sum(count(w, conv) for w in others), len(others))
            rows.append({"number": line["number"], "locus": line["locus"],
                         "before": count(words[:-1], conv), "other": other})
    return rows, tally


def sign_flip(diffs, draws, seed, sides):
    """Count flips at least as extreme as the observed sum, in exact integer arithmetic."""
    scale = math.lcm(*(d.denominator for d in diffs))
    ints = [int(d * scale) for d in diffs]
    total = sum(ints)
    rng = random.Random(seed)
    hits = 0
    for _ in range(draws):
        bits = rng.getrandbits(len(ints))
        flipped = 2 * sum(v for i, v in enumerate(ints) if bits >> i & 1) - total
        if sides == 2:
            hits += abs(flipped) >= abs(total)
        else:
            hits += flipped >= total if total >= 0 else flipped <= total
    return hits


def reviewed_stream(diffs, sides):
    """The reviewed code's draws (seed 1, 2,000, float sums) beside an exact recheck of each one."""
    rng = random.Random(1)
    floats = [float(d) for d in diffs]
    real, exact = sum(floats) / len(floats), sum(diffs)
    hits = exact_hits = disagree = 0
    for _ in range(2000):
        signs = [rng.choice((1, -1)) for _ in diffs]
        value = sum(v * s for v, s in zip(floats, signs)) / len(floats)
        flipped = sum(d if s == 1 else -d for d, s in zip(diffs, signs))
        a = abs(value) >= abs(real) if sides == 2 else value >= real
        b = abs(flipped) >= abs(exact) if sides == 2 else flipped >= exact
        hits, exact_hits, disagree = hits + a, exact_hits + b, disagree + (a != b)
    return {"hits": hits, "exact_hits": exact_hits, "disagreements": disagree,
            "p": (hits + 1) / 2001}


def summary(rows, lang, conv, stream):
    before = Fraction(sum(r["before"] for r in rows), len(rows))
    other = sum(r["other"] for r in rows) / len(rows)
    if conv["change"] == "ratio_of_means":
        change = before / other - 1
    else:
        usable = [r for r in rows if r["other"]]
        change = sum(r["before"] / r["other"] for r in usable) / len(usable) - 1
    diffs = [r["before"] - r["other"] for r in rows]
    hits = sign_flip(diffs, DRAWS, f"{SEED}:{lang}", conv["sides"])
    out = {"lines": len(rows), "before_exact": str(before), "other_exact": str(other),
           "change_exact": str(change), "before": float(before), "other": float(other),
           "change_pct": float(100 * change), "hits": hits, "draws": DRAWS,
           "p": (hits + 1) / (DRAWS + 1)}
    if stream:
        out["reviewed_stream"] = reviewed_stream(diffs, conv["sides"])
    return out


def run(path, conv, stream=False):
    result, rows = {}, {}
    for lang in "AB":
        rows[lang], tally = candidates(path, lang, conv)
        result[lang] = summary(rows[lang], lang, conv, stream)
        result[lang].update(tally)
    return result, rows


def paragraph_gap(path):
    """Paragraphs that differ between the start-mark rule and the <%>..<$> rule."""
    out = {}
    for lang in "AB":
        shapes = []
        for rule in ("start_marks", "open_close"):
            paras = paragraphs(path, lang, dict(CODE, paragraphs=rule))
            shapes.append({tuple(line["number"] for line in p) for p in paras})
        out[lang] = {"start_marks": len(shapes[0]), "open_close": len(shapes[1]),
                     "only_start_marks": len(shapes[0] - shapes[1]),
                     "first_lines_only_start_marks": sorted(p[0] for p in shapes[0] - shapes[1])}
    return out


def low_priority():
    if sys.platform == "win32":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)


def write_json(path, value):
    with open(path, "w", newline="\n") as handle:
        json.dump(value, handle, indent=1, sort_keys=True)
        handle.write("\n")


def main(data, out):
    low_priority()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    path = Path(data) / "ZL3b-n.txt"
    result, rows = run(path, CODE, stream=True)
    write_json(out / "recount.json", result)
    write_json(out / "paragraphs.json", paragraph_gap(path))
    with open(out / "lines.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["language", "file_line", "locus", "glyphs_before", "comparison"])
        for lang in rows:
            for r in rows[lang]:
                writer.writerow([lang, r["number"], r["locus"], r["before"], r["other"]])
    with open(out / "unstated.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["step", "code_reading", "undone_to", "language", "lines", "before", "other",
                         "change_pct", "p"])
        variants = [("(none)", "", "All code conventions", CODE)]
        variants += [(k, text, v, dict(CODE, **{k: v})) for k, v, text in VARIANTS]
        variants.append(("(all)", "", "Blind first pass", BLIND))
        for step, text, value, conv in variants:
            got = run(path, conv)[0]
            for lang, r in got.items():
                writer.writerow([step, text, value, lang, r["lines"], "%.4f" % r["before"],
                                 "%.4f" % r["other"], "%+.4f" % r["change_pct"], "%.6f" % r["p"]])
    for lang, r in result.items():
        print(lang, r["lines"], "%.4f %.4f %+.4f%% p=%.6f" % (
            r["before"], r["other"], r["change_pct"], r["p"]), r["reviewed_stream"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
