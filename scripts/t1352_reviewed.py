#!/usr/bin/env python3
"""T1352: T204 recounted under the reviewed code's convention on the steps the plan left open.

Writes counts.json, checks.csv and unstated.csv into the given folder.
"""
import csv
import html
import json
import math
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.append(str(HERE))
import t1352_recount as first_pass  # noqa: E402

DL = first_pass.DL
DRAWS = 200
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")

# True takes the reviewed code's convention, False the first pass's.
REVIEWED = {"glyph_units": True, "odd_words": True, "breaks": True, "tilde": True,
            "empty_lines": True, "page_names": True, "latin_source": True, "apicius_text": True}


def words_of(text, use):
    text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".")
    if not use["tilde"]:
        text = text.replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    if use["odd_words"]:
        text = re.sub(r"\{([^}]*)\}", r"\1", text).replace(",", ".")
        words = [w for w in text.split(".") if re.fullmatch(r"[a-z]+", w)]
    else:
        text = re.sub(r"[{}']", "", re.sub(r"@\d+;", "*", text)).lower()
        words = [w for w in re.split(r"[.,\s]+", text) if w]
    if use["glyph_units"]:
        # the placeholder and ? of the first pass are single glyphs too
        unit = re.compile(GLYPH.pattern + r"|.")
        return [tuple(unit.findall(w)) for w in words]
    return [tuple(w) for w in words]


