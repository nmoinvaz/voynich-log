"""Chosen after the verdict was read, so it decides nothing: raw JS, pair types and letter forms.

usage: t1762_posthoc.py DL_DIR OUT_DIR
"""
import collections
import csv
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent))
from t1762_run import BOOKS, DRAWS, NS, Setup, draw, maxima, ratios, words_of, write_rows  # noqa: E402

import xml.etree.ElementTree as ET  # noqa: E402

FORMS = (("ı", "i"), ("ſ", "s"), ("ʒ", "z"))


def letters(root):
    """{writer: glyph counts} and {writer: {book: lines}} over single-writer lines."""
    glyphs, books = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter)
    for book in BOOKS:
        for f in sorted((root / "diplomatic-regularised" / book).iterdir()):
            for line in ET.parse(f).getroot().iter(NS + "TextLine"):
                el = line.find(f"{NS}TextEquiv/{NS}Unicode")
                writer = line.get("writerID")
                if el is None or "," in writer:
                    continue
                books[f"writer{writer}"][book] += 1
                for w in words_of(el):
                    glyphs[f"writer{writer}"].update(w)
    return glyphs, books


def raw_call(tag, ab, writers):
    between = [[r[2] for r in writers if r[0] == name] for name in dict.fromkeys(r[0] for r in writers)]
    top = [max(v) for v in zip(*between)]
    above = sum(x > y for x, y in zip(ab, top, strict=True))
    return (tag, above, DRAWS, sum(ab) / DRAWS, sum(top) / DRAWS)


def main():
    dl, out = Path(sys.argv[1]), Path(sys.argv[2])
    s, m = Setup(dl), Setup(dl, merge=True)
    observed, merged = (ratios(x.writers, x.size, x.pairs) for x in (s, m))
    ab = [r[2] for r in ratios(s.voynich, s.size, [("A", "B")])]
    write_rows(out / "posthoc_raw_js.csv",
               [raw_call("as written", ab, observed), raw_call("letter forms merged", ab, merged)],
               header=("set", "draws_AB_above_max", "draws", "js_AB_mean", "js_max_writer_pair_mean"))

    glyphs, books = letters(dl / "t1762_nuremberg")
    rows = []
    for name, pages in {**s.voynich, **s.writers}.items():
        types = sum(len(draw(name, pages, s.size, d)[0]) for d in range(DRAWS)) / DRAWS
        row = [name, types]
        if name in glyphs:
            g = glyphs[name]
            row += [g[a] / (g[a] + g[b]) for a, b in FORMS] + [g["*"] / g.total()]
            row += [books[name][book] for book in BOOKS]
        rows.append(row + [""] * (10 - len(row)))
    write_rows(out / "posthoc_groups.csv", rows, header=(
        "group", "pair_types_mean", "dotless_share_of_i", "long_share_of_s", "tailed_share_of_z",
        "mark_share_of_glyphs", "lines_book2", "lines_book3", "lines_book4", "lines_book5"))


if __name__ == "__main__":
    main()
