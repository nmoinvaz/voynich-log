"""Rebuild T744's sample of ZL3b and GC2a lines and check it against the T744 report."""
import csv
import json
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from t1596_lib import ivtff

PUBLISHED = {
    "lines": 227, "shared_marks": 261, "gc_marks_shared": 278, "expected": "59.76",
    "gc_separators": 2064, "gc_commas": 414, "zl_commas": 379,
    "A": "65 75/79 18.81", "B": "160 184/195 40.03", "identical": "109 126/135 30.41",
}


def glyph_map(path):
    with path.open(newline="") as stream:
        return {row["v101"]: row["eva"] for row in csv.DictReader(stream)}


def languages(path):
    found = {}
    for line in path.read_text(encoding="latin-1").splitlines():
        match = re.match(r"^<([^.<>]+)>\s*<!(.*)>", line)
        if match and (language := re.search(r"\$L=(\w)", match.group(2))):
            found[match.group(1)] = language.group(1)
    return found


def load_rule(root):
    return json.loads((root / "results/t1596/sample_rule.json").read_text())


def build(root, dl, rule):
    table = glyph_map(root / "results/t1596/v101_map.csv") | rule["override"]
    return sample(dl, table, frozenset(rule["drop"]))


def dropped(kind, raw, units, other):
    """Name the line filters a rule may turn on."""
    found = {
        "gc_high_code": any(u[0] == "@" for u in other), "zl_alternative": "[" in raw,
        "zl_braces": "{" in raw, "zl_apostrophe": "'" in units, "type_Pr": kind[1:] == "Pr",
    }
    return {name for name, present in found.items() if present}


def convert(units, cuts, table):
    eva, moved = [], {}
    for index, glyph in enumerate(units):
        if index in cuts:
            moved.setdefault(len(eva), []).extend(cuts[index])
        eva.extend(re.findall(r"@\d+;|.", table.get(glyph, glyph)))
    return eva, moved


def sample(dl, table, drop=frozenset()):
    """Return one dict per eligible line, in ZL3b order."""
    language = languages(dl / "ivtff/ZL3b-n.txt")
    gc = {r[1]: r for r in ivtff(dl / "ivtff/GC2a-n.txt", braces=False)}
    lines = []
    for folio, locus, kind, units, cuts, raw in ivtff(dl / "ivtff/ZL3b-n.txt"):
        if kind[1] != "P" or locus not in gc:
            continue
        other, theirs = gc[locus][3:5]
        marks = [m for side in (cuts, theirs) for found in side.values() for m in found]
        if "<->" in marks or "<~>" in marks or "?" in units or "?" in other:
            continue
        if drop & dropped(kind, raw, units, other):
            continue
        eva, theirs = convert(other, theirs, table)
        if "?" in eva or eva != units:
            continue
        inner = range(1, len(units))
        zl_cuts = {k for k in cuts if k in inner}
        gc_cuts = {k for k in theirs if k in inner}
        zl_commas = {k for k in zl_cuts if "," in cuts[k]}
        gc_commas = {k for k in gc_cuts if "," in theirs[k]}
        common = zl_cuts & gc_cuts
        if not (zl_commas & common) or not (gc_commas & common):
            continue
        lines.append({
            "folio": folio, "locus": locus, "language": language.get(folio, "?"), "units": units,
            "common": common, "zl_commas": zl_commas, "gc_commas": gc_commas, "gc_cuts": gc_cuts,
            "shared": zl_commas & gc_commas, "identical": zl_cuts == gc_cuts,
        })
    return lines


def totals(lines):
    gc_marked = sum(len(l["gc_commas"] & l["common"]) for l in lines)
    both = sum(len(l["shared"]) for l in lines)
    expected = sum(len(l["gc_commas"] & l["common"]) * len(l["zl_commas"] & l["common"])
                   / len(l["common"]) for l in lines)
    return both, gc_marked, expected


def gate(lines):
    both, gc_marked, expected = totals(lines)
    values = {
        "lines": len(lines), "shared_marks": both, "gc_marks_shared": gc_marked,
        "expected": f"{expected:.2f}",
        "gc_separators": sum(len(l["gc_cuts"]) for l in lines),
        "gc_commas": sum(len(l["gc_commas"]) for l in lines),
        "zl_commas": sum(len(l["zl_commas"]) for l in lines),
    }
    groups = {"A": lambda l: l["language"] == "A", "B": lambda l: l["language"] == "B",
              "identical": lambda l: l["identical"]}
    for name, keep in groups.items():
        chosen = [l for l in lines if keep(l)]
        both, gc_marked, expected = totals(chosen)
        values[name] = f"{len(chosen)} {both}/{gc_marked} {expected:.2f}"
    return [(name, want, values[name]) for name, want in PUBLISHED.items()]


if __name__ == "__main__":
    root, dl = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    rows = gate(build(root, dl, load_rule(root)))
    print("name,t744,rebuilt,pass")
    for name, want, got in rows:
        print(f"{name},{want},{got},{'yes' if str(want) == str(got) else 'no'}")
    sys.exit(0 if all(str(w) == str(g) for _n, w, g in rows) else 1)
