#!/usr/bin/env python3
"""Recount of T357 under the reviewed code's conventions: checks.csv and the effect of each
step the plan leaves unstated. Written fresh; imports only the blind pass's statistics."""
import csv
import math
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import t1337_recount as blind  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
LOCUS = re.compile(r"^<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")

STEPS = {
    "parse": "lines, paragraphs, words and gaps as T328's lines()",
    "nogap": "body-word rows use only lines without a drawing gap",
    "skipfirst": "body-word rows leave out the first word of the lower line",
    "cover": "straight above = upper word whose glyph span covers the lower word's start",
    "shift": "half a line right = (start + width//2) mod (width+1), then cover",
    "gapfirst": "post-gap pairs use only the first gap of each line",
    "globalclass": "parity class from the line's index in the whole file",
    "wordfifth": "whole-word and two-lines-above rows use stratum (page, fifth)",
    "other": "two-up and other-line rows: only where lines i-1 and i are both gap-free; other line gap-free",
}
ALL = frozenset(STEPS)


def lines_reviewed(name):
    lang, out = set(), []
    for raw in (blind.DATA / name).read_text(encoding="utf-8").splitlines():
        head = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=[AB]", raw)
        if head:
            lang.add(head[1])
            continue
        m = LOCUS.match(raw)
        if not m or m[1] not in lang:
            continue
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in text or m[3] == "@", "<$>" in text
        text = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", text)).replace(",", ".")
        words, gap = [], False
        for piece in text.split("."):
            if piece == "GAP":
                gap = True
            elif re.fullmatch(r"[a-z]+", piece):
                words.append((GLYPH.findall(piece), gap and bool(words)))
                gap = False
        if words:
            out.append({"page": m[1], "words": words, "start": start, "end": end})
    return out


def lines_blind(name):
    out, previous = [], None
    for line in blind.parse(name):
        words = [(blind.GLYPH.findall(w["text"]), w["gap"] and k > 0) for k, w in enumerate(line["words"])]
        new = line["para"] != previous
        if new and out:
            out[-1]["end"] = True
        previous = line["para"]
        out.append({"page": line["page"], "words": words, "start": new, "end": False,
                    "index": line["index"]})
    return out


def prepare(name, steps):
    lines = lines_reviewed(name) if "parse" in steps else lines_blind(name)
    counts = defaultdict(int)
    for n, line in enumerate(lines):
        offsets, x = [], 0
        for glyphs, _ in line["words"]:
            offsets.append(x)
            x += len(glyphs) + 1
        line["off"], line["width"] = offsets, x - 1
        line["split"] = any(g for _, g in line["words"])
        line["cls_index"] = n if "globalclass" in steps else counts[line["page"]]
        counts[line["page"]] += 1
    return lines


def joined(lines, i, j):
    return all(lines[k]["page"] == lines[j]["page"] for k in range(i, j + 1)) and not any(
        lines[k]["start"] for k in range(i + 1, j + 1)) and not any(
        lines[k]["end"] for k in range(i, j))


def above(up, low, k, steps):
    if "cover" in steps:
        return max(c for c, x in enumerate(up["off"]) if c == 0 or x <= low["off"][k])
    centre = low["off"][k] + len(low["words"][k][0]) / 2
    return min(range(len(up["words"])),
               key=lambda c: (abs(up["off"][c] + len(up["words"][c][0]) / 2 - centre), c))


