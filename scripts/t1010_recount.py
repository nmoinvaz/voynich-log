"""T1010: independent recount of T953. Usage: t1010_recount.py text|reviewed OUTDIR [DATADIR]"""
import csv
import ctypes
import hashlib
import math
import os
import random
import re
import sys
from pathlib import Path

LOCUS = re.compile(r"^<(f[^.>]+)\.([^,>]+),(.)([A-Za-z])(\w)[^>]*>\s*(.*)$")
PAGE = re.compile(r"^<(f[^.>]+)>\s*(.*)$")
CELLS = [("ZL3b", "B"), ("IT2a", "B"), ("ZL3b", "A"), ("IT2a", "A")]
FILES = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}


def below_normal():
    if os.name == "nt":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint]
        if not kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000):
            raise OSError("cannot lower priority")


def words_of(text):
    """Return (word lengths, clean)."""
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^<>]*>", "", text)
    text = re.sub(r"\[([^\[\]:]*):[^\[\]]*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    tokens = [t for t in re.split(r"[.,]", text.strip()) if t]
    good = [t for t in tokens if re.fullmatch("[a-z]+", t)]
    return [len(t) for t in good], len(good) == len(tokens) and bool(tokens)


def paragraphs(path):
    """Yield (language, [(file line number, lengths, clean)])."""
    language, page, unit, unit_language = None, None, [], None
    for number, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        locus = LOCUS.match(raw)
        if not locus:
            header = PAGE.match(raw)
            if header:
                found = re.search(r"\$L=(\w)", header.group(2))
                language = found.group(1) if found else None
            continue
        folio, _, indicator, kind, _, text = locus.groups()
        if kind != "P":
            continue
        if folio != page or indicator in "@*":
            if unit:
                yield unit_language, unit
            unit, unit_language, page = [], language, folio
        lengths, clean = words_of(text)
        unit.append((number, lengths, clean))
    if unit:
        yield unit_language, unit


def units_of(path, language):
    out = []
    for found, lines in paragraphs(path):
        if found != language or len(lines) < 4:
            continue
        kept = [(n, lengths) for n, lengths, clean in lines[1:-1] if clean]
        if len(kept) >= 2:
            out.append(kept)
    return out


def cv(totals):
    """Population sd over mean, exact in integers up to the square root."""
    total = sum(totals)
    return math.sqrt(len(totals) * sum(t * t for t in totals) - total * total) / total


def totals_of(words, counts):
    totals, start = [], 0
    for k in counts:
        totals.append(sum(words[start:start + k]) + k - 1)
        start += k
    return totals


def null_text(units, label, shuffles):
    rng = random.Random(f"1010:{label}")
    shaped = [([w for _, ls in u for w in ls], [len(ls) for _, ls in u], len(u)) for u in units]
    lines = sum(n for _, _, n in shaped)
    draws = []
    for _ in range(shuffles):
        s = 0.0
        for pool, counts, n in shaped:
            words = pool[:]
            rng.shuffle(words)
            s += n * cv(totals_of(words, counts))
        draws.append(s / lines)
    return draws


def reviewed_paragraphs(path):
    """T953's conventions for the steps its plan leaves unstated: {language: [paragraph]}."""
    language, seen, pages = {}, set(), {"A": {}, "B": {}}
    for number, raw in enumerate(path.read_text(encoding="utf-8").split("\n"), 1):
        header = re.match(r"<(f\d+[rv]\d?)>\s*<!(.*)>", raw)
        if header:
            language[header[1]] = dict(re.findall(r"\$(\w)=(\w+)", header[2])).get("L")
            continue
        locus = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(\w+)>\s*(.*)", raw)
        if not locus or not locus[4].startswith("P") or language.get(locus[1]) not in pages:
            continue
        folio, indicator, text = locus[1], locus[3], locus[5]
        text = re.sub(r"<[-~]>", ".", text)
        text = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text)
        text = re.sub(r"<[^>]*>", "", text)
        text = re.sub(r"\{([^}]*)\}", r"\1", text).replace(",", ".")
        tokens = [t for t in text.split(".") if t]
        good = [t for t in tokens if re.fullmatch("[a-z]+", t)]
        if not good:
            continue
        first = indicator in ("@", "*") or folio not in seen
        seen.add(folio)
        page = pages[language[folio]].setdefault(folio, [])
        if first or not page:
            page.append([])
        page[-1].append((number, [len(t) for t in good], len(good) == len(tokens)))
    return {key: [par for folio in sorted(value) for par in value[folio]]
            for key, value in pages.items()}


