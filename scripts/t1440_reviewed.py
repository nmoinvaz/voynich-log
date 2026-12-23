import csv
import math
import os
import random
import re
import statistics
import sys

ZL = os.path.expanduser("~/Source/voynich-log/dl/ivtff/ZL3b-n.txt")
MACER = os.path.expanduser(
    "~/Source/voynich-research/research/2026-11-18-opcheor-paralleles/latin/vers.tsv")
REPORT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fold_result.md")
FOLDS = ("F1", "F2", "F3", "F4")
FIELDS = ("pairs", "mirror", "distance", "position", "diff", "pct1")
TEXTS = {"Voynich (ZL, paragraph text)": "voynich", "Latin (Macer, plain)": "latin",
         "Latin + 15% planted mirrors": "planted"}
RERUNS = 200
RESAMPLES = 1000
RATE = 0.15
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")


# A word is a tuple of glyphs, or None when it holds anything but a-z.
def voynich(keep_braced=False, glyph=GLYPH, keep_odd=False, page=r"f\d+[rv]\d?"):
    pages = {}
    with open(ZL, encoding="utf-8") as handle:
        for raw in handle:
            found = re.match(rf"<({page})\.\d+,[@+*=~&]?(P\w?)>\s*(.*)", raw)
            if not found:
                continue
            text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", found.group(3)).replace("<->", ".")
            if keep_braced:
                text = re.sub(r"\{([^}]*)\}", lambda m: re.sub(r"[^a-z]", "", m[1]), text)
                text = re.sub(r"<[^>]*>", "", text)
            else:
                text = re.sub(r"<[^>]*>|\{[^}]*\}", "", text)
            words = [w for w in re.split(r"[.,]", text.rstrip()) if w]
            if keep_odd:
                words = [w for w in (re.sub(r"[^a-z]", "", w) for w in words) if w]
            words = [tuple(glyph.findall(w)) if re.fullmatch(r"[a-z]+", w) else None
                     for w in words]
            if words:
                pages.setdefault(found.group(1), []).append(words)
    return list(pages.values())


def macer():
    pages = {}
    with open(MACER, encoding="utf-8") as handle:
        next(handle)
        for raw in handle:
            cells = raw.rstrip("\n").split("\t")
            text = cells[-1].lower().replace("v", "u").replace("j", "i")
            words = [tuple(w) for w in re.sub(r"[^a-z ]", " ", text).split()]
            if words:
                pages.setdefault(cells[0], []).append(words)
    return list(pages.values())


