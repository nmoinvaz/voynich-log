"""T1010: independent recount of T953. Usage: t1010_recount.py text OUTDIR [DATADIR]"""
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