def interior(paragraph_list):
    out = []
    for lines in paragraph_list:
        kept = [(n, ls) for n, ls, clean in lines[1:-1] if clean]
        if len(lines) >= 4 and len(kept) >= 2:
            out.append(kept)
    return out


M32, M64, M128 = 2**32 - 1, 2**64 - 1, 2**128 - 1
PCG_MULT = 0x2360ED051FC65DA44385DF649FCCF645


def seed_words(entropy):
    """numpy SeedSequence(entropy).generate_state(4, uint64)."""
    source = []
    while entropy:
        source.append(entropy & M32)
        entropy >>= 32
    source = source or [0]
    const = 0x43B0D7E5

    def hashed(value):
        nonlocal const
        value ^= const
        const = const * 0x931E8875 & M32
        value = value * const & M32
        return value ^ value >> 16

    def mix(x, y):
        result = (0xCA01F9DD * x - 0x4973F715 * y) & M32
        return result ^ result >> 16

    pool = [hashed(source[i] if i < len(source) else 0) for i in range(4)]
    for i in range(4):
        for j in range(4):
            if i != j:
                pool[j] = mix(pool[j], hashed(pool[i]))
    for extra in source[4:]:
        for j in range(4):
            pool[j] = mix(pool[j], hashed(extra))
    const, state = 0x8B51F9DD, []
    for i in range(8):
        value = pool[i % 4] ^ const
        const = const * 0x58F38DED & M32
        value = value * const & M32
        state.append(value ^ value >> 16)
    return [state[i] | state[i + 1] << 32 for i in range(0, 8, 2)]


class PCG64:
    """numpy default_rng(seed).random(n)."""

    def __init__(self, seed):
        a, b, c, d = seed_words(seed)
        self.inc = ((c << 64 | d) << 1 | 1) & M128
        self.state = ((self.inc + (a << 64 | b)) * PCG_MULT + self.inc) & M128

    def random(self, n):
        state, inc, out = self.state, self.inc, [0.0] * n
        for i in range(n):
            state = (state * PCG_MULT + inc) & M128
            value, turn = (state >> 64 ^ state) & M64, state >> 122
            value = (value >> turn | value << (64 - turn)) & M64
            out[i] = (value >> 11) * 2.0**-53
        self.state = state
        return out


def statistic(totals, counts):
    """sum(n_u CV_u) / sum(n_u), CV as sd over mean."""
    terms, start = [], 0
    for n in counts:
        unit = totals[start:start + n]
        start += n
        mean = sum(unit) / n
        variance = sum(t * t for t in unit) / n - mean * mean
        terms.append(n * math.sqrt(max(variance, 0)) / mean)
    return math.fsum(terms) / len(totals)


def null_reviewed(units, cell, shuffles):
    rng = PCG64(random.Random(f"953:score:{cell}").getrandbits(64))
    lengths = [w for u in units for _, ls in u for w in ls]
    words = [len(ls) for u in units for _, ls in u]
    owner = [i for i, u in enumerate(units) for _, ls in u for _ in ls]
    lines = [len(u) for u in units]
    draws = []
    for _ in range(shuffles):
        keys = [o + r for o, r in zip(owner, rng.random(len(lengths)))]
        order = sorted(range(len(keys)), key=keys.__getitem__)
        draws.append(statistic(totals_of([lengths[i] for i in order], words), lines))
    return draws


EXPECTED = {"ZL3b-B": (2131, 104, ".789", ".7893", ".0076"),
            "IT2a-B": (2227, 104, ".814", ".8142", ".0071"),
            "ZL3b-A": (1175, 138, ".764", ".7643", ".0125"),
            "IT2a-A": (1237, 138, ".787", ".7865", ".0120")}


FILED_ROW = {"IT2a-A": 2, "IT2a-B": 3, "ZL3b-A": 4, "ZL3b-B": 5}


def short(value, places):
    return f"{value:.{places}f}".lstrip("0")


