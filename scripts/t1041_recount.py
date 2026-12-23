"""T1041: recount of T922's space-width census. Usage: t1041_recount.py DL OUT"""
import bisect
import csv
import ctypes
import re
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

CELLS = [("ZL3b", "B"), ("IT2a", "B"), ("ZL3b", "A"), ("IT2a", "A")]
GLYPHS = "cth|ckh|cph|cfh|ch|sh|[a-z]"
LOW, ONE, HIGH = Fraction(1, 2), Fraction(1), Fraction(3, 2)
FIELDS = ["pages", "units", "moved", "tied", "return", "other", "outside", "moved_low", "moved_high"]
# each name flips one parse step
FLIPS = {
    "section_illustration": "section is $I=B (B) or $I=H (A), not $L",
    "bracket_last": "[a:b] takes the last reading",
    "brace_drop": "{x} is removed with its content",
    "comma_join": "`,` joins the pieces",
    "gap_anywhere": "any <-> excludes the line",
    "gap_ignored": "<-> excludes nothing",
    "tilde_gap": "<~> is a gap like <->",
    "unreadable_kept": "words with other characters are kept",
    "unreadable_line": "one unreadable word drops the line",
    "letters": "every letter is one glyph",
    "ch_only": "only ch is a compound glyph",
    "all_pages": "fRos and other pages are read",
    "all_loci": "every locus type is a line",
    "paragraph_page": "any two neighbor lines on a page pair up",
}


def parse(path, flips=frozenset()):
    """Lines as dicts: section, page, lineno, words (glyph lengths), gap, start, end."""
    page_re = r"f\w+" if "all_pages" in flips else r"f\d+[rv]\d?"
    kind_re = r"[A-Z]\w?" if "all_loci" in flips else r"P\w?"
    glyphs = "[a-z]" if "letters" in flips else "ch|[a-z]" if "ch_only" in flips else GLYPHS
    section, lines = {}, []
    with open(path, encoding="utf-8") as handle:
        for lineno, raw in enumerate(handle, 1):
            head = re.match(rf"<({page_re})>\s", raw)
            if head:
                if "section_illustration" in flips:
                    mark = re.search(r"\$I=(\w)", raw)
                    value = {"B": "B", "H": "A"}.get(mark[1]) if mark else None
                else:
                    mark = re.search(r"\$L=([AB])", raw)
                    value = mark[1] if mark else None
                section[head[1]] = value
                continue
            locus = re.match(rf"<({page_re})\.\w+,([@+*=~&]?){kind_re}>\s*(.*)", raw)
            if not locus:
                continue
            page, marker, text = locus[1], locus[2], locus[3]
            pick = (lambda m: m[1].split(":")[-1]) if "bracket_last" in flips else (lambda m: m[1].split(":")[0])
            text = re.sub(r"\[([^\]]*)\]", pick, text)
            text = text.replace("<->", ".|.")
            if "tilde_gap" in flips:
                text = text.replace("<~>", ".|.")
            start = "<%>" in text or marker == "@"
            end = "<$>" in text
            text = re.sub(r"<[^>]*>", "", text)
            text = re.sub(r"\{[^}]*\}", "", text) if "brace_drop" in flips else re.sub(r"\{([^}]*)\}", r"\1", text)
            text = text.replace(",", "" if "comma_join" in flips else ".")
            words, pending, gap, bad = [], False, False, False
            for piece in text.split("."):
                if piece == "|":
                    pending = True
                    if "gap_anywhere" in flips:
                        gap = True
                    continue
                if not piece:
                    continue
                if re.fullmatch("[a-z]+", piece):
                    size = len(re.findall(glyphs, piece))
                elif "unreadable_kept" in flips:
                    size = len(piece)
                else:
                    bad = True
                    continue
                if pending and words:
                    gap = True
                pending = False
                words.append(size)
            if "gap_ignored" in flips:
                gap = False
            if "unreadable_line" in flips and bad:
                continue
            if words and section.get(page):
                lines.append(dict(section=section[page], page=page, lineno=lineno, words=words, gap=gap,
                                  start=start, end=end))
    return lines


