"""Exploratory, after the checks: shares over every type, and Greek footnote tokens.
Usage: t1401_explore.py DL_DIR OUT_CSV"""
import collections
import csv
import re
import sys
import unicodedata
from pathlib import Path

sys.path.append(str(Path(__file__).parent))
from t1401_recount import N, bible, glyphs, share  # noqa: E402
from t1401_review import greek, voynich  # noqa: E402

NOTE = r"<note\b[^>]*?(?<!/)>.*?</note>"


def all_types(tokens, unit):
    types = list(collections.Counter(unit(w) for w in tokens[:N]))
    # listing every type twice makes each one count as "2 tokens or more"
    n, hit, _, _ = share([w for w in dict.fromkeys(tokens[:N]) for _ in "ab"], unit)
    assert n == len(types)
    return n, hit


def note_tokens(path):
    """Tokens of the chapters that fill the first N, and how many of them sit in footnotes."""
    raw = Path(path).read_text(encoding="utf-8")
    total = inside = 0
    for ch in re.split(r'<div type="textpart" subtype="chapter" n="[^"]*">', raw)[2:]:
        def count(s):
            t = re.sub(r"<[^>]*>", " ", s).lower()
            t = "".join(c for c in unicodedata.normalize("NFD", t) if not unicodedata.combining(c))
            return len(re.findall(r"[α-ω]+", t))
        here = count(ch)
        if here <= 5:
            continue
        total += here
        inside += sum(count(n) for n in re.findall(NOTE, ch, flags=re.S))
        if total >= N:
            break
    return total, inside


def main(dl, out):
    zl = f"{dl}/ivtff/ZL3b-n.txt"
    dio = f"{dl}/dioscorides/dioscorides.xml"
    rows = []
    for name, tokens, unit in (
            ("Voynich A", voynich(zl, "A"), glyphs), ("Voynich B", voynich(zl, "B"), glyphs),
            ("Latin", bible(f"{dl}/bible/Latin.xml"), tuple),
            ("Italian", bible(f"{dl}/bible/Italian.xml"), tuple), ("Greek", greek(dio), tuple)):
        n, hit = all_types(tokens, unit)
        rows.append(["share over every type", name, n, hit, f"{100 * hit / n:.1f}"])
    total, inside = note_tokens(dio)
    rows.append(["tokens from footnotes", "Greek", total, inside, f"{100 * inside / total:.1f}"])
    with open(out, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["measure", "text", "of", "count", "percent"])
        w.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
