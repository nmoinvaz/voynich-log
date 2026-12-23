"""T822: copy the wrapper outputs into results/t822 and apply each finding's own rule.

Usage: t822_collect.py WORK RERUN_WORK
"""
import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE.parent
OUT = LOG / "results/t1242/replay"
WORK, RERUN = Path(sys.argv[1]), Path(sys.argv[2])
NAMES = {"f296": "t294.md", "f373": "t365.md", "f763": "t679.md"}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def copy():
    for v in ("V0", "V1"):
        d = OUT / v
        d.mkdir(parents=True, exist_ok=True)
        for f in ("f296", "f373", "f763"):
            shutil.copy2(WORK / v / "out" / f"{f}.log", d / NAMES[f])
        for p in sorted((WORK / v / "out").glob("f874-*.log")):
            shutil.copy2(p, d / p.name)
        for name in ("t782", "t789"):
            (d / name).mkdir(exist_ok=True)
            for p in sorted((WORK / v / "tree/results" / name).iterdir()):
                shutil.copy2(p, d / name / p.name)
        c = OUT / "companion" / v
        c.mkdir(parents=True, exist_ok=True)
        shutil.copy2(WORK / v / "out/f763x.log", c / "t679_x1000.md")
        for r in ("ZL3b", "IT2a"):
            shutil.copy2(WORK / v / f"tree/results/t782x/gate_{r}.json", c / f"t782_gate_{r}_x1000.json")
        for p in sorted((WORK / v / "tree/results/t789x").iterdir()):
            (c / "t789").mkdir(exist_ok=True)
            shutil.copy2(p, c / "t789" / p.name)
        shutil.copy2(WORK / v / "out/f880x.log", c / "t789_x1000.md")
    shutil.copy2(WORK / "V1/t658_zl3b_counts.csv", OUT / "t658_zl3b_counts.csv")


def rate(a, n):
    return a / n


def f296(v):
    rows = {}
    for line in (OUT / v / "t294.md").read_text().split("\n"):
        c = [x.strip() for x in line.split("|")]
        if len(c) > 6 and c[1].startswith(("page -> next", "quire end", "page -> random")):
            rows[c[1].split(" (")[0]] = (int(c[2]), int(c[3]), int(c[5]))
    n, q, r = rows["page -> next page"], rows["quire end -> next quire start"], rows["page -> random other page"]
    ratio = (rate(n[1], n[0]) / rate(r[1], r[0]), rate(n[2], n[0]) / rate(r[2], r[0]))
    ok = q[1] == 0 and q[2] == 0 and ratio[0] > 1 and ratio[1] > 1
    return dict(score=f"quire ends {q[1]}/{q[0]} exact, {q[2]}/{q[0]} one-edit; next page {n[1]}/{n[0]}, {n[2]}/{n[0]}; "
                f"random {r[1]}/{r[0]}, {r[2]}/{r[0]}; ratios {ratio[0]:.2f} exact, {ratio[1]:.2f} one-edit",
                gate="none", call="holds" if ok else "differs", rows=rows)


def f373(v):
    text = (OUT / v / "t365.md").read_text()
    verdicts = re.search(r"- Verdict: (.*)", text).group(1).strip()
    return dict(score=verdicts, gate="none", call=None)


def f763(v):
    text = (OUT / v / "t679.md").read_text()
    controls = re.findall(r"Formula calls for (\w+) · clean (\d+)/20, planted (\d+)/20", text)
    sec = text.split("## Concentration")[1].split("## Highest")[0]
    rows = [[x.strip() for x in l.split("|")][1:-1] for l in sec.split("\n") if l.startswith("| ") and "Reading" not in l and "---" not in l]
    verdicts = {(r[0], r[1]): (r[6], r[10], r[11]) for r in rows}
    ok = all(int(c) <= 1 and int(p) >= 18 for _, c, p in controls)
    return dict(score="; ".join(f"{k[0]} {k[1]} share {a} upper {b} {c}" for k, (a, b, c) in verdicts.items()),
                gate="controls " + ", ".join(f"{n} clean {c}/20 plant {p}/20" for n, c, p in controls),
                call="ok" if ok else "untestable", verdicts={f"{k[0]} {k[1]}": c for k, (_, _, c) in verdicts.items()})


