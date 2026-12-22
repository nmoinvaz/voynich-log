"""Independent recount of T979: one-off words in the top and bottom half of a page.

usage: t991_recount.py IVTFF_DIR OUT_DIR SCORE_JSON
"""
import ctypes
import hashlib
import json
import math
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations
from pathlib import Path

READINGS = ("ZL3b", "IT2a")
CLAIMS = {
    "ZL3b": {"strata": "406", "lines": "1870", "top_words": "8749", "T": "1001",
             "E": "965.7", "R": "1.037", "p": "0.083", "sd_over_E_pct": "2.08",
             "lower": "0.996"},
    "IT2a": {"strata": "398", "lines": "1869", "top_words": "8507", "T": "957",
             "E": "937.5", "R": "1.021", "p": "0.333", "sd_over_E_pct": "2.09",
             "lower": "0.980"},
}
PLACES = {"E": 1, "R": 3, "p": 3, "sd_over_E_pct": 2, "lower": 3}
BESIDE = {"sd_over_E_pct", "lower"}

PAGE = re.compile(r"^<(f[0-9A-Za-z]+)>\s*(?:<!.*?>)?\s*$")
LOCUS = re.compile(r"^<(f[0-9A-Za-z]+)\.[0-9A-Za-z]+,[@+*=&~/!](\w)\w*(?:;\w)?>\s*(.*)$")


def below_normal():
    if sys.platform == "win32":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = (ctypes.c_void_p, ctypes.c_uint32)
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise OSError("could not lower the priority")


def words_of(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", ".").replace("<~>", ".")
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if w]


def read(path, problems):
    """P lines of the A and B pages, in file order."""
    language = {}
    current = None
    lines = []
    for number, raw in enumerate(path.read_text(encoding="latin-1").splitlines(), 1):
        if not raw.strip() or raw.startswith("#"):
            continue
        where = f"{path.name}:{number}"
        locus = LOCUS.match(raw)
        if locus:
            page, kind, text = locus.groups()
            if page != current:
                problems.append((where, f"locus of {page} under the header of {current}"))
            if kind != "P" or language.get(page) not in ("A", "B"):
                continue
            words = words_of(text)
            for word in words:
                if re.search(r"[<>\[\]{}:!$%]", word):
                    problems.append((where, f"markup left in word {word}"))
            if words:
                lines.append((page, where, "<%>" in text, words))
            continue
        header = PAGE.match(raw)
        if header:
            current = header.group(1)
            if current in language:
                problems.append((where, f"second header for {current}"))
            found = re.search(r"\$L=(\w)", raw)
            language[current] = found.group(1) if found else None
            continue
        problems.append((where, "line is neither a page header nor a locus"))
    return lines


def subsets(counts, k):
    """{sum: number of k-subsets of counts with that sum}."""
    table = [Counter() for _ in range(k + 1)]
    table[0][0] = 1
    for c in counts:
        for j in range(k, 0, -1):
            for s, n in table[j - 1].items():
                table[j][s + c] += n
    return dict(table[k])


def convolve(a, b):
    out = Counter()
    for x, m in a.items():
        for y, n in b.items():
            out[x + y] += m * n
    return out


def selftest():
    for counts, k in (([0, 1, 2, 0, 3], 2), ([1, 1, 0, 0, 2, 5], 3), ([4, 0], 1)):
        brute = Counter(sum(c) for c in combinations(counts, k))
        assert subsets(counts, k) == dict(brute), (counts, k)


def recount(lines):
    types = Counter(w for _, _, _, words in lines for w in words)

    def one_off(word):
        return "?" not in word and types[word] == 1

    pages = defaultdict(list)
    for page, where, opening, words in lines:
        if not opening:
            pages[page].append((where, len(words), sum(map(one_off, words))))

    strata = defaultdict(lambda: ([], []))
    for page, rows in pages.items():
        half = len(rows) // 2
        for _, length, hits in rows[:half]:
            strata[page, length][0].append(hits)
        for _, length, hits in rows[len(rows) - half:]:
            strata[page, length][1].append(hits)

    n_strata = n_lines = top_words = T = 0
    E = variance = Fraction(0)
    null = Counter({0: 1})
    for (page, length), (top, bottom) in strata.items():
        counts = top + bottom
        if not top or not bottom or len(set(counts)) == 1:
            continue
        m, k = len(counts), len(top)
        n_strata += 1
        n_lines += m
        top_words += k * length
        T += sum(top)
        mean = Fraction(sum(counts), m)
        E += k * mean
        variance += Fraction(k * (m - k), m - 1) * sum((c - mean) ** 2 for c in counts) / m
        null = convolve(null, subsets(counts, k))

    total = sum(null.values())
    first = sum(x * n for x, n in null.items())
    second = sum(x * x * n for x, n in null.items())
    assert Fraction(first, total) == E
    assert Fraction(second, total) - E * E == variance
    low = sum(n for x, n in null.items() if x <= T)
    high = sum(n for x, n in null.items() if x >= T)
    p = min(Fraction(1), Fraction(2 * min(low, high), total))
    R = T / E
    sd = math.sqrt(variance)
    return {
        "strata": n_strata, "lines": n_lines, "top_words": top_words, "T": T,
        "E": E, "R": R, "p": p, "sd": sd, "sd_over_E_pct": 100 * sd / float(E),
        "lower": float(R) - 1.96 * sd / float(E),
    }


def shown(value, places):
    return f"{float(round(value, places)):.{places}f}"


def main():
    below_normal()
    data, out, score = map(Path, sys.argv[1:4])
    out.mkdir(parents=True, exist_ok=True)
    selftest()
    checks = [("check", "reading", "claimed", "recounted", "result", "counts_for_verdict", "case")]
    report = {}
    for reading in READINGS:
        path = data / f"{reading}-n.txt"
        problems = []
        lines = read(path, problems)
        got = recount(lines)
        report[reading] = {
            "input_sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "p_lines_read": len(lines),
            **{k: (float(v) if isinstance(v, Fraction) else v) for k, v in got.items()},
        }
        checks.append(("parse", reading, "0", str(len(problems)),
                       "fail" if problems else "pass", "yes", ""))
        for where, what in problems:
            checks.append(("parse", reading, "", what, "fail", "yes", where))
        for key, claim in CLAIMS[reading].items():
            value = shown(got[key], PLACES[key]) if key in PLACES else str(got[key])
            checks.append((key, reading, claim, value, "pass" if value == claim else "fail",
                           "no" if key in BESIDE else "yes", ""))
        compare(score, reading, got, checks)
    write(out / "recount.json", json.dumps(report, indent=1, sort_keys=True) + "\n")
    write(out / "checks.csv", "".join(",".join(row) + "\n" for row in checks))
    print((out / "checks.csv").read_text(), end="")


def compare(score, reading, got, checks):
    """Against the reviewed score.json: 3 decimals for the verdict, its 5 decimals beside."""
    cell = json.loads(score.read_text(encoding="utf-8"))["cells"][reading]
    for key, mine in (("E", got["E"]), ("R", got["R"]), ("p", got["p"]),
                      ("sd", got["sd"]), ("low", got["lower"])):
        for places, verdict in ((3, key in ("E", "R", "p")), (5, False)):
            claim, value = shown(cell[key], places), shown(mine, places)
            checks.append((f"{key}_{places}dp_score_json", reading, claim, value,
                           "pass" if value == claim else "fail", "yes" if verdict else "no", ""))
    return {k: cell[k] for k in ("E", "R", "p", "sd", "low")}


def write(path, text):
    path.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