def voynich(language, use):
    paragraphs, current, open_page = [], None, None
    page_language = {}
    name = r"f\d+[rv]\d?" if use["page_names"] else r"f\w+"
    for raw in (DL / "ivtff/ZL3b-n.txt").read_text(encoding="utf-8").splitlines():
        head = re.match(rf"<({name})>\s.*\$L=([AB])", raw)
        if head:
            page_language[head[1]] = head[2]
            continue
        locus = re.match(rf"<({name})\.\d+,([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not locus:
            continue
        page, kind, text = locus.groups()
        words = words_of(text, use)
        kept = bool(words) or not use["empty_lines"]
        if page_language.get(page) != language:
            continue
        if use["breaks"]:
            if not kept:
                continue
            if "<%>" in text or kind == "@" or current is None or page != open_page:
                current = []
                paragraphs.append(current)
            open_page = page
            current.append(words)
            continue
        if page != open_page:
            current, open_page = None, page
        if "<%>" in text:
            current = []
            paragraphs.append(current)
        if current is None:
            continue
        if kept:
            current.append(words)
        if "<$>" in text:
            current = None
    return [[[w for w in line if not any("p" in g or "f" in g for g in w)] for line in p]
            for p in paragraphs if len(p) >= 3]


def latin(use):
    if not use["latin_source"]:
        return [[[tuple(w) for w in line] for line in p] for p in first_pass.latin()]
    raw = (DL / "bible/Latin.xml").read_text(encoding="utf-8")
    words = []
    for seg in re.findall(r"<seg(?:\s[^>]*)?>(.*?)</seg>", raw, flags=re.S):
        words += [tuple(w) for w in first_pass.letters(html.unescape(seg))]
        if len(words) >= 60000:
            break
    words = words[:60000]
    return [[words[i + j * 8:i + (j + 1) * 8] for j in range(5)]
            for i in range(0, len(words) - 40, 40)]


def apicius_first(paragraphs, use):
    if not use["apicius_text"]:
        mixed = first_pass.apicius_first([[["x"]] + p[1:] for p in paragraphs])
        return [[[tuple(w) for w in p[0]]] + p[1:] for p in mixed]
    words = []
    for f in sorted((DL / "apicius").glob("apicius*.shtml")):
        page = f.read_text(encoding="utf-8", errors="replace")
        for par in re.findall(r"<p[^>]*>(.*?)(?=<p|</body)", page, flags=re.S | re.I):
            text = re.sub(r"<[^>]*>", " ", par).strip()
            if re.match(r"^([IVXL]+|\d+)\.", text):
                continue
            found = re.findall(r"[a-z]+", text.lower())
            if len(found) >= 6:
                words += [tuple(w) for w in found]
    return [[[words[(i * 8 + j) % len(words)] for j in range(8)]] + p[1:]
            for i, p in enumerate(paragraphs)]


def datasets(use):
    base = latin(use)
    return {"latin": base, "apicius": apicius_first(base, use),
            "voynich_a": voynich("A", use), "voynich_b": voynich("B", use)}


def observed(paragraphs):
    first = first_pass.word_counts([w for p in paragraphs for w in p[0]])
    later = first_pass.word_counts([w for p in paragraphs for line in p[1:] for w in line])
    return first_pass.js_matched(first, later)


# table rows of results/t201_205.md: line, data set, null form, paragraphs, JS, null mean, p
TARGETS = [
    (39, "latin", "as_ruled", 1499, "0.0009", "0.0012", "0.990"),
    (40, "latin", "size_matched", 1499, "0.0009", "0.0012", "0.990"),
    (41, "apicius", "as_ruled", 1499, "0.0597", "0.0012", "0.005"),
    (42, "apicius", "size_matched", 1499, "0.0597", "0.0012", "0.005"),
    (43, "voynich_a", "as_ruled", 232, "0.0285", "0.0090", "0.005"),
    (44, "voynich_a", "size_matched", 232, "0.0285", "0.0101", "0.005"),
    (45, "voynich_b", "as_ruled", 417, "0.0198", "0.0055", "0.005"),
    (46, "voynich_b", "size_matched", 417, "0.0198", "0.0059", "0.005"),
]
# F206 key_numbers, findings.csv line 207: data set, null form, field, printed value
F206 = [
    ("voynich_a", "as_ruled", "js", "0.0285"), ("voynich_a", "as_ruled", "null_mean", "0.0090"),
    ("voynich_b", "as_ruled", "js", "0.0198"), ("voynich_b", "as_ruled", "null_mean", "0.0055"),
    ("voynich_a", "as_ruled", "p", "0.005"), ("voynich_b", "as_ruled", "p", "0.005"),
    ("voynich_a", "size_matched", "null_mean", "0.0101"),
    ("voynich_b", "size_matched", "null_mean", "0.0059"),
    ("latin", "as_ruled", "js", "0.0009"), ("latin", "as_ruled", "null_mean", "0.0012"),
    ("latin", "as_ruled", "p", "0.990"), ("apicius", "as_ruled", "js", "0.0597"),
    ("apicius", "as_ruled", "p", "0.005"),
]


def compare(result, name, form, field, printed):
    row, null = result[name], result[name][form]
    digits = len(printed.split(".")[1])
    half = 0.5 * 10 ** -digits
    if field == "js":
        own = row["js"]
        return f"{own:.{digits}f}", "exact", f"{own:.{digits}f}" == printed
    if field == "null_mean":
        own = null["null_mean"]
        tol = 4 * math.sqrt(2) * null["null_sd"] / math.sqrt(DRAWS) + half
    else:
        own = null["p"]
        floor = 1 / (DRAWS + 1)
        if printed == "0.005":
            return f"{own:.4f}", "floor 1/201", own == floor
        tol = 4 * math.sqrt(2) * math.sqrt(own * (1 - own) / DRAWS) + half
    return f"{own:.6f}", f"{tol:.6f}", abs(own - float(printed)) <= tol


def reviewed_seed_p(paragraphs, seed=4):
    """p on the reviewed code's null seed. Latin lines are all 8 words, so the size cut is empty."""
    later = first_pass.word_counts([w for p in paragraphs for line in p[1:] for w in line])
    real = observed(paragraphs)
    rng = random.Random(seed)
    above = 0
    for _ in range(DRAWS):
        counts = first_pass.word_counts(
            [w for p in paragraphs for w in p[rng.randrange(1, len(p))]])
        rest = later.copy()
        rest.subtract(counts)
        above += first_pass.js_matched(counts, rest) >= real
    return (1 + above) / (DRAWS + 1)


def checks(result, seeded):
    out = []
    for line, name, form, n, js, mean, p in TARGETS:
        where = f"results/t201_205.md:{line}"
        own_n = result[name]["paragraphs"]
        out.append([where, f"{name} {form} paragraphs", n, own_n, "exact", own_n == n])
        for field, printed in (("js", js), ("null_mean", mean), ("p", p)):
            out.append([where, f"{name} {form} {field}", printed,
                        *compare(result, name, form, field, printed)])
    for name, form, field, printed in F206:
        out.append(["findings.csv:207", f"F206 {name} {form} {field}", printed,
                    *compare(result, name, form, field, printed)])
    for where in ("results/t201_205.md:39", "results/t201_205.md:40", "findings.csv:207"):
        out.append([where, "latin p on reviewed seed 4", "0.990", f"{seeded:.3f}", "exact",
                    f"{seeded:.3f}" == "0.990"])
    for name, form, *_ in [t[1:3] for t in TARGETS]:
        p = result[name][form]["p"]
        passes = p >= 0.05 if name == "latin" else p < 0.01
        want = "p >= 0.05" if name == "latin" else "p < 0.01"
        out.append(["tasks.csv:205", f"call {name} {form}", want, f"{p:.4f}", "call", passes])
    return out


STEPS = {
    "glyph_units": ("what a glyph is", "each EVA letter",
                    "ch, sh, cth, ckh, cph, cfh are single glyphs (pairs and word length)"),
    "odd_words": ("words with ?, @nnn;, apostrophes or capitals", "kept",
                  "word dropped unless all a-z"),
    "breaks": ("paragraph breaks", "from <%> to <$>",
               "new at <%>, an @ locus or a new page; <$> ignored"),
    "tilde": ("<~> in a line", "splits words", "removed, joining the words"),
    "empty_lines": ("lines with no usable word", "counted as lines", "dropped before the 3-line rule"),
    "page_names": ("pages read", "all f pages, fRos included", "f<number><r|v> only"),
    "latin_source": ("Latin paragraphs", "one per Vulgate chapter, 8-word lines",
                     "first 60,000 Vulgate words, 5 lines of 8 words"),
    "apicius_text": ("Apicius text", "all text outside head and script",
                     "unnumbered <p> paragraphs of 6 or more words"),
}


def unstated(result, seeded):
    rows = []
    for key, (step, mine, theirs) in STEPS.items():
        other = datasets({**REVIEWED, key: False})
        effects = []
        for name, paragraphs in other.items():
            n, js = len(paragraphs), observed(paragraphs)
            was_n, was_js = result[name]["paragraphs"], result[name]["js"]
            if n != was_n or js != was_js:
                effects.append(f"{name} paragraphs {was_n} -> {n}, JS {was_js:.4f} -> {js:.4f}")
        rows.append([step, theirs, mine, "; ".join(effects) or "none"])
    rows.append(["null seed", "random.Random(4), size cut on random.Random(5)",
                 "random.Random('1352:<row>')",
                 f"latin p {result['latin']['as_ruled']['p']:.3f} on own seed, {seeded:.3f} on seed 4"])
    return rows


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


def main():
    folder = Path(sys.argv[1])
    folder.mkdir(parents=True, exist_ok=True)
    result = {name: first_pass.measure(p, DRAWS, f"1352:{name}")
              for name, p in datasets(REVIEWED).items()}
    (folder / "counts.json").write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    seeded = reviewed_seed_p(latin(REVIEWED))
    found = checks(result, seeded)
    write_csv(folder / "checks.csv", ["where", "name", "T204", "recount", "tolerance", "pass"], found)
    write_csv(folder / "unstated.csv",
              ["step", "reviewed_code", "first_pass", "effect_of_first_pass_choice"],
              unstated(result, seeded))
    failed = [row for row in found if not row[-1]]
    print(f"{len(found) - len(failed)} of {len(found)} checks pass")
    for row in failed:
        print("FAIL", row)


if __name__ == "__main__":
    main()
