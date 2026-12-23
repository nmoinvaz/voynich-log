"""Independent recount of T168 from its report section, task row and F170."""
import csv
import ctypes
import json
import math
import random
import re
import sys
from fractions import Fraction
from pathlib import Path

LOCUS = re.compile(r"^<(f[^.>]+)\.(\d+),[^A-Za-z]([A-Z])[^>]*>\s*(.*)$")
PAGE = re.compile(r"^<(f[^.>]+)>\s*<!(.*)>")
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")
WORD = re.compile(r"[a-z]+")


def clean(text):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<->|<~>", ".", text)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", text)
    text = re.sub(r"[{}']", "", text)
    return [w for w in re.split(r"[.,\s]+", text) if WORD.fullmatch(w)]


def paragraphs(path):
    """Yield (language, [(file line, locus, words)]) for each paragraph."""
    lang, run = {}, []
    with open(path, encoding="utf-8", errors="replace") as handle:
        for number, raw in enumerate(handle, 1):
            raw = raw.rstrip("\r\n")
            head = PAGE.match(raw)
            if head:
                if run:
                    yield lang.get(run[0][1].split(".")[0]), run
                    run = []
                found = re.search(r"\$L=(\w)", head.group(2))
                lang[head.group(1)] = found.group(1) if found else None
                continue
            locus = LOCUS.match(raw)
            if not locus or locus.group(3) != "P":
                continue
            page, unit, text = locus.group(1), locus.group(2), locus.group(4)
            if "<%>" in text and run:
                yield lang.get(run[0][1].split(".")[0]), run
                run = []
            if "<%>" not in text and not run:
                continue
            run.append((number, f"{page}.{unit}", clean(text)))
            if "<$>" in text:
                yield lang.get(page), run
                run = []
    if run:
        yield lang.get(run[0][1].split(".")[0]), run


def glyphs(words):
    return sum(len(GLYPH.findall(w)) for w in words)


def candidates(path):
    rows = {"A": [], "B": []}
    for lang, run in paragraphs(path):
        if lang not in rows:
            continue
        inner = [line for line in run[:-1] if line[2]]
        for line in inner:
            number, locus, words = line
            if len(GLYPH.findall(words[-1])) != 1:
                continue
            others = [glyphs(o[2][:-1]) for o in inner if o is not line]
            if not others:
                continue
            rows[lang].append((number, locus, glyphs(words[:-1]), Fraction(sum(others), len(others))))
    return rows


def sign_flip(diffs, draws, seed):
    scale = math.lcm(*(d.denominator for d in diffs))
    ints = [int(d * scale) for d in diffs]
    total = sum(ints)
    rng = random.Random(seed)
    hits = 0
    for _ in range(draws):
        bits = rng.getrandbits(len(ints))
        flipped = sum(v for i, v in enumerate(ints) if bits >> i & 1)
        if abs(2 * flipped - total) >= abs(total):
            hits += 1
    return hits


def summary(rows, draws, seed):
    before = Fraction(sum(r[2] for r in rows), len(rows))
    other = sum(r[3] for r in rows) / len(rows)
    change = before / other - 1
    hits = sign_flip([r[2] - r[3] for r in rows], draws, seed)
    return {"lines": len(rows), "before": float(before), "other": float(other),
            "change_pct": float(100 * change), "before_exact": str(before),
            "other_exact": str(other), "change_exact": str(change),
            "hits": hits, "draws": draws, "p": (hits + 1) / (draws + 1)}


def low_priority():
    if sys.platform == "win32":
        kernel = ctypes.windll.kernel32
        kernel.GetCurrentProcess.restype = ctypes.c_void_p
        kernel.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        kernel.SetPriorityClass(kernel.GetCurrentProcess(), 0x4000)


def main(data, out):
    low_priority()
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = candidates(Path(data) / "ZL3b-n.txt")
    result = {lang: summary(rows[lang], 20000, f"1367:{lang}") for lang in rows}
    with open(out / "recount.json", "w", newline="\n") as handle:
        json.dump(result, handle, indent=1, sort_keys=True)
        handle.write("\n")
    with open(out / "lines.csv", "w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["language", "file_line", "locus", "glyphs_before", "comparison"])
        for lang in rows:
            for number, locus, before, other in rows[lang]:
                writer.writerow([lang, number, locus, before, other])
    for lang, value in result.items():
        print(lang, value["lines"], "%.4f %.4f %+.4f%% p=%.6f" % (
            value["before"], value["other"], value["change_pct"], value["p"]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
