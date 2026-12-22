"""Sensitivity of the original matched token comparison to retained plant pairs."""
import csv
import json
from pathlib import Path
import random
import sys

args = sys.argv[:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t782_plant as old

root = Path(__file__).resolve().parents[1]/"results"
out = root/"t789"


def check(ok, why):
    if not ok:
        raise ValueError(why)


def pairsets(fault):
    with (root/"t783/pairs.csv").open() as f:
        scored = [r for r in csv.DictReader(f) if r["scored"] == "1"]
    a = [(r["group"], r["left"], r["right"]) for r in scored]
    b = [p for p, r in zip(a, scored) if r["unsupported"] == "none"]
    if fault == "pair":
        b.append(("arum", "f27r", "f42r"))
    c = [p for p in b if p[0] != "arum"]
    check(len(a) == len(set(a)) == 14 and set(a)-set(b) == {("arum", "f27r", "f42r")}
          and set(b)-set(c) == {("arum", "f28r", "f42r")}, "archived pairs")
    return {"a": a, "b": b, "c": c}


def subset(groups, expected):
    kept = []
    for g, pages, pairs in groups:
        edges = [(x, y) for x, y in pairs if (g, x, y) in expected]
        if edges:
            used = {p for edge in edges for p in edge}
            kept.append((g, [p for p in pages if p in used], edges))
    check(old.flat(kept) == expected, "pair identity and order")
    return kept


def reproduce(name, gate, scores, fault):
    original = root/"t782"
    checks = json.loads((original/f"gate_{name}.json").read_text())
    archived = json.loads((original/f"score_{name}.json").read_text())["tokens"]
    if fault == "archive":
        archived["all"]["p"] = -1
    check(gate == checks and scores == archived, name+" baseline")


def run(dl, fault):
    sets = pairsets(fault)
    lines = ["# Shared token fraction by pair set", "",
             "| Set | Reading | Pairs | Observed | Matched | Excess | p | Alpha | Plant / 20 | False / 20 | Gate |",
             "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
    for key, expected in sets.items():
        for name in old.READINGS:
            data, idx, groups = old.setup(dl, name)
            check(old.flat(groups) == sets["a"], "original input")
            selected = groups if key == "a" else subset(groups, expected)
            tokens = old.tab(data["words"])
            null = old.null_matrix(data, selected, idx, old.NULL, random.Random(old.SEED), tokens)
            gate = old.gate_one(data, name, selected, idx, null, tokens, old.ALPHA[name])
            scores = old.score_one(data, idx, selected, frozenset(), name)
            if key == "a":
                reproduce(name, gate, scores, fault)
            a = scores["all"]
            check(a["pairs"] == len(expected) and gate["null_mean"] == a["null_mean"], "matched draws")
            (out/f"{key}-{name}.json").write_text(json.dumps(dict(gate=gate, tokens=scores), indent=1)+"\n")
            delta = a["obs"]-a["null_mean"]
            line = (f"| {key} | {name} | {a['pairs']} | {a['obs']:.5f} | {a['null_mean']:.5f} | "
                    f"{delta:+.5f} | {a['p']:.5f} | {gate['alpha']} | {gate['plant_hits'][str(old.GATE_X)]} | "
                    f"{gate['false_hits']} | {'pass' if gate['testable'] else 'fail'} |")
            lines.append(line)
            print(line, flush=True)
    (out/"tables.md").write_text("\n".join(lines)+"\n")


if __name__ == "__main__":
    run(Path(args[4]), args[5] if len(args) > 5 else "")
