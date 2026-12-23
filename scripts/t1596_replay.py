"""Run the census on T744's lines, rebuilt with the rules read from its code after unblinding."""
import json
import pathlib
import re
import sys
from itertools import accumulate

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import t1596_census as census
from t1596_lib import ivtff
from t1596_sample import languages

GLYPH = re.compile("cth|ckh|cph|cfh|ch|sh|[a-z]")


def words(units, cuts, table, pattern="[a-z]+", glyph=GLYPH):
    """Split a line at its separators and return atomic glyphs, marks and ZL offsets."""
    edges = sorted({0, len(units), *cuts})
    atoms, marks, offsets = [], {}, {}
    for left, right in zip(edges, edges[1:]):
        text = "".join(table.get(u, "?") if table else u for u in units[left:right])
        if not re.fullmatch(pattern, text):
            return None
        if left:
            marks[len(atoms)] = cuts[left][-1]
            offsets[len(atoms)] = left
        atoms += glyph.findall(text)
    return atoms, marks, offsets


def build(root, dl, rule):
    """Rule keys, each undoing one of T744's: table, pattern, glyph, rosettes."""
    rule = dict(rule or {})
    table = rule.pop("table", None) or json.loads((root / "results/t442/t442b_tables.json").read_text())["GC"]
    rosettes = rule.pop("rosettes", False)
    language = languages(dl / "ivtff/ZL3b-n.txt")
    gc = {r[1]: r for r in ivtff(dl / "ivtff/GC2a-n.txt", braces=False)}
    lines = []
    for folio, locus, kind, units, cuts, _raw in ivtff(dl / "ivtff/ZL3b-n.txt"):
        if kind[1] != "P" or locus not in gc or not (rosettes or re.fullmatch(r"f\d+[rv]\d?", folio)):
            continue
        other, theirs = gc[locus][3:5]
        if any(m in ("<->", "<~>") for c in (cuts, theirs) for found in c.values() for m in found):
            continue
        zl, v101 = words(units, cuts, None, **rule), words(other, theirs, table, **rule)
        if not zl or not v101 or zl[0] != v101[0]:
            continue
        native = zl[2]
        common = zl[1].keys() & v101[1].keys()
        zl_commas = {k for k, m in zl[1].items() if m == ","}
        gc_commas = {k for k, m in v101[1].items() if m == ","}
        if not (zl_commas & common) or not (gc_commas & common):
            continue
        ends = list(accumulate(map(len, zl[0]), initial=0))
        gc_cuts = {native.get(k, ends[k]) for k in v101[1]}
        lines.append({
            "folio": folio, "locus": locus, "language": language.get(folio, "?"), "units": units,
            "common": {native[k] for k in common}, "zl_commas": {native[k] for k in zl_commas},
            "gc_commas": {native.get(k, ends[k]) for k in gc_commas}, "gc_cuts": gc_cuts,
            "shared": {native[k] for k in zl_commas & gc_commas},
            "identical": zl[1].keys() == v101[1].keys(),
        })
    return lines


if __name__ == "__main__":
    census.build, census.load_rule = build, lambda root: None
    census.main()
