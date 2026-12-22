"""Freeze T646 reproduction, selected gap inventory and readable sample audits."""
import argparse
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

ARGS = sys.argv[5:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t734_joined as previous
import t734_panel as panel
import t748_marks as marks
from t734_joined import row, table
from t757_edits import ROOT, METHODS, digest, fixture, generate, selection, verify


def streams(source, variant, target, masks):
    if variant == "full":
        parsed, counts = previous.parse_gc(source, variant="all")
    else:
        headers = marks.iv.read(source)[0]
        selected = {k: v for k, v in masks.items() if headers[k[0]].get("L") in ("A", "B")}
        parsed, counts = previous.parse_gc(source, selected, "only")
    serialized = previous.prev.units(target)
    for section in "AB":
        actual = [line for unit in serialized[section] for line in unit["lines"]]
        expected = [[tuple(previous.prev.glyphs("".join(w))) for w in line]
                    for unit in parsed[section] for line in unit["lines"]]
        verify(expected == actual, f"{variant} serialized stream {section}")
    return parsed, counts


def inventory(repo, dl, tmp, fault):
    fixture(fault)
    previous.fixture(fault)
    baseline = panel.verify(fault == "archive")
    keys = panel.panel.ROWS
    verify(len(keys) == 44 and all(baseline[k]["ZL"]["call"] == "replicates" for k in keys),
           "as-read ZL verdicts")
    control = ROOT / "control.md"
    verify(control.read_bytes() == (ROOT.parent / "t734/control.md").read_bytes(), "T734 control")
    with redirect_stdout(StringIO()):
        sites = marks.anchor(repo, dl, "")
    expected = {k: {i for i, shared in cuts.items() if shared} for k, (_, cuts) in sites.items()}
    verify({k: v for k, v in expected.items() if v} == selection(), "T744 native offsets")
    source = repo / previous.base.W.ZL
    verify(sum(r["seps"].count(",") for r in marks.iv.read(source)[1]
               if r["ltype"].startswith("P")) == 2460, "T735 separator inventory")
    previous.base.mx.setup(str(repo), str(dl))
    original, raw = previous.parse_gc(source)
    verify(original == previous.prev.units(source), "ZL scoring stream")
    counts = {"original": raw}
    print("# T757 · Reproduction and input inventory")
    print("\nThe T646 table reproduced byte for byte. All 44 as-read ZL rows replicate.")
    print("The T734 original T369 and paired checks matched. T744 shared offsets matched T748.")
    print(f"\nT734 control SHA-256 `{digest(control)}`.")
    table("SHA-256", "Reading Digest")
    row("original", digest(source))
    inputs = {}
    for variant in METHODS:
        path = tmp / f"{variant}.txt"
        totals, masks = generate(source, path, variant)
        row(variant, digest(path))
        inputs[variant] = totals
        _, counts[variant] = streams(source, variant, path, masks)
    table("File inventory", "Reading Scope Loci Commas Changed-loci Removed Merged-pieces Merged-groups Before After")
    for variant, totals in inputs.items():
        for scope in ("All", "Paragraph", "Other"):
            v = totals[scope]
            row(variant, scope, v["loci"], v["commas"], v["lines"], v["cuts"],
                v["cuts"]+v["groups"], v["groups"], v["before"], v["after"])
    table("T369 inventory", "Section Reading Removed Lines Words Glyphs Retokenized")
    for sec in "AB":
        for name, data in counts.items():
            row(sec, name, *(data[sec][k] for k in ("cuts", "lines", "groups", "glyphs", "retokenized")))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--mutate", choices=("chain", "cut", "edge", "mask", "pair", "archive"))
    args = parser.parse_args(ARGS)
    with TemporaryDirectory(dir=ROOT) as work:
        inventory(Path(sys.argv[1]), Path(sys.argv[4]), Path(work), args.mutate)
