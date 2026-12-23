"""Recount T988's paragraph lean from its stated rule. Usage: t1005_recount.py DL OUT"""

import csv
import json
import random
import re
import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
DRAWS = 10_000
CLAIMED = {
    "ZL3b": {"paragraphs": 491, "kept_lines": 2441, "kept_words": 16751, "units": 284,
             "unit_tokens": 10696, "R": "1.121", "p": .067},
    "IT2a": {"paragraphs": 492, "kept_lines": 2408, "kept_words": 16142, "units": 285,
             "unit_tokens": 10178, "R": "1.101", "p": .103},
}

# the reviewed code's convention
JUDGED = {"comma_breaks": True, "alternative": 1, "drop": "", "only_a_to_z": False,
          "empty_line_marks": False}
# my choices, fixed in plan.md before any count
FIRST = JUDGED | {"drop": "'", "only_a_to_z": True, "empty_line_marks": True}
# one change from JUDGED each
STEPS = {
    "word with ? dropped": {"drop": "?"},
    "word with @nnn; dropped": {"drop": "@"},
    "word with an apostrophe dropped": {"drop": "'"},
    "comma joins the two halves": {"comma_breaks": False},
    "second reading of [a:b]": {"alternative": 2},
    "line with no words still opens or closes": {"empty_line_marks": True},
}


def split_words(text, rules):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<[-~]>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):([^:\]]*)[^\]]*\]", rf"\{rules['alternative']}", text)
    text = re.sub(r"[{}]", "", text)
    if "'" not in rules["drop"]:
        text = text.replace("'", "")
    words = re.split(r"[.\s,]+" if rules["comma_breaks"] else r"[.\s]+", text)
    if not rules["comma_breaks"]:
        words = [w.replace(",", "") for w in words]
    words = [w for w in words if w and not any(c in w for c in rules["drop"])]
    if rules["only_a_to_z"]:
        words = [w for w in words if re.fullmatch("[a-z]+", w)]
    return words


def paragraphs(path, rules):
    """Return paragraphs as (language, [(line number, words)]), lines with no words left out."""
    out = []
    lang = None
    open_par = None
    for number, raw in enumerate(path.read_text(encoding="ascii").split("\n"), 1):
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
        words = split_words(text, rules)
        if not words and not rules["empty_line_marks"]:
            continue
        if "<%>" in text:
            open_par = []
        if open_par is None:
            continue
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


def recount(pars, seed):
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
    scored = [key for key in sorted(units) if any(units[key][1].values())]

    z2, totals, squares = [], [], []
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
        "units_not_all_a_to_z": sorted(w for _, w in units if not re.fullmatch("[a-z]+", w)),
        "R": round(observed, 6),
        "R_exact_fraction_3dp": f"{float(round(exact, 3)):.3f}",
        "p": round((1 + reached) / (DRAWS + 1), 4),
        "draws_reaching_R": reached,
        "null_mean_R": round(null_sum / DRAWS, 4),
    }


def line_differences(claimed_pars, got_pars):
    """(line number, words under JUDGED, words under the other rules) for each kept line that differs."""
    a = {number: words for _, lines in claimed_pars for number, words in lines}
    b = {number: words for _, lines in got_pars for number, words in lines}
    return [(n, a.get(n), b.get(n)) for n in sorted(a.keys() | b.keys()) if a.get(n) != b.get(n)]


def passes(name, claimed, got):
    return abs(claimed - got) <= .01 if name == "p" else claimed == got


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    results = {"first": {}, "judged": {}}
    steps = {step: {} for step in STEPS}
    rows = []
    for label, name in FILES.items():
        path = dl / "ivtff" / name
        seed = f"1005:{label}"
        parsed = {stage: kept(paragraphs(path, rules))
                  for stage, rules in (("first", FIRST), ("judged", JUDGED))}
        for stage, pars in parsed.items():
            got = results[stage][label] = recount(pars, seed)
            differences = line_differences(parsed["judged"], pars)
            case = f"dl/ivtff/{name}:{differences[0][0]}" if differences else ""
            for check, claimed in CLAIMED[label].items():
                value = got["R_exact_fraction_3dp"] if check == "R" else got[check]
                ok = passes(check, claimed, value)
                rows.append([stage, label, check, claimed, value, "yes" if ok else "no",
                             "" if ok else case])
            for number, a, b in differences:
                rows.append([stage, label, "line_words", " ".join(a or []), " ".join(b or []), "no",
                             f"dl/ivtff/{name}:{number}"])
        for step, change in STEPS.items():
            pars = kept(paragraphs(path, JUDGED | change))
            got = recount(pars, seed)
            got["kept_lines_changed"] = len(line_differences(parsed["judged"], pars))
            del got["units_not_all_a_to_z"]
            steps[step][label] = got

    for stem, data in (("first", results["first"]), ("judged", results["judged"]), ("steps", steps)):
        (out / f"{stem}.json").write_text(json.dumps(data, indent=2) + "\n")
    with (out / "checks.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["run", "reading", "check", "claimed", "got", "pass", "case"])
        writer.writerows(rows)
    for stage, data in results.items():
        failed = [r for r in rows if r[0] == stage and r[2] != "line_words" and r[5] == "no"]
        print(stage, "failed checks:", len(failed))
        for label, got in data.items():
            print(" ", label, *(f"{k}={got[k]}" for k in ("paragraphs", "kept_lines", "kept_words",
                                                          "units", "unit_tokens", "R", "p")))


if __name__ == "__main__":
    main()
