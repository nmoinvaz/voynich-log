"""Recount T988's paragraph lean from its stated rule. Usage: t1005_recount.py DL OUT STAGE"""

import json
import random
import re
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
DRAWS = 10_000


def words_first(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[%$]>", "", text)
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return [w for w in re.split(r"[.,\s]+", text) if re.fullmatch("[a-z]+", w)]


CLEAN = {"first": words_first}


def paragraphs(path, clean):
    """Return paragraphs as (language, [(line number, words)]), lines with no words left out."""
    out = []
    lang = None
    open_par = None
    for number, raw in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        if raw.startswith("#"):
            continue
        header = re.match(r"<(f\w+)>\s", raw)
        if header:
            found = re.search(r"\$L=(\w)", raw)
            lang = found.group(1) if found else None
            open_par = None
            continue
        locus = re.match(r"<f\w+\.\w+,(.)(\w\w)[^>]*>\s*(.*)$", raw)
        if not locus or lang not in ("A", "B") or not locus.group(2).startswith("P"):
            continue
        text = locus.group(3)
        if "<%>" in text:
            open_par = []
        if open_par is None:
            continue
        words = clean(text)
        if words:
            open_par.append((number, words))
        if "<$>" in text:
            out.append((lang, open_par))
            open_par = None
    return out


def kept(pars):
    """Drop first and last line, then first and last word of the rest; need two lines."""
    out = []
    for lang, lines in pars:
        body = [(number, words[1:-1]) for number, words in lines[1:-1]]
        if len(body) >= 2:
            out.append((lang, body))
    return out


def recount(path, clean, seed):
    pars = kept(paragraphs(path, clean))
    tokens = defaultdict(list)
    for j, (lang, lines) in enumerate(pars):
        n = len(lines)
        for k, (_, words) in enumerate(lines):
            position = Fraction(k, n - 1) - Fraction(1, 2)
            for word in words:
                tokens[lang, word].append((j, position))

    units = {}
    for key, occurrences in tokens.items():
        sums = defaultdict(Fraction)
        for j, position in occurrences:
            sums[j] += position
        if len(occurrences) >= 10 and len(sums) >= 5:
            units[key] = (len(occurrences), dict(sums))
    order = sorted(units)
    scored = [key for key in order if any(units[key][1].values())]

    z2 = []
    totals = []
    squares = []
    by_par = [[] for _ in pars]
    for i, key in enumerate(scored):
        sums = units[key][1]
        total = sum(sums.values())
        square = sum(s * s for s in sums.values())
        z2.append(total * total / square)
        totals.append(float(total))
        squares.append(float(square))
        for j, s in sorted(sums.items()):
            if s:
                by_par[j].append((i, float(s)))
    exact = sum(z2) / len(z2)
    observed = float(exact)

    rng = random.Random(seed)
    reached = 0
    null_sum = 0.0
    for _ in range(DRAWS):
        bits = rng.getrandbits(len(pars))
        flipped = [0.0] * len(scored)
        for j, entries in enumerate(by_par):
            if bits >> j & 1:
                for i, s in entries:
                    flipped[i] += s
        r = sum((t - 2 * f) ** 2 / q for t, f, q in zip(totals, flipped, squares)) / len(scored)
        null_sum += r
        reached += r >= observed - 1e-9

    return {
        "paragraphs": len(pars),
        "kept_lines": sum(len(lines) for _, lines in pars),
        "kept_words": sum(len(words) for _, lines in pars for _, words in lines),
        "units": len(units),
        "unit_tokens": sum(count for count, _ in units.values()),
        "units_without_z": len(units) - len(scored),
        "R": round(observed, 6),
        "R_exact_fraction_3dp": f"{float(round(exact, 3)):.3f}",
        "p": round((1 + reached) / (DRAWS + 1), 4),
        "draws_reaching_R": reached,
        "null_mean_R": round(null_sum / DRAWS, 4),
    }


def main():
    dl, out, stage = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
    result = {
        label: recount(dl / "ivtff" / name, CLEAN[stage], f"1005:{label}")
        for label, name in FILES.items()
    }
    text = json.dumps(result, indent=2) + "\n"
    out.mkdir(parents=True, exist_ok=True)
    (out / f"{stage}.json").write_text(text)
    sys.stdout.write(text)


if __name__ == "__main__":
    main()
