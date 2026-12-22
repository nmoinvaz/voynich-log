"""Recompute the matched-page ending statistic beside the historical panel."""
import json
from math import isclose, sqrt
from pathlib import Path
from statistics import mean
import sys
from tempfile import TemporaryDirectory

ARGS = sys.argv[5:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t757_input import streams, previous, row, table
from t757_edits import ROOT, METHODS, generate, verify, digest
from t757_rows import check_gate

NAMES = ("original", *METHODS)
base = previous.base


def compute(name, folder):
    source = Path(sys.argv[1]) / base.W.ZL
    dl = Path(sys.argv[4])
    check_gate(source, "original")
    base.mx.setup(sys.argv[1], str(dl))
    verify(base.G.PAGE, "within-page exchanges")
    reference = [previous.prev.units(p) for p in previous.prev.paths(dl, folder)]
    if name == "original":
        path = source
        sample = reference[0]
        single = ROOT.parent / "t646/zl/t369.out"
    else:
        path = folder / "joined.txt"
        _, masks = generate(source, path, name)
        check_gate(path, name)
        sample, _ = streams(source, name, path, masks)
        verify(sample == previous.prev.units(path), "serialized panel input differs")
        single = ROOT / name / "all/t369/t369.out"
    results = {"input": digest(path)}
    for sec in "AB":
        blocks = base.blocks(u["page"] for reading in reference for u in reading[sec])
        values, jack = previous.estimate(sample[sec], blocks)
        t369 = previous.single_value(single.read_text(), sec)
        if name == "original":
            check = " | ".join(f"{v:.6f}" for v in (mean(values), min(values), max(values), base.se(0, jack)))
            verify(f"| {sec} | ZL | {t369} | {check} |" in (ROOT / "control.md").read_text(),
                   "original ending statistic")
        if sec == "A":
            verify(f"{values[0]:.3f}" == t369, "T369 initial seed")
        results[sec] = [t369, values, jack]
    return results


def read(name):
    data = json.loads((ROOT / f"end-{name}.json").read_text())
    verify(f"| {name} | {data['input']} |" in (ROOT / "inventory.md").read_text(), "paired input")
    for sec in "AB":
        _, values, jack = data[sec]
        verify(len(values) == 10 and len(jack) == 20, "paired sample sizes")
    return data


def report(fault=False):
    scores = {name: read(name) for name in NAMES}
    print("# T757 · Paired ending ratios")
    table("Matched page deletions", "Section Reading T369 Mean-R Min Max SE Change Paired-SE Distance")
    for sec in "AB":
        _, left, ref = scores["original"][sec]
        for name, record in scores.items():
            single, values, jack = record[sec]
            details = [f"{v:.6f}" for v in (mean(values), min(values), max(values), base.se(0, jack))]
            contrast = ["—"]*3
            if name != "original":
                diff, se, distance = previous.paired((values, jack), (left, ref))
                independent = [a-b for a, b in zip(jack, ref[::-1] if fault else ref, strict=True)]
                direct = sqrt(19/20*sum((v-mean(independent))**2 for v in independent))
                verify(isclose(direct, se, rel_tol=1e-12), "matched page error")
                contrast = [f"{diff:+.6f}", f"{se:.6f}", f"{distance:+.4f}"]
                if name == "full" and sec == "A":
                    passes = previous.decision(mean(values), diff, se)
            row(sec, name, single, *details, *contrast)
    print("\nFull joins in A " + ("meet" if passes else "miss") + " the T734 distance criterion.")


if __name__ == "__main__":
    if ARGS in (["report"], ["report", "--mutate=pair"]):
        report(len(ARGS) > 1)
    else:
        names = ARGS or NAMES
        verify(set(names) <= set(NAMES), "unknown reading")
        for name in names:
            with TemporaryDirectory(dir=ROOT) as tmp:
                result = compute(name, Path(tmp))
                text = json.dumps(result, indent=1)+"\n"
                target = ROOT / f"end-{name}.json"
                if target.exists():
                    verify(target.read_text() == text, "ending estimates changed")
                else:
                    target.write_text(text)
                print(name, "ending estimates verified", flush=True)