def units(lines, section, flips=frozenset()):
    """(upper line, lower line, k) for mid-line words whose two partners differ at width one."""
    own = [line for line in lines if line["section"] == section]
    out = []
    for upper, lower in zip(own, own[1:]):
        if upper["page"] != lower["page"] or upper["gap"] or lower["gap"]:
            continue
        if "paragraph_page" not in flips and (lower["start"] or upper["end"]):
            continue
        for k in range(1, len(lower["words"]) - 1):
            if k < len(upper["words"]) and partner(upper["words"], lower["words"], k, ONE) != k:
                out.append((upper, lower, k))
    return out


def before(words):
    """Glyphs ahead of each word, and the line total."""
    total, out = 0, []
    for size in words:
        out.append(total)
        total += size
    return out, total


def partner(up, lo, k, width, tie_right=True):
    """Last upper word starting at or before the lower start, in exact integers."""
    ahead, _ = before(up)
    mine = sum(lo[:k])
    p, q = width.numerator, width.denominator
    best = 0
    for j, u in enumerate(ahead):
        d = (mine - u) * q + (k - j) * p
        if d > 0 or (d == 0 and tie_right):
            best = j
    return best


def widths(up, lo, k):
    """Both ends, one, every crossing of a word start or the line end, and each midpoint."""
    ahead, total = before(up)
    mine = sum(lo[:k])
    cuts = {LOW, ONE, HIGH}
    for j, u in list(enumerate(ahead)) + [(len(up) - 1, total)]:
        if j != k:
            w = Fraction(u - mine, k - j)
            if LOW <= w <= HIGH:
                cuts.add(w)
    cuts = sorted(cuts)
    return cuts + [(a + b) / 2 for a, b in zip(cuts, cuts[1:])]


def census(up, lo, k, tie_right=True):
    ahead, total = before(up)
    mine = sum(lo[:k])
    one = partner(up, lo, k, ONE, tie_right)
    seen = {w: partner(up, lo, k, w, tie_right) for w in widths(up, lo, k)}
    moved = any(j != one for j in seen.values())

    def past(w):
        return mine + k * w >= total + (len(up) - 1) * w

    return dict(one=one, moved=moved, low=seen[LOW] != one, high=seen[HIGH] != one,
                tied=any(mine + k == u + j for j, u in enumerate(ahead)),
                ret=k in seen.values(), other=any(j not in (k, one) for j in seen.values()),
                outside=not past(ONE) and any(past(w) for w in seen))


def endpoints(up, lo, k):
    """Partners at 1/2, 1 and 3/2 with all positions doubled; the partner is monotone between them."""
    ahead, _ = before(up)
    mine = sum(lo[:k])
    return [bisect.bisect_right([2 * u + j * s for j, u in enumerate(ahead)], 2 * mine + k * s) - 1 for s in (1, 2, 3)]


def count(name, section, lines, flips=frozenset()):
    total, pages, moved_rows, failures = Counter(), {}, [], []
    for upper, lower, k in units(lines, section, flips):
        up, lo = upper["words"], lower["words"]
        r = census(up, lo, k)
        where = f"{name}-n.txt:{lower['lineno']}"
        half, one, threehalf = endpoints(up, lo, k)
        if (one, half != one, threehalf != one, half != one or threehalf != one, k in (half, one, threehalf)) != \
           (r["one"], r["low"], r["high"], r["moved"], r["ret"]):
            failures.append(f"{where} k={k}")
        page = pages.setdefault(lower["page"], [0, 0])
        page[0] += 1
        total["units"] += 1
        total["moved_low"] += r["low"]
        total["moved_high"] += r["high"]
        total["outside"] += r["outside"]
        if r["moved"]:
            page[1] += 1
            total["moved"] += 1
            total["tied"] += r["tied"]
            total["return"] += r["ret"]
            total["other"] += r["other"]
            total["both"] += r["ret"] and r["other"]
            moved_rows.append([name, section, lower["page"], lower["lineno"], upper["lineno"], k, r["one"],
                               int(r["tied"]), int(r["ret"]), int(r["other"])])
    total["pages"] = len(pages)
    return total, pages, moved_rows, failures