def plant(pages, rng):
    out = []
    for page in pages:
        lines = [list(line) for line in page]
        for line in lines:
            for at, word in enumerate(line):
                if len(word) >= 4 and rng.random() < RATE:
                    k = rng.randrange(len(word) // 2)
                    glyphs = list(word)
                    glyphs[-1 - k] = glyphs[k]
                    line[at] = tuple(glyphs)
            if len(line) >= 3 and rng.random() < RATE:
                i = rng.randrange(len(line) // 2)
                line[-1 - i] = line[i]
            total = sum(map(len, line))
            if total >= 4 and rng.random() < RATE:
                p = rng.randrange(total // 2)
                flat = [g for word in line for g in word]
                flat[total - 1 - p] = flat[p]
                start = 0
                for at, word in enumerate(line):
                    line[at] = tuple(flat[start:start + len(word)])
                    start += len(word)
        if len(lines) >= 3 and rng.random() < RATE:
            j = rng.randrange(len(lines) // 2)
            lines[-1 - j].append(rng.choice(lines[j]))
        out.append(lines)
    return out


def same(a, b):
    return None if a is None or b is None else a == b


def jaccard(a, b):
    a, b = {w for w in a if w}, {w for w in b if w}
    return len(a & b) / len(a | b) if a | b else None


def page_units(page, fold):
    if fold == "F1":
        return [word for line in page for word in line if word]
    if fold == "F2":
        return page
    if fold == "F3":
        return [[g for word in line if word for g in word] for line in page]
    return [page]


def page_sums(units, others, sim, equal_length):
    """Hits and counts of the mirror pairs, the distance null and the position null."""
    sums = [0, 0, 0, 0, 0, 0]

    def add(slot, value):
        if value is not None:
            sums[slot] += value
            sums[slot + 1] += 1

    for unit in units:
        n = len(unit)
        for k in range(n // 2):
            j = n - 1 - k
            add(0, sim(unit[k], unit[j]))
            for a in range(n - (j - k)):
                if a != k:
                    add(2, sim(unit[a], unit[a + j - k]))
            for other in others:
                if other is not unit and len(other) > k and (not equal_length or len(other) == n):
                    add(4, sim(unit[k], other[len(other) - 1 - k]))
    return sums


def tally(pages, fold):
    out = []
    for number, page in enumerate(pages):
        units = page_units(page, fold)
        others = [pages[(number + 1) % len(pages)]] if fold == "F4" else units
        out.append(page_sums(units, others, jaccard if fold == "F4" else same, fold == "F1"))
    return [list(column) for column in zip(*out)]


def difference(totals):
    hits, pairs, dsum, dcount, psum, pcount = totals
    return hits / pairs - max(dsum / dcount, psum / pcount)


def measure(columns, rng):
    totals = [sum(column) for column in columns]
    hits, pairs, dsum, dcount, psum, pcount = totals
    everyone = range(len(columns[0]))
    getters = [column.__getitem__ for column in columns]
    boot = []
    for _ in range(RESAMPLES):
        picked = rng.choices(everyone, k=len(everyone))
        boot.append(difference([sum(map(get, picked)) for get in getters]))
    boot.sort()
    return {"pairs": pairs, "mirror": hits / pairs, "distance": dsum / dcount,
            "position": psum / pcount, "diff": difference(totals),
            "pct1": boot[RESAMPLES // 100]}


def recount(latin):
    """(text, fold) to field to (mean, sd) over the reruns."""
    plain = {("voynich", f): tally(voynich(), f) for f in FOLDS}
    plain.update({("voynich_braces_kept", f): tally(voynich(True), f) for f in FOLDS})
    plain.update({("latin", f): tally(latin, f) for f in FOLDS})
    runs = {key: [] for key in plain}
    runs.update({("planted", f): [] for f in FOLDS})
    for k in range(RERUNS):
        planted = plant(latin, random.Random(f"t1440 plant {k}"))
        for key in runs:
            columns = tally(planted, key[1]) if key[0] == "planted" else plain[key]
            runs[key].append(measure(columns, random.Random(f"t1440 {key[0]} {key[1]} {k}")))
    out = {}
    for key, results in runs.items():
        out[key] = {}
        for field in FIELDS:
            values = [r[field] for r in results]
            out[key][field] = (statistics.fmean(values), statistics.stdev(values))
    return out


def report_rows():
    with open(REPORT, encoding="utf-8") as handle:
        for number, raw in enumerate(handle, 1):
            cells = [c.strip() for c in raw.strip().strip("|").split("|")]
            if len(cells) == 9 and cells[1] in TEXTS:
                values = dict(zip(FIELDS, map(float, cells[2:8])))
                yield number, TEXTS[cells[1]], cells[0].split()[0], values, cells[8]


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    result = recount(macer())
    with open(os.path.join(out, "values.csv"), "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["text", "fold", "field", "mean", "sd"])
        for (text, fold), fields in result.items():
            for field, (mean, sd) in fields.items():
                writer.writerow([text, fold, field, f"{mean:.6f}", f"{sd:.6f}"])
    failed, calls, failed_strict = [], {}, 0
    with open(os.path.join(out, "checks.csv"), "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["name", "T672", "recount", "tolerance", "pass", "kind", "deciding",
                         "strict_tolerance", "strict_pass", "where"])
        for line, text, fold, target, call in report_rows():
            deciding = "no" if fold == "F4" else "yes"
            where = f"scripts/fold_result.md:{line}"
            for field in FIELDS:
                mean, sd = result[text, fold][field]
                drawn = text == "planted" or field == "pct1"
                half = 0.5 if field == "pairs" else 0.00005
                digits = 0 if field == "pairs" else 4
                if drawn:
                    tolerance = 4 * sd * math.sqrt(2) + half
                    strict = 4 * sd * math.sqrt(1 + 1 / RERUNS) + half
                    ok = abs(target[field] - mean) <= tolerance
                    ok_strict = abs(target[field] - mean) <= strict
                    shown = f"{mean:.{digits + 2}f}"
                else:
                    tolerance = strict = 0.0
                    ok = ok_strict = float(f"{mean:.{digits}f}") == target[field]
                    shown = f"{mean:.{digits}f}"
                name = f"{text} {fold} {field}"
                writer.writerow([name, f"{target[field]:.{digits}f}", shown, f"{tolerance:.6f}",
                                 "yes" if ok else "no", "draw" if drawn else "exact", deciding,
                                 f"{strict:.6f}", "yes" if ok_strict else "no", where])
                if deciding == "yes":
                    failed += [] if ok else [name]
                    failed_strict += not ok_strict
            mine = "yes" if result[text, fold]["pct1"][0] > 0 else "no"
            calls[text, fold] = mine
            writer.writerow([f"{text} {fold} pattern", call, mine, "", "yes" if mine == call else "no",
                             "call", deciding, "", "yes" if mine == call else "no", where])
            if deciding == "yes" and mine != call:
                failed.append(f"{text} {fold} pattern")
                failed_strict += 1
        for fold in FOLDS:
            passed = "pass" if (calls["planted", fold], calls["latin", fold]) == ("yes", "no") \
                else "fail"
            logged = "fail" if fold == "F4" else "pass"
            writer.writerow([f"control {fold}", logged, passed, "",
                             "yes" if passed == logged else "no", "call",
                             "no" if fold == "F4" else "yes", "",
                             "yes" if passed == logged else "no",
                             "findings.csv:752" if fold == "F4" else "findings.csv:751"])
            if fold != "F4" and passed != logged:
                failed.append(f"control {fold}")
                failed_strict += 1
    print("deciding failures:", len(failed), failed)
    print("deciding failures under the strict tolerance:", failed_strict)


if __name__ == "__main__":
    main()