def collect(lines, steps):
    out = defaultdict(list)
    by_page = defaultdict(list)
    for i, line in enumerate(lines):
        if not ("nogap" in steps and line["split"]):
            by_page[line["page"]].append(i)
    pick = random.Random(357)
    first_word = 1 if "skipfirst" in steps else 0

    def usable(line):
        return not ("nogap" in steps and line["split"])

    def add(row, low, up, cls, k, c, stratum_fifth):
        start = low["off"][k]
        part = min(4, 5 * start // max(low["width"], 1)) if stratum_fifth else 0
        a, b = low["words"][k][0], up["words"][c][0]
        out[row].append((low["page"], cls, part,
                         {"first": a[0], "whole": tuple(a)}, {"first": b[0], "whole": tuple(b)}))

    def shifted_rows(row, up, low, cls, d, stratum_fifth):
        for k in range(first_word, len(low["words"])):
            c = above(up, low, k, steps) + d
            if 0 <= c < len(up["words"]):
                add(row, low, up, cls, k, c, stratum_fifth)

    for i in range(1, len(lines)):
        up, low = lines[i - 1], lines[i]
        if not joined(lines, i - 1, i):
            continue
        cls = low["cls_index"] % 2
        add("open", low, up, cls, 0, 0, False)
        gaps_up = [k for k, (_, g) in enumerate(up["words"]) if g]
        gaps_low = [k for k, (_, g) in enumerate(low["words"]) if g]
        if "gapfirst" in steps:
            gaps_up, gaps_low = gaps_up[:1], gaps_low[:1]
        for c, k in zip(gaps_up, gaps_low):
            add("gap", low, up, cls, k, c, False)
        both = usable(up) and usable(low)
        if both:
            for k in range(first_word, len(low["words"])):
                add("above", low, up, cls, k, above(up, low, k, steps), False)
                if k < len(up["words"]):
                    add("index", low, up, cls, k, k, False)
                if "shift" in steps:
                    at = (low["off"][k] + up["width"] // 2) % (up["width"] + 1)
                    c = max(c for c, x in enumerate(up["off"]) if c == 0 or x <= at)
                else:
                    centre = low["off"][k] + len(low["words"][k][0]) / 2
                    at = (centre + up["width"] / 2) % up["width"]
                    c = min(range(len(up["words"])),
                            key=lambda c: (abs(up["off"][c] + len(up["words"][c][0]) / 2 - at), c))
                add("half", low, up, cls, k, c, False)
            for d in (-2, -1, 0, 1, 2):
                shifted_rows(f"d{d:+d}", up, low, cls, d, True)
            shifted_rows("whole", up, low, cls, 0, "wordfifth" in steps)
            shifted_rows("whole_right", up, low, cls, 1, "wordfifth" in steps)
        if both or ("other" not in steps and usable(low)):
            if i >= 2 and joined(lines, i - 2, i) and usable(lines[i - 2]):
                shifted_rows("whole_two", lines[i - 2], low, (low["cls_index"] // 2) % 2, 0,
                             "wordfifth" in steps)
            far = [j for j in by_page[low["page"]]
                   if abs(j - i) > 1 and (lines[j]["cls_index"] - low["cls_index"]) % 2]
            if far:
                shifted_rows("whole_other", lines[pick.choice(far)], low, cls, 0, "wordfifth" in steps)
    return out


FIRST = ["open", "gap", "above", "index", "half", "d-2", "d-1", "d+0", "d+1", "d+2"]
WORD = ["whole", "whole_right", "whole_two", "whole_other"]
SEED = (dict.fromkeys(["open", "gap", "above", "index", "half"], 348)
        | dict.fromkeys(FIRST[5:], 355) | dict.fromkeys(WORD, 356))
LABEL = {
    "Line openings": "open", "Post-gap openings": "gap", "Word straight above (page null)": "above",
    "Same word index": "index", "Half a line to the right": "half",
    **{f"d = {d:+d} (page and fifth-of-line null)": f"d{d:+d}" for d in (-2, -1, 0, 1, 2)},
    "Line above": "whole", "Line above, one word right": "whole_right",
    "Two lines above": "whole_two", "Other line of the page, not adjacent": "whole_other",
}


def run_row(found, row, mi=False):
    field = "whole" if row in WORD else "first"
    by_fifth = any(p[2] for p in found)
    return blind.test(found, field, by_fifth, mi, SEED[row])


def halves(lines, seed):
    pages = sorted({l["page"] for l in lines})
    random.Random(seed).shuffle(pages)
    return [{p for i, p in enumerate(pages) if i % 2 == x} for x in (0, 1)]


def own_se(result, key):
    if key == "OE":
        return result["OE"] * result["sd"] / result["E"] / math.sqrt(blind.PERMS)
    return math.sqrt((1 + result[key] ** 2 / 2) / blind.PERMS)


def targets(source):
    """(row, part, key, printed text, file:line) from the reviewed report."""
    path = f"results/t357_{source}.md"
    for number, line in enumerate((ROOT / path).read_text().splitlines(), 1):
        where = f"{path}:{number}"
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("|") and cells[0] in LABEL:
            row = LABEL[cells[0]]
            for key, text in zip(("n", "OE", "z"), cells[1:4]):
                yield row, "all", key, text, where
            for part, cell in zip(("half1", "half2"), cells[4:6]):
                for key, text in zip(("OE", "z"), cell.split(",")):
                    yield row, part, key, text.strip(), where
        m = re.search(r"line openings (-?[\d.]+), post-gap openings (-?[\d.]+)\.", line)
        if m:
            yield "open", "all", "MIz", m[1], where
            yield "gap", "all", "MIz", m[2], where


F353 = {
    "ZL3b-n": [("open", "OE", ".56"), ("open", "z", "-11.3"), ("gap", "OE", ".88"),
               ("gap", "z", "-1.6"), ("gap", "MIz", "1.80"), ("above", "OE", "1.13"),
               ("above", "z", "8.9"), ("d+0", "OE", "1.10"), ("d+0", "z", "6.9"),
               ("d-2", "OE", "1.01"), ("d-1", "OE", "1.04"), ("d+1", "OE", "1.04"),
               ("d+2", "OE", "1.07"), ("whole", "OE", "1.44"), ("whole", "z", "6.6"),
               ("whole_two", "OE", "1.28"), ("whole_other", "OE", ".99")],
    "IT2a-n": [("open", "OE", ".54"), ("gap", "OE", ".86"), ("d+0", "OE", "1.10"),
               ("d+0", "z", "7.5"), ("whole", "OE", "1.37")],
}


def verdicts(r):
    both = ("half1", "half2")
    g = lambda row, part, key: r[row, part][key]
    ctl = all(g("open", h, "OE") <= .5 and g("open", h, "z") <= -5 for h in both)
    gen = all(g("above", h, "OE") <= .85 and g("above", h, "z") <= -3 for h in both)
    blk = all((g("above", h, "OE") >= .95 or g("above", h, "z") > -2)
              and g("gap", h, "OE") <= .8 and g("gap", h, "z") <= -2 for h in both)
    t348 = "control-failed" if not ctl else "general" if gen else "block-specific" if blk else "undecided"
    sup = all(g("d+0", h, "OE") >= 1.05 and g("d+0", h, "z") >= 3
              and g("d+0", h, "OE") > max(g("d-2", h, "OE"), g("d+2", h, "OE")) for h in both)
    t355 = "supported" if sup else "refuted" if all(g("d+0", h, "z") < 2 for h in both) else "undecided"
    refs = ("whole_two", "whole_other")
    sup = all(g("whole", h, "OE") <= .75 and g("whole", h, "z") <= -4 for h in both) and all(
        g(k, "all", "OE") >= .85 for k in refs)
    # the Latin and German references are out of scope; neither can turn "undecided" without them
    t356 = "supported" if sup else "refuted" if g("whole_other", "all", "OE") <= .75 else "undecided"
    offsets = {d: g(f"d{d:+d}", "all", "OE") for d in (-2, -1, 0, 1, 2)}
    return {
        "openings avoid the glyph above (z <= -3)": g("open", "all", "z") <= -3,
        "post-gap avoidance gone (|z| < 3)": abs(g("gap", "all", "z")) < 3,
        "d=0 highest offset with z >= 3": max(offsets, key=offsets.get) == 0 and g("d+0", "all", "z") >= 3,
        "whole word above over-repeated (z >= 3)": g("whole", "all", "z") >= 3,
        "T348 rule gives control-failed": t348 == "control-failed",
        "T355 rule gives supported": t355 == "supported",
        "T356 rule gives undecided": t356 == "undecided",
    }


def main():
    outdir = ROOT / "results/t1337"
    rows, calls, base = [], [], {}
    for source in ("ZL3b-n", "IT2a-n"):
        lines = prepare(source + ".txt", ALL)
        found = collect(lines, ALL)
        results = {}
        for row in FIRST + WORD:
            results[row, "all"] = run_row(found[row], row, row in ("open", "gap"))
            for part, pages in zip(("half1", "half2"), halves(lines, SEED[row])):
                results[row, part] = run_row([p for p in found[row] if p[0] in pages], row)
        base[source] = results
        wanted = list(targets(source)) + [
            (row, "all", key, text, "findings.csv:F353") for row, key, text in F353[source]]
        for row, part, key, text, where in wanted:
            got = results[row, part][key]
            target = float(text)
            if key == "n":
                tol, ok, shown = 0.0, got == target, str(got)
            else:
                digits = len(text.split(".")[1]) if "." in text else 0
                se = own_se(results[row, part], key)
                tol = 4 * math.sqrt(2) * se + 0.5 * 10 ** -digits
                ok, shown = abs(got - target) <= tol, f"{got:.4f}"
            rows.append([f"{source} {row} {part} {key} ({where})", text, shown, f"{tol:.4f}",
                         "yes" if part == "all" else "no", "pass" if ok else "FAIL"])
        calls += [(source, name, value) for name, value in verdicts(results).items()]
    with open(outdir / "checks.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["name", "T357", "recount", "tolerance", "deciding", "pass"])
        w.writerows(rows)
        for source, name, value in calls:
            # F353 states the call for IT2a only through shared rows
            w.writerow([f"{source} call: {name}", "yes", "yes" if value else "no", "0",
                        "yes" if source == "ZL3b-n" else "no", "pass" if value else "FAIL"])
    effects(outdir, base["ZL3b-n"])


def effects(outdir, reviewed):
    """ZL3b-n headline rows with one step at a time put back to the blind reading."""
    watch = ["open", "gap", "above", "d-2", "d-1", "d+0", "d+1", "d+2",
             "whole", "whole_two", "whole_other", "half"]
    plain = collect(prepare("ZL3b-n.txt", ALL), ALL)
    with open(outdir / "unstated.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["step", "reviewed_convention", "effect_on_ZL3b_if_read_the_blind_way"])
        for step, text in STEPS.items():
            steps = ALL - {step}
            found = collect(prepare("ZL3b-n.txt", steps), steps)
            changes = []
            for row in watch:
                if found[row] == plain[row]:
                    continue
                r, old = run_row(found[row], row), reviewed[row, "all"]
                changes.append(f"{row}: n {old['n']}->{r['n']}, O/E {old['OE']:.3f}->{r['OE']:.3f},"
                               f" z {old['z']:.1f}->{r['z']:.1f}")
            w.writerow([step, text, "; ".join(changes) or "none on the watched rows"])
        w.writerow(["halves", "sorted page names shuffled, alternate pages per half; the straight-above, same-index and"
                    " half-line rows use seed 348 (their T348 origin), d rows 355, whole-word rows 356",
                    "half-sample values only: with seed 355 on those three rows, 19 half values fail"])


if __name__ == "__main__":
    main()