def f874(v):
    d = OUT / v / "t782"
    text = (d / "tables.md").read_text()
    overall = re.search(r"Overall: \*\*(\w+)\*\*", text).group(1)
    gz = json.loads((d / "gate_ZL3b.json").read_text())
    gi = json.loads((d / "gate_IT2a.json").read_text())
    sz = json.loads((d / "score_ZL3b.json").read_text())["tokens"]["all"]
    si = json.loads((d / "score_IT2a.json").read_text())["tokens"]["all"]
    score = (f"ZL excess {sz['obs'] - sz['null_mean']:+.4f} p {sz['p']:.4f} (bar .0125), IT2a {si['obs'] - si['null_mean']:+.4f} "
             f"p {si['p']:.4f} (bar .05); overall {overall}")
    gate = (f"ZL plant {gz['plant_hits']['0.03']}/20 false {gz['false_hits']}/20 testable {gz['testable']}; "
            f"IT2a plant {gi['plant_hits']['0.03']}/20 false {gi['false_hits']}/20 testable {gi['testable']}")
    return dict(score=score, gate=gate, overall=overall, zl_gate=gz["testable"], it_gate=gi["testable"])


def f880(v):
    rows = {}
    for line in (OUT / v / "t789/tables.md").read_text().split("\n"):
        c = [x.strip() for x in line.split("|")]
        if len(c) > 12 and c[1] in "abc" and c[1]:
            rows[(c[1], c[2])] = dict(excess=float(c[6]), p=float(c[7]), alpha=float(c[8]), gate=c[11])
    zl_order = rows[("a", "ZL3b")]["excess"] > rows[("b", "ZL3b")]["excess"] > rows[("c", "ZL3b")]["excess"]
    it_order = rows[("a", "IT2a")]["excess"] > rows[("b", "IT2a")]["excess"] > rows[("c", "IT2a")]["excess"]
    zl_bar = any(rows[(k, "ZL3b")]["p"] <= .0125 and rows[(k, "ZL3b")]["gate"] == "pass" for k in "bc")
    score = "; ".join(f"{k[0]} {k[1]} {x['excess']:+.5f} p {x['p']:.5f} {x['gate']}" for k, x in rows.items())
    return dict(score=score, gate=" ".join(f"{k[0]}-{k[1][:2]}:{x['gate']}" for k, x in rows.items()),
                ok=zl_order and it_order and not zl_bar, rows=rows)


