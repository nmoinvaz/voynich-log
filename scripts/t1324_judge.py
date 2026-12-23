"""Judged pass: the recount under T355's code conventions, each also reverted alone."""

import csv
import json
import math
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1324_count import DATA, EDITIONS, LOCUS, OFFSETS, readable, score  # noqa: E402

DRAWS, SEED, TARGET_DRAWS = 1000, 1324, 1000
ROOT = Path(__file__).resolve().parent.parent
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
UNREADABLE = "?"

# name: (step, what T355's code does, what the plan did)
STEPS = {
    "ab_pages": ("pages kept", "only pages with $L=A or B", "every page"),
    "page_names": ("page names", "f<number><r|v> only, so fRos is left out", "every page"),
    "drop_words": ("unreadable words", "dropped and the gap closed before places are measured",
                   "kept for places, never paired"),
    "gap_needs_word": ("gap line", "<-> counts only with a readable word before and after it",
                       "any <-> in the text"),
    "tilde_joins": ("<~> mark", "removed, joining its neighbors; not a gap", "gap line"),
    "skip_non_p": ("line adjacency", "consecutive kept paragraph lines; other loci are skipped over",
                   "a non-paragraph locus breaks the pair"),
    "at_starts": ("paragraph start", "<%> or an @ locus", "<%> only"),
    "glyphs": ("glyph unit", "ch, sh, cth, ckh, cph, cfh are one glyph each", "EVA letters"),
    "past_end": ("start past the upper line", "covered by the last upper word", "no pair"),
    "place_fifth": ("fifth of the line", "from the start place over the line length, capped at 4",
                    "from the word index over the word count"),
    "sorted_halves": ("page halves", "all kept pages sorted, shuffled by Random(355), alternate",
                      "pages with pairs in file order, shuffled, first half"),
    "pstdev": ("null sd", "population sd (n divisor)", "sample sd (n - 1); 0.05% on a drawn z"),
}


