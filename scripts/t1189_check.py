"""T1189: recount what t797's source.json does not carry. Plan: results/t1189/plan.md.

Usage: t1189_check.py REPO BIBLES SCRIPTS DL OUTDIR [T721|T724|T772|T778]
With a producer name, rebuilds its IT2a units and records which IVTFF files it opens. Without one, runs the four
in turn, rechecks the 18 one-word differences and the figures t797 quotes, and writes OUTDIR/check.json.
"""
import ast
import csv
import json
import re
import subprocess
import sys
from pathlib import Path

REPO, BIB, SCRIPTS, DL, OUT = (Path(a) for a in sys.argv[1:6])
ONE = sys.argv[6] if len(sys.argv) > 6 else ""


def units(name):
    opened = []
    sys.addaudithook(lambda e, a: opened.append(str(a[0]).replace(str(Path.home()), "~")) if e == "open" and str(a[0]).endswith("-n.txt") else None)
    sys.path.insert(0, str(SCRIPTS))
    base = [str(Path.home() / "Source/voynich-research"), str(BIB), str(SCRIPTS), str(DL), str(OUT)]
    sys.argv = ["x", *base, "gate"]
    if name == "T721":
        import t721_post as m
        n = len(m.reading_rows(DL, "IT2a")[0])
    elif name == "T724":
        import t724_partners as m
        n = len(m.load(DL, "IT2a"))
    elif name == "T772":
        import t772_restart as m
        n = len(m.units(m.T.data("IT2a"))[0])
    else:
        import t778_restart as m
        n = sum(u[3] for u in m.corpus(m.read(DL, "IT2a"))["units"])
    print(json.dumps(dict(units=n, opened=sorted(set(opened)))))


def one_apart():
    sys.path.insert(0, str(SCRIPTS))
    sys.argv = ["x", str(REPO), str(BIB), str(OUT), str(DL)]
    from t328_gap_junction import lines
    tree = ast.parse((SCRIPTS / "t797_source.py").read_text())
    ns = dict(re=re)
    exec(compile(ast.Module([f for f in tree.body if isinstance(f, ast.FunctionDef) and f.name == "loci"], []), "loci", "exec"), ns)
    path = DL / "ivtff" / "IT2a-n.txt"
    mine = {n: next((k for k, g in enumerate(r[3]) if g), None) for n, r in zip(ns["loci"](path), lines(path))}
    t793 = {}
    for r in csv.DictReader(open(REPO / "results/t793/alignment.csv")):
        if r["edition"] == "IT2a-n" and r["scope"] == "literal" and r["status"] != "lost" and r["word"] and int(r["word"]) >= 1:
            t793[r["locus"]] = min(int(r["word"]), t793.get(r["locus"], 10**9))
    text = {m[1]: m[2] for m in (re.match(r"<(f\w+\.\d+),[^>]*>\s*(.*)", x) for x in open(path, encoding="utf-8")) if m}
    out = {}
    for k in json.loads((OUT / "source.json").read_text())["differ_by_count_loci"]:
        before = text[k].split("<->")[0]
        out[k] = dict(loader=mine[k], t793=t793[k], question_mark_before_gap="?" in before, before_gap=before)
    return out


def main():
    if ONE:
        return units(ONE)
    res = dict(producers={})
    for t in ("T721", "T724", "T772", "T778"):
        p = subprocess.run([sys.executable, "-I", "-B", __file__, *sys.argv[1:6], t], capture_output=True, text=True)
        if p.returncode:
            sys.exit(f"{t}: {p.stderr}")
        res["producers"][t] = json.loads(p.stdout.splitlines()[-1])
    load = lambda p: json.loads((REPO / p).read_text())
    res["logged_values"] = {
        "F811 IT2a O/E": load("results/t721/score_IT2a.json")["post"]["oe"],
        "F811 IT2a p": load("results/t721/score_IT2a.json")["post"]["p"],
        "F870 IT2a D": load("results/t778/score_IT2a.json")["AB"]["d"],
    }
    d = one_apart()
    res["one_apart"] = d
    res["one_apart_summary"] = dict(n=len(d), t793_minus_loader_is_1=sum(v["t793"] - v["loader"] == 1 for v in d.values()),
                                    question_mark_before_gap=sum(v["question_mark_before_gap"] for v in d.values()))
    copy = Path.home() / "Source/voynich-research/voynich_20261028/data/IT2a-n.txt"
    res["research_IT2a_equals_dl"] = copy.read_bytes() == (DL / "ivtff/IT2a-n.txt").read_bytes()
    (OUT / "check.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "one_apart"}, indent=1))


main()