def main():
    copy()
    r = {v: dict(f296=f296(v), f373=f373(v), f763=f763(v), f874=f874(v), f880=f880(v)) for v in ("V0", "V1")}
    calls = {}
    a, b = r["V0"]["f296"], r["V1"]["f296"]
    calls["F296"] = b["call"]
    calls["F373"] = "holds" if r["V0"]["f373"]["score"] == r["V1"]["f373"]["score"] else "differs"
    a, b = r["V0"]["f763"], r["V1"]["f763"]
    calls["F763"] = "untestable" if b["call"] == "untestable" else ("holds" if a["verdicts"] == b["verdicts"] else "differs")
    a, b = r["V0"]["f874"], r["V1"]["f874"]
    calls["F874"] = "untestable" if not b["zl_gate"] else ("holds" if (a["overall"], a["zl_gate"], a["it_gate"]) == (b["overall"], b["zl_gate"], b["it_gate"]) else "differs")
    b = r["V1"]["f880"]
    calls["F880"] = "holds" if b["ok"] and r["V0"]["f880"]["ok"] else "differs"
    with (OUT / "verdicts.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["finding", "variant", "score", "gate", "call"])
        for k, key in (("F296", "f296"), ("F373", "f373"), ("F763", "f763"), ("F874", "f874"), ("F880", "f880")):
            for v in ("V0", "V1"):
                w.writerow([k, v, r[v][key]["score"], r[v][key]["gate"], calls[k] if v == "V1" else "reproduced"])
    with (OUT / "companion.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["finding", "variant", "item", "bar_20_draws", "result_20", "bar_1000_draws", "result_1000", "passes_1000"])
        for v in ("V0", "V1"):
            c = OUT / "companion" / v
            for res, tag in (("ZL3b", "t782_gate"), ("IT2a", "t782_gate")):
                g20 = json.loads((OUT / v / "t782" / f"gate_{res}.json").read_text())
                g = json.loads((c / f"t782_gate_{res}_x1000.json").read_text())
                ok = g["plant_hits"]["0.03"] >= 800 and g["false_hits"] <= 100
                w.writerow(["F874", v, f"{res} gate", "plant>=16/20, false<=2/20",
                            f"{g20['plant_hits']['0.03']}/20, {g20['false_hits']}/20", "plant>=800/1000, false<=100/1000",
                            f"{g['plant_hits']['0.03']}/1000, {g['false_hits']}/1000", ok])
            for k in "abc":
                for res in ("ZL3b", "IT2a"):
                    g20 = json.loads((OUT / v / "t789" / f"{k}-{res}.json").read_text())["gate"]
                    g = json.loads((c / "t789" / f"{k}-{res}.json").read_text())["gate"]
                    ok = g["plant_hits"]["0.03"] >= 800 and g["false_hits"] <= 100
                    w.writerow(["F880", v, f"set {k} {res} gate", "plant>=16/20, false<=2/20",
                                f"{g20['plant_hits']['0.03']}/20, {g20['false_hits']}/20", "plant>=800/1000, false<=100/1000",
                                f"{g['plant_hits']['0.03']}/1000, {g['false_hits']}/1000", ok])
            text = (c / "t679_x1000.md").read_text()
            t20 = (OUT / v / "t679.md").read_text()
            for res in ("ZL3b", "IT2a", "GC2a"):
                a = re.search(rf"Formula calls for {res} · clean (\d+)/20, planted (\d+)/20", t20)
                b = re.search(rf"Formula calls for {res} · clean (\d+)/1000, planted (\d+)/1000", text)
                ok = int(b.group(1)) <= 50 and int(b.group(2)) >= 900
                w.writerow(["F763", v, f"{res} controls", "clean<=1/20, plant>=18/20", f"{a.group(1)}/20, {a.group(2)}/20",
                            "clean<=50/1000, plant>=900/1000", f"{b.group(1)}/1000, {b.group(2)}/1000", ok])
    inputs = {n: sha(WORK / v / p) for n, v, p in (("ZL3b V0", "V0", "repo/voynich_20261028/data/ZL3b-n.txt"),
                                                    ("ZL3b V1", "V1", "repo/voynich_20261028/data/ZL3b-n.txt"),
                                                    ("IT2a", "V1", "repo/voynich_20261028/data/IT2a-n.txt"),
                                                    ("GC2a", "V1", "dl/ivtff/GC2a-n.txt"))}
    scripts = ["t294_catchwords.py", "t365_paragraph_formulas.py", "t679_pairs.py", "t782_plant.py", "t789_pairs.py",
               "t813_variants.py", "t822_wrap.py", "t822_run.sh", "t822_collect.py"]
    # byte identity of reruns and of V0 against the archive
    same = {}
    for v in ("V0", "V1"):
        names = [p for p in sorted((WORK / v / "out").glob("*.log"))] + [p for d in ("t782", "t789") for p in sorted((WORK / v / "tree/results" / d).iterdir())]
        same[v] = all((RERUN / p.relative_to(WORK)).read_bytes() == p.read_bytes() for p in names if (RERUN / p.relative_to(WORK)).exists())
    with (OUT / "manifest.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["kind", "name", "sha256"])
        for k, h in inputs.items():
            w.writerow(["input", k, h])
        for s in scripts:
            w.writerow(["script", s, sha(HERE / s)])
        for p in sorted(OUT.rglob("*")):
            if p.is_file() and p.name not in ("manifest.csv", "README.md"):
                w.writerow(["output", str(p.relative_to(OUT)), sha(p)])
    pairs = [(OUT / "V0/t294.md", LOG / "results/t294.md"), (OUT / "V0/t365.md", LOG / "results/t365.md"),
             (OUT / "V0/t679.md", LOG / "results/t679/tables.md")]
    for d in ("t782", "t789"):
        pairs += [(p, LOG / "results" / d / p.name) for p in sorted((OUT / "V0" / d).iterdir())]
    pairs += [(OUT / "V0" / f"f874-{t}.log", LOG / "results/t782" / f"{t}.log") for t in
              ("fixture", "gate_ZL3b", "gate_IT2a", "score_ZL3b", "score_IT2a", "fa_ZL3b", "fa_IT2a")]
    pairs += [(OUT / "V0/f874-report.log", LOG / "results/t782/report.log")]
    bad = [str(a.relative_to(OUT)) for a, b in pairs if a.read_bytes() != b.read_bytes()]
    json.dump(dict(calls=calls, rerun_V1_identical=same["V1"], V0_files_compared_to_archive=len(pairs),
                   V0_files_differing=bad), sys.stdout, indent=1)
    print()
    for v in ("V0", "V1"):
        for k in ("f296", "f373", "f763", "f874", "f880"):
            print(v, k, r[v][k]["score"][:400], "|", r[v][k]["gate"][:200])


main()
