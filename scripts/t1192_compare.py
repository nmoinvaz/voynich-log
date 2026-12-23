"""T1192: compare the T813 replay with results/t813 and F900. Plan: results/t1192/plan.md.

Usage: t1192_compare.py DATA    DATA holds ivtff/; run from anywhere in the worktree.
Writes README.md, compare.csv.gz and replay/texts.sha256 under results/t1192.
"""
import csv
import gzip
import io
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OLD, T790 = ROOT / "results/t813", ROOT / "results/t790"
OUT = ROOT / "results/t1192"
NEW = OUT / "replay"
VARIANTS = ["V0", "V1", "V2", "V3", "V4"]
READINGS, CELLS = ["ZL3b", "IT2a"], ["pooled", "A", "B"]
HAND = {"README.md", "plan.md"}


def flat(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from flat(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from flat(v, f"{path}[{i}]")
    else:
        yield path, node


def values(path):
    text = path.read_text()
    if path.suffix == ".json":
        return list(flat(json.loads(text)))
    if path.suffix == ".csv":
        return [(f"r{i}c{j}", v) for i, row in enumerate(csv.reader(io.StringIO(text))) for j, v in enumerate(row)]
    return [(f"line{i + 1}", v) for i, v in enumerate(text.splitlines())]


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def load(base):
    out = {}
    for v in VARIANTS:
        score = json.loads((base / v / "score.json").read_text())
        counts = {r: json.loads((base / v / f"counts_{r}.json").read_text()) for r in READINGS}
        ctl = {(r, t, c): json.loads((base / v / f"control_{r}_{t}_{c}.json").read_text())
               for r in READINGS for t in ("bible", "pliny") for c in CELLS}
        out[v] = dict(score=score, counts=counts, ctl=ctl)
    return out


def main(data):
    names = sorted(str(p.relative_to(OLD)) for p in OLD.rglob("*") if p.is_file() and str(p.relative_to(OLD)) not in HAND)
    replayed = sorted(str(p.relative_to(NEW)) for p in NEW.rglob("*") if p.is_file() and p.name != "texts.sha256")
    assert names == replayed, set(names) ^ set(replayed)
    buf = io.StringIO()
    out = csv.writer(buf, lineterminator="\n")
    out.writerow(["file", "key", "logged", "replay", "same"])
    total = differ = identical = 0
    for name in names:
        a, b = values(OLD / name), values(NEW / name)
        assert [k for k, _ in a] == [k for k, _ in b], name
        identical += (OLD / name).read_bytes() == (NEW / name).read_bytes()
        for (k, x), (_, y) in zip(a, b):
            out.writerow([name, k, x, y, x == y])
            total += 1
            differ += x != y
    (OUT / "compare.csv.gz").write_bytes(gzip.compress(buf.getvalue().encode(), mtime=0))

    old, new = load(OLD), load(NEW)
    t790 = sorted(p.name for p in T790.glob("*.json"))
    same790 = sum((T790 / n).read_bytes() == (NEW / "V0" / n).read_bytes() for n in t790)

    texts = []
    for v in VARIANTS:
        rows = list(csv.DictReader((NEW / v / "inputs.csv").open()))
        texts += [f"{r['input_sha256']}  {v}/{r['file']}" for r in rows if r["mode"] != "control"]
    (NEW / "texts.sha256").write_text("\n".join(texts) + "\n")

    def cell(d, v, r, c):
        return d[v]["score"]["cells"][r][c]

    def margin(v, r, c="B", d=new):
        return cell(d, v, r, c)["X"] - cell(d, v, r, c)["bar"]

    def removed(v, r):
        return new["V0"]["counts"][r]["pooled"]["slots"] - new[v]["counts"][r]["pooled"]["slots"]

    every = [(v, r, c) for v in VARIANTS for r in READINGS for c in CELLS]
    groups = [m for line in (data / "ivtff/ZL3b-n.txt").read_text().splitlines()
              if re.match(r"<f\w+\.\d+,[^>]+>", line) for m in re.findall(r"\[([^][]*)\]", line) if ":" in m]

    def held(v, r):
        return [c for c in ("A", "B") if cell(new, v, r, c)["present"]]

    claims = [
        ("F900", "ZL B X, V0 to V1", "120 to 122", f"{cell(new, 'V0', 'ZL3b', 'B')['X']} to {cell(new, 'V1', 'ZL3b', 'B')['X']}"),
        ("F900", "ZL B bar, V0 to V1", "114.50 to 129.35", " to ".join(f"{cell(new, v, 'ZL3b', 'B')['bar']:.2f}" for v in ("V0", "V1"))),
        ("F900", "ZL B margins V0 to V4", "+5.50, -7.35, +9.80, +8.30, +7.75", ", ".join(f"{margin(v, 'ZL3b'):+.2f}" for v in VARIANTS)),
        ("F900", "IT2a B margins V0 to V4", "+2.80, +2.80, +6.75, +6.75, +6.75", ", ".join(f"{margin(v, 'IT2a'):+.2f}" for v in VARIANTS)),
        ("F900", "bracketed groups taking the second branch", "817", str(len(groups))),
        ("README", "of which ternaries", "3", str(sum(g.count(":") == 2 for g in groups))),
        ("F900", "pooled windows barriers remove, ZL and IT2a (V3)", "195, 69", f"{removed('V3', 'ZL3b')}, {removed('V3', 'IT2a')}"),
        ("F900", "cells where barriers change X (V2, V3 against V0; V4 against V1)", "0",
         str(sum(cell(new, v, r, c)["X"] != cell(new, b, r, c)["X"]
                 for v, b in (("V2", "V0"), ("V3", "V0"), ("V4", "V1")) for r in READINGS for c in CELLS))),
        ("F900", "variant and reading with B at or below its bar", "V1 ZL3b",
         ", ".join(f"{v} {r}" for v in VARIANTS for r in READINGS if not cell(new, v, r, "B")["present"])),
        ("F900", "pooled cells above their bar", "10 of 10", f"{sum(cell(new, v, r, 'pooled')['present'] for v in VARIANTS for r in READINGS)} of 10"),
        ("F900", "A cells above their bar", "0 of 10", f"{sum(cell(new, v, r, 'A')['present'] for v in VARIANTS for r in READINGS)} of 10"),
        ("F900", "gates finding 20 of 20 plants", "30 of 30", f"{sum(cell(new, *k)['detected'] == 20 for k in every)} of {len(every)}"),
        ("F900", "pooled Latin controls above their bar", "20 of 20",
         f"{sum(new[v]['ctl'][r, t, 'pooled']['present'] for v in VARIANTS for r in READINGS for t in ('bible', 'pliny'))} of 20"),
        ("F900", "V0 JSONs byte-identical to T790", "21", str(same790)),
        ("README", "readings with B alone above, outside V1 ZL3b", "9 of 9",
         f"{sum(held(v, r) == ['B'] for v in VARIANTS for r in READINGS if (v, r) != ('V1', 'ZL3b'))} of 9"),
        ("README", "V1 call", "mixed", new["V1"]["score"]["call"]),
    ]
    readme_rows = re.findall(r"^\| (V\d) [^|]*\|(.*)\|$", (OLD / "README.md").read_text(), re.M)
    assert len(readme_rows) == 5
    for v, rest in readme_rows:
        logged = [c.strip().replace("−", "-") for c in rest.split("|")]
        got = []
        for r in READINGS:
            s = cell(new, v, r, "B")
            got += [str(s["X"]), f"{s['null_mean']:.2f}", f"{s['bar']:.2f}", f"{margin(v, r):+.2f}"]
        claims.append(("README", f"B table row {v}: ZL X, mean, bar, margin, then IT2a", " / ".join(logged), " / ".join(got)))
    log = (OUT / "run.log").read_text().splitlines()
    claims.append(("F900", "second pass over every phase is byte-identical (verify exit code)", "0",
                   next(line for line in log if " verify " in line).split("exit ")[1].split()[0]))
    failed = sum(a != b for _, _, a, b in claims)
    supported = not differ and not failed and identical == len(names) and same790 == len(t790)
    bad = [line for line in log if (m := re.search(r"exit (\d+) \(expected (\d+)\)", line)) and m[1] != m[2]]
    assert not bad, bad
    seconds = sum(int(line.split()[-2]) for line in log)

    def pair(a, b):
        return [a, b]

    cells = [[v, r, c,
              *pair(old[v]["counts"][r][c]["slots"], new[v]["counts"][r][c]["slots"]),
              *pair(cell(old, v, r, c)["X"], cell(new, v, r, c)["X"]),
              *pair(f"{cell(old, v, r, c)['null_mean']:.2f}", f"{cell(new, v, r, c)['null_mean']:.2f}"),
              *pair(f"{cell(old, v, r, c)['bar']:.2f}", f"{cell(new, v, r, c)['bar']:.2f}"),
              *pair(cell(old, v, r, c)["detected"], cell(new, v, r, c)["detected"])] for v, r, c in every]
    ctls = [[v, r, c, t,
             old[v]["ctl"][r, t, c]["X"], new[v]["ctl"][r, t, c]["X"],
             f"{old[v]['ctl'][r, t, c]['bar']:.2f}", f"{new[v]['ctl'][r, t, c]['bar']:.2f}"]
            for v, r, c in every for t in ("bible", "pliny")]

    lines = [
        "# T1192 · Replay of T813", "",
        "[Issue 795](https://github.com/nmoinvaz/voynich-log/issues/795) · [Plan](plan.md) · [Graph](margins.svg) ·",
        "[Every value](compare.csv.gz) · [Replay outputs](replay/) · [Text digests](replay/texts.sha256)", "",
        (f"**{'Supported' if supported else 'Refuted'}.** {identical} of {len(names)} replayed files are byte-identical to "
         f"`results/t813/`, and {total - differ:,} of {total:,} values match. {len(claims) - failed} of {len(claims)} quoted "
         "claims in F900 and T813's README hold on the replay."),
        "The whole scope ran; no subset. T813's scripts and T790's script ran unchanged from a copied tree.",
        f"Steps took {seconds} s in one process. The solver is not called. No drift values.", "",
        (f"The {len(texts)} variant transcriptions were temporary. Their sha256, taken from the replayed `inputs.csv` files, "
         "are in `replay/texts.sha256`; each `inputs.csv` is byte-identical to T813's committed copy."), "",
        "![B margins logged and replayed](margins.svg)", "",
        "## Commands", "",
        "```sh", "scripts/t1192_run.sh WORK ~/Source/voynich-log/dl",
        "uv run -q --no-project python -I -B scripts/t1192_compare.py ~/Source/voynich-log/dl",
        "python3.14 -I -B scripts/t1192_graph.py", "```", "",
        "Inside WORK ([run.log](run.log), [stdout.log](stdout.log)). The last step is meant to fail.", "",
        "```", *log, "```", "",
        "`stdout.log` has the local scratch path replaced by `WORK`.", "",
        "## Quoted claims", "",
        *table(["Source", "Claim", "Logged", "Replay"], claims), "",
        "## Calls", "",
        *table(["Variant", "Call logged", "Call replay"], [[v, old[v]["score"]["call"], new[v]["score"]["call"]] for v in VARIANTS]), "",
        "## Cells", "",
        "Each pair is logged, then replay.", "",
        *table(["Variant", "Reading", "Cell", "Slots", "Slots", "X", "X", "Null mean", "Null mean", "Bar", "Bar", "Detected", "Detected"], cells), "",
        "## Latin controls", "",
        *table(["Variant", "Reading", "Cell", "Text", "X", "X", "Bar", "Bar"], ctls), "",
    ]
    (OUT / "README.md").write_text("\n".join(lines))
    print(f"files {identical}/{len(names)} values {total - differ}/{total} claims {len(claims) - failed}/{len(claims)} t790 {same790}/{len(t790)}")
    for c in claims:
        if c[2] != c[3]:
            print("DIFF", c)


main(Path(sys.argv[1]).expanduser().resolve())