def reviewed(out, data):
    text_sets, reviewed_sets, counts, lines, checks, diff = {}, {}, [], [], [], []
    for reading, language in CELLS:
        cell = f"{reading}-{language}"
        path = data / FILES[reading]
        units = interior(reviewed_paragraphs(path)[language])
        text_sets[cell] = {n for u in units_of(path, language) for n, _ in u}
        reviewed_sets[cell] = {n for u in units for n, _ in u}
        for n in sorted(text_sets[cell] ^ reviewed_sets[cell]):
            diff.append((cell, f"{FILES[reading]}:{n}", int(n in text_sets[cell]),
                         int(n in reviewed_sets[cell])))
        interior_lines = sum(len(u) for u in units)
        s = statistic([sum(ls) + len(ls) - 1 for u in units for _, ls in u], [len(u) for u in units])
        draws = null_reviewed(units, cell, 1000)
        m = math.fsum(draws) / len(draws)
        rel_sd = math.sqrt(math.fsum((d - m) ** 2 for d in draws) / len(draws)) / m
        counts.append((cell, len(units), interior_lines, f"{s:.10f}", f"{m:.10f}",
                       f"{s / m:.6f}", f"{rel_sd:.6f}", sum(d <= s for d in draws), len(draws)))
        for i, unit in enumerate(units, 1):
            for number, ls in unit:
                lines.append((cell, i, f"{FILES[reading]}:{number}", len(ls), sum(ls) + len(ls) - 1))
        want = EXPECTED[cell]
        got = (interior_lines, len(units), short(s / m, 3), short(s / m, 4), short(rel_sd, 4))
        names = ("interior_lines", "paragraphs", "R_3dp", "R_4dp_beside", "null_rel_sd_beside")
        differing = " ".join(d[1] for d in diff if d[0] == cell)
        filed = f"tasks.csv:1011 results/t953/scores.csv:{FILED_ROW[cell]}"
        for name, expected, value in zip(names, want, got):
            ok = expected == value
            case = "" if ok else filed if name.startswith(("R_", "null_")) else differing
            checks.append((cell, name, expected, value, "pass" if ok else "FAIL", case))
        print(counts[-1], flush=True)
    write(out / "counts.csv", ["cell", "paragraphs", "interior_lines", "S", "M", "R", "null_rel_sd",
                               "draws_at_most_S", "shuffles"], counts)
    write(out / "lines.csv", ["cell", "paragraph", "file_line", "words", "glyph_width"], lines)
    write(out / "checks.csv", ["cell", "check", "expected", "got", "result", "failing_case"], checks)
    write(out / "parse_diff.csv", ["cell", "file_line", "in_text_pass", "in_reviewed_pass"], diff)
    failed = [c for c in checks if c[4] == "FAIL" and not c[1].endswith("_beside")]
    (out / "verdict.txt").write_text("refuted\n" if failed else "supported\n", newline="\n")


def write(path, header, rows):
    with path.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def main():
    below_normal()
    mode, out = sys.argv[1], Path(sys.argv[2])
    data = Path(sys.argv[3] if len(sys.argv) > 3 else "C:/Users/nathan/Source/voynich-log/dl/ivtff")
    out.mkdir(parents=True, exist_ok=True)
    if mode == "reviewed":
        return reviewed(out, data)
    assert mode == "text"
    counts, lines = [], []
    for reading, language in CELLS:
        label = f"{reading}-{language}"
        units = units_of(data / FILES[reading], language)
        n = sum(len(u) for u in units)
        s = sum(len(u) * cv([sum(ls) + len(ls) - 1 for _, ls in u]) for u in units) / n
        draws = null_text(units, label, 10000)
        m = math.fsum(draws) / len(draws)
        sd = math.sqrt(math.fsum((d - m) ** 2 for d in draws) / len(draws))
        counts.append((label, len(units), n, f"{s:.10f}", f"{m:.10f}", f"{s / m:.6f}",
                       f"{s / m * sd / m / math.sqrt(len(draws)):.6f}", len(draws)))
        for i, unit in enumerate(units, 1):
            for number, ls in unit:
                lines.append((label, i, f"{FILES[reading]}:{number}", len(ls), sum(ls) + len(ls) - 1))
        print(counts[-1], flush=True)
    write(out / "counts.csv",
          ["cell", "paragraphs", "interior_lines", "S", "M", "R", "R_se", "shuffles"], counts)
    write(out / "lines.csv", ["cell", "paragraph", "file_line", "words", "glyph_width"], lines)
    write(out / "inputs.csv", ["file", "sha256"],
          [(name, hashlib.sha256((data / name).read_bytes()).hexdigest())
           for name in FILES.values()])


if __name__ == "__main__":
    main()