def write(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        w = csv.writer(handle, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def walk(up, lo, k, width):
    """Fixture reference: step through the upper word spans one by one."""
    start = sum(size + width for size in lo[:k])
    edge, chosen = Fraction(0), 0
    for j, size in enumerate(up):
        if start >= edge:
            chosen = j
        edge += size + width
    return chosen


# name, upper lengths, lower lengths, k, expected (width-one partner, moved, tied, return, other, outside)
FIXTURES = [
    ("exact_tie", [1, 1, 3], [3, 1, 1], 1, (2, 1, 1, 1, 0, 0)),
    ("off_grid_crossing", [8, 1, 1, 1, 1], [1, 1, 1, 1, 1, 1], 4, (0, 1, 0, 0, 1, 0)),
    ("repeated_word", [2, 2, 2], [5, 1, 1], 1, (2, 1, 1, 1, 0, 0)),
    ("invariant", [9, 1, 1], [3, 1, 1], 1, (0, 0, 0, 0, 0, 0)),
    ("past_end", [1, 1, 1, 1], [5, 1, 1], 1, (3, 1, 1, 0, 1, 1)),
]


def fixtures(tie_right=True):
    rows = []
    grid = [Fraction(i, 840) for i in range(420, 1261)]
    for name, up, lo, k, want in FIXTURES:
        r = census(up, lo, k, tie_right)
        got = (r["one"], int(r["moved"]), int(r["tied"]), int(r["ret"] and r["moved"]), int(r["other"]), int(r["outside"]))
        seen = {walk(up, lo, k, w) for w in grid}
        ref_one = walk(up, lo, k, ONE)
        ref = (ref_one, int(seen != {ref_one}))
        ok = got == want and got[:2] == ref
        rows.append([name, "shifted" if not tie_right else "native", " ".join(map(str, want)),
                     " ".join(map(str, got)), " ".join(map(str, ref)), int(ok)])
    return rows


def main(dl, out):
    out.mkdir(parents=True, exist_ok=True)
    fix = fixtures() + fixtures(tie_right=False)
    write(out / "fixtures.csv", ["fixture", "boundary", "expected", "got", "walk_one_moved", "pass"], fix)
    texts = {name: parse(dl / "ivtff" / f"{name}-n.txt") for name in ("ZL3b", "IT2a")}
    summary, page_rows, moved_rows, cross = [], [], [], []
    for name, section in CELLS:
        total, pages, moved, failures = count(name, section, texts[name])
        share = f"{100 * total['moved'] / total['units']:.4f}"
        summary.append([name, section] + [total[f] for f in FIELDS] + [total["both"], share])
        page_rows += [[name, section, page, n, m] for page, (n, m) in pages.items()]
        moved_rows += moved
        cross.append([name, section, len(failures), ";".join(failures)])
        print(name, section, dict(total), share)
    write(out / "summary.csv", ["reading", "section"] + FIELDS + ["both", "share_pct"], summary)
    write(out / "pages.csv", ["reading", "section", "page", "units", "moved"], page_rows)
    write(out / "moved.csv", ["reading", "section", "page", "lower_line", "upper_line", "k", "one", "tied",
                              "return", "other"], moved_rows)
    write(out / "crosscheck.csv", ["reading", "section", "failures", "cases"], cross)

    sens = []
    for flip in FLIPS:
        flips = frozenset([flip])
        flipped = {name: parse(dl / "ivtff" / f"{name}-n.txt", flips) for name in ("ZL3b", "IT2a")}
        for name, section in CELLS:
            total = count(name, section, flipped[name], flips)[0]
            share = f"{100 * total['moved'] / total['units']:.4f}" if total["units"] else ""
            sens.append([flip, FLIPS[flip], name, section, total["units"], total["moved"], total["tied"], share])
        print("flip", flip)
    write(out / "sensitivity.csv", ["flip", "meaning", "reading", "section", "units", "moved", "tied", "share_pct"], sens)


if __name__ == "__main__":
    if sys.platform == "win32":
        k32 = ctypes.windll.kernel32
        k32.GetCurrentProcess.restype = ctypes.c_void_p
        k32.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k32.SetPriorityClass(k32.GetCurrentProcess(), 0x4000)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