def lines(path, c):
    language, paragraph, previous_page, broken = {}, 0, None, False
    for raw in path.read_text(encoding="utf-8", errors="replace").splitlines():
        header = re.match(r"<(f[^.<>]+)>\s.*\$L=([AB])", raw)
        if header:
            language[header[1]] = header[2]
            continue
        found = LOCUS.match(raw)
        if not found:
            continue
        page, separator, kind, text = found.groups()
        if kind != "P":
            broken = True
            continue
        if "<%>" in text or previous_page != page:
            paragraph += 1
        start = "<%>" in text or (c["at_starts"] and separator == "@")
        end = "<$>" in text
        previous_page = None if end else page
        tilde_gap = "<~>" in text and not c["tilde_joins"]
        text = re.sub(r"\[([^\]:]*)(?::[^\]]*)?\]", r"\1", text).replace("<->", ".<GAP>.")
        text = re.sub(r"<(?!GAP>)[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
        if not c["drop_words"]:
            text = re.sub(r"@\d+;", UNREADABLE, text).lower().replace("<gap>", "<GAP>")
        words, gap_seen, gap_before_word = [], False, False
        for token in re.split(r"[.,]", text.strip()):
            if token == "<GAP>":
                gap_seen = True
            elif token and (readable(token) or not c["drop_words"]):
                gap_before_word |= gap_seen and bool(words)
                gap_seen = False
                words.append(tuple(GLYPH.findall(token) if c["glyphs"] and readable(token) else token))
        gap = tilde_gap or (gap_before_word if c["gap_needs_word"] else "<GAP>" in text)
        if not words:
            continue
        if c["ab_pages"] and page not in language:
            continue
        if c["page_names"] and not re.fullmatch(r"f\d+[rv]\d?", page):
            continue
        yield {"page": page, "words": words, "gap": gap, "start": start, "end": end,
               "paragraph": paragraph, "broken": broken}
        broken = False


def starts(words):
    out, at = [], 0
    for word in words:
        out.append(at)
        at += len(word) + 1
    return out


def follows(upper, lower, c):
    if upper["page"] != lower["page"] or upper["end"] or lower["start"]:
        return False
    if upper["gap"] or lower["gap"]:
        return False
    return c["skip_non_p"] or not lower["broken"] and lower["paragraph"] == upper["paragraph"]


def pairs(kept, c):
    out = {d: [] for d in OFFSETS}
    for upper, lower in zip(kept, kept[1:]):
        if not follows(upper, lower, c):
            continue
        above, below = upper["words"], lower["words"]
        above_starts, below_starts = starts(above), starts(below)
        end = above_starts[-1] + len(above[-1])
        total = below_starts[-1] + len(below[-1])
        for i in range(1, len(below)):
            at = below_starts[i]
            if at >= end and not c["past_end"]:
                continue
            straight = max(j for j, s in enumerate(above_starts) if s <= at)
            fifth = min(4, 5 * at // max(total, 1)) if c["place_fifth"] else 5 * i // len(below)
            for d in OFFSETS:
                j = straight + d
                if not 0 <= j < len(above):
                    continue
                up, low = above[j], below[i]
                if c["drop_words"] or readable("".join(up)) and readable("".join(low)):
                    out[d].append((lower["page"], fifth, up, low))
    return out


def halves(kept, items, c):
    if c["sorted_halves"]:
        pages = sorted({line["page"] for line in kept})
    else:
        pages = list(dict.fromkeys(item[0] for item in items))
    random.Random(355).shuffle(pages)
    if c["sorted_halves"]:
        return set(pages[0::2]), set(pages[1::2])
    return set(pages[: len(pages) // 2]), set(pages[len(pages) // 2:])


def cells(path, c, draws):
    kept = list(lines(path, c))
    items = pairs(kept, c)
    split = halves(kept, items[0], c)
    out = {}
    for d in OFFSETS:
        first = [(p, f, a[0], b[0]) for p, f, a, b in items[d]]
        sets = {"first": first,
                "half1": [t for t in first if t[0] in split[0]],
                "half2": [t for t in first if t[0] in split[1]],
                "whole": items[d]}
        for k, (name, chosen) in enumerate(sets.items()):
            got = score(chosen, draws, SEED + k)
            if c["pstdev"]:
                factor = math.sqrt(draws / (draws - 1))
                got["z"] *= factor
                got["sd"] /= factor
            out[d, name] = got
    return out


def reported(edition):
    """Printed cells of T355's table, as {(d, set, field): (text, line number)}."""
    out = {}
    path = ROOT / "results" / f"t355_{edition}-n.md"
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if not re.match(r"\| [+-]\d \|", line):
            continue
        parts = [p.strip() for p in line.strip("|").split("|")]
        d = int(parts[0])
        out[d, "first", "n"] = parts[1], number
        out[d, "first", "oe"], out[d, "first", "z"] = (parts[2], number), (parts[3], number)
        for name, text in (("half1", parts[4]), ("half2", parts[5])):
            oe, z = (t.strip() for t in text.split(","))
            out[d, name, "oe"], out[d, name, "z"] = (oe, number), (z, number)
        out[d, "whole", "oe"], out[d, "whole", "z"] = (parts[6], number), (parts[7], number)
    return out


def deciding(edition, d, name, field):
    if field == "n":
        return True
    if d == 0:
        if name == "first":
            return True
        if name == "whole":
            return True
        return field == "z" and (edition == "ZL3b" or name == "half1")
    if edition != "ZL3b":
        return False
    return field == "oe" and (name == "whole" or name == "first" and abs(d) == 2)


def standard_error(got, field, draws):
    if field == "oe":
        return got["oe"] * got["sd"] / (got["mean"] * math.sqrt(draws))
    return math.sqrt((1 + got["z"] ** 2 / 2) / draws)


def check(edition, got, draws, exact=False):
    rows = []
    for (d, name, field), (text, number) in reported(edition).items():
        cell = got[d, name]
        half_digit = 0.5 * 10 ** -len(text.partition(".")[2]) if field != "n" else 0
        if field == "n":
            value, tolerance, strict, drawfree = cell["n"], 0, 0, cell["n"]
            passed = passed_3se = value == int(text)
        else:
            drawfree = cell[f"exact_{field}"]
            value = drawfree if exact else cell[field]
            se = standard_error(cell, field, draws)
            tolerance = 4 * se * math.sqrt(1 + draws / TARGET_DRAWS) + half_digit
            strict = 3 * se + half_digit
            passed = abs(value - float(text)) <= tolerance + 1e-12
            passed_3se = abs(value - float(text)) <= strict + 1e-12
        rows.append({
            "name": f"{edition} d={d:+d} {name} {field}", "T355": text,
            "recount": value if field == "n" else f"{value:.4f}",
            "tolerance": f"{tolerance:.4f}", "pass": int(passed),
            "deciding": int(deciding(edition, d, name, field)),
            "tolerance_3se": f"{strict:.4f}", "pass_3se": int(passed_3se),
            "draw_free": drawfree if field == "n" else f"{drawfree:.4f}",
            "source": f"results/t355_{edition}-n.md:{number}",
        })
    return rows


def call(got, prefix=""):
    oe, z = prefix + "oe", prefix + "z"
    names = ("half1", "half2")
    if all(got[0, h][oe] >= 1.05 and got[0, h][z] >= 3
           and got[0, h][oe] > max(got[-2, h][oe], got[2, h][oe]) for h in names):
        return "supported"
    if all(got[0, h][z] < 2 for h in names):
        return "refuted"
    return "undecided"


def call_row(edition, got):
    path = ROOT / "results" / f"t355_{edition}-n.md"
    for number, line in enumerate(path.read_text().splitlines(), 1):
        found = re.match(r"- Verdict: (\w+)", line)
        if found:
            break
    mine, drawfree = call(got), call(got, "exact_")
    passed = int(mine == found[1])
    return {"name": f"{edition} call", "T355": found[1], "recount": mine, "tolerance": "0",
            "pass": passed, "deciding": 1, "tolerance_3se": "0", "pass_3se": passed,
            "draw_free": drawfree, "source": f"results/t355_{edition}-n.md:{number}"}


def write(path, rows):
    with path.open("w", newline="") as out:
        writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    target = Path(sys.argv[1])
    target.mkdir(parents=True, exist_ok=True)
    everything = dict.fromkeys(STEPS, True)
    checks, summary, judged = [], {}, {}
    for edition in EDITIONS:
        got = cells(DATA / f"{edition}-n.txt", everything, DRAWS)
        judged[edition] = got
        checks += check(edition, got, DRAWS)
        checks.append(call_row(edition, got))
        summary[edition] = {
            "call": call(got), "draw_free_call": call(got, "exact_"),
            "cells": {f"{d:+d} {name}": value for (d, name), value in got.items()},
        }
        print(edition, summary[edition]["call"], summary[edition]["draw_free_call"])
        for d in OFFSETS:
            print(edition, d, got[d, "first"]["n"], " ".join(
                f"{name} {got[d, name]['oe']:.3f}/{got[d, name]['z']:.2f}({got[d, name]['exact_z']:.2f})"
                for name in ("first", "half1", "half2", "whole")))
    write(target / "checks.csv", checks)
    (target / "judged.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    for label, keep in (("deciding", 1), ("other", 0)):
        chosen = [r for r in checks if r["deciding"] == keep]
        print(label, len(chosen), "fail", sum(not r["pass"] for r in chosen),
              "fail 3se", sum(not r["pass_3se"] for r in chosen))
    for row in checks:
        if not (row["pass"] and row["pass_3se"]):
            print("FAIL", row)

    steps = []
    for name, (step, code, plan) in STEPS.items():
        changed = dict(everything, **{name: False})
        rows, calls, moved = [], [], []
        for edition in EDITIONS:
            got = cells(DATA / f"{edition}-n.txt", changed, 20)
            for key, value in got.items():
                base = judged[edition][key]
                for field in ("sd", "mean", "oe", "z"):
                    value[field] = base[field]
            rows += check(edition, got, DRAWS, exact=True)
            calls.append(call(got, "exact_"))
            moved.append(f"{edition} n(0) {got[0, 'first']['n'] - judged[edition][0, 'first']['n']:+d}, "
                         f"z(0) {got[0, 'first']['exact_z'] - judged[edition][0, 'first']['exact_z']:+.2f}, "
                         f"half z(0) {got[0, 'half1']['exact_z']:.2f} and {got[0, 'half2']['exact_z']:.2f}")
        failing = [r["name"] for r in rows if r["deciding"] and not r["pass"]]
        steps.append({
            "step": step, "code_convention": code, "plan": plan,
            "deciding_fail_if_reverted": len(failing),
            "effect_if_reverted": "; ".join(moved), "calls_if_reverted": "/".join(calls),
        })
        print(name, len(failing), "; ".join(moved), "/".join(calls), flush=True)
    write(target / "unstated.csv", steps)

    first = json.loads((target / "first" / "counts.json").read_text())
    for edition in EDITIONS:
        got = cells(DATA / f"{edition}-n.txt", dict.fromkeys(STEPS, False), 20)
        for d in OFFSETS:
            mine = first[edition]["offsets"][str(d)]
            for name in ("first", "half1", "half2", "whole"):
                assert got[d, name]["n"] == mine[name]["n"], (edition, d, name)
                assert got[d, name]["observed"] == mine[name]["observed"], (edition, d, name)
    print("every step reverted reproduces the first pass: n and observed, 40 cells")


if __name__ == "__main__":
    main()
