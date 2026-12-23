"""T1590: compare every T628 and F704 number with the recount, under the tolerances in results/t1590/plan.md.
Usage: python3.14 -I -B t1590_checks.py RERUN_DIR
RERUN_DIR holds the output of T628's own controls stage."""
import csv, json, math, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT, OLD = ROOT / "results" / "t1590", ROOT / "results" / "t628"
rerun = Path(sys.argv[1]).resolve()

mine = json.loads((OUT / "counts.json").read_text())
old = json.loads((OLD / "controls.json").read_text())
md = (OLD / "controls.md").read_text().splitlines()
real = json.loads((OUT / "t615_real.json").read_text())
jl = (OLD / "controls.json").read_text().splitlines()
with open(ROOT / "findings.csv", newline="") as f:
    fline, f704 = next((i, r) for i, r in enumerate(f.read().splitlines(), 1) if r.startswith("F704,"))
f704 = next(csv.reader([f704]))
concl, evidence = f704[4], f704[5]
rows = []


def row(name, target, got, tol, ok, where, deciding=True):
    rows.append([name, target, got, tol, "yes" if ok else "no", "yes" if deciding else "no", where])


def json_line(path):
    """Line of the key reached by following path through controls.json."""
    i = 0
    for key in path:
        i = next(n for n in range(i, len(jl)) if jl[n].lstrip().startswith(f'"{key}":'))
    return f"results/t628/controls.json:{i + 1}"


def tolerance(se, digit):
    return 4 * math.sqrt(2) * se + digit / 2


def pooled_se(L, name, end):
    """A range end at 0 or 1: standard error from the pooled share over that draw's split one-offs."""
    draws = [d for d in mine[L][name]["draws"] if d[2]]
    d = (min if end == "low" else max)(draws, key=lambda x: x[3] / x[2])
    n, hits = d[2], d[3]
    p = (2 * hits + 1) / (2 * n + 2)
    return math.sqrt(p * (1 - p) / n)


def se_of(L, name, key):
    m = mine[L][name]
    if key in ("low", "high") and m[key] in (0, 1):
        return pooled_se(L, name, key)
    return m["se"][key]


def close(name, target, got, tol, where, deciding=True):
    row(name, f"{target:.6g}", f"{got:.6g}", f"{tol:.4g}", abs(got - target) <= tol, where, deciding)


def exact(name, target, got, where, deciding=True):
    row(name, target, got, "exact", target == got, where, deciding)


DRAWN = ("share", "low", "high", "share_both", "words", "splits", "local", "oneoff")
for L in "AB":
    for name in ("model", "planted", "flat"):
        for key in DRAWN:
            close(f"json {name} {L} {key}", old[L][name][key], mine[L][name][key], tolerance(se_of(L, name, key), 0),
                  json_line([L, name, key]), key != "share_both")
        for key in ("section_words", "empty_draws"):
            exact(f"json {name} {L} {key}", old[L][name][key], mine[L][name][key], json_line([L, name, key]))
        exact(f"json {name} {L} count_mismatch", old[L][name]["count_mismatch"],
              real["texts"][f"{name} {L}"]["mismatches"]["splits"], json_line([L, name, "count_mismatch"]))
    for key in ("planted_ratio", "flat_rel"):
        close(f"json {key} {L}", old[key][L], mine[L][key], tolerance(mine[L][f"{key}_se"], 0), json_line([key, L]))

COLUMNS = (("share", .001), ("low", .001), ("high", .001), ("splits", 1), ("local", 1), ("oneoff", 1))
for n, line in enumerate(md, 1):
    m = re.match(r"\| (model|planted|flat) \| ([AB]) \|(.*)\|$", line)
    if m:
        name, L = m[1], m[2]
        cells = [c.strip() for c in m[3].split("|")]
        for (key, digit), cell in zip(COLUMNS, cells):
            target = float(cell[:-1]) / 100 if cell.endswith("%") else float(cell)
            close(f"md {name} {L} {key}", target, mine[L][name][key], tolerance(se_of(L, name, key), digit),
                  f"results/t628/controls.md:{n}")
        exact(f"md {name} {L} empty_draws", int(cells[6]), mine[L][name]["empty_draws"], f"results/t628/controls.md:{n}")

gate1 = real["pass"]
gates = {"1": gate1, "2": mine["gates"]["planted"], "3": mine["gates"]["shuffled"]}
for n, line in enumerate(md, 1):
    m = re.match(r"([123])\. .*?: (pass|FAIL)", line)
    if m:
        exact(f"md gate {m[1]}", m[2], "pass" if gates[m[1]] else "FAIL", f"results/t628/controls.md:{n}")
    if line.startswith("Controls:"):
        exact("md call", "FAILED" in line, not all(gates.values()), f"results/t628/controls.md:{n}")
for key, got in (("ok", all(gates.values())), ("c1", gates["1"]), ("c2", gates["2"]), ("c3", gates["3"])):
    exact(f"json {key}", old[key], got, json_line([key]))


def found(pattern, text):
    m = re.search(pattern, text)
    assert m, pattern
    return [float(x) for x in m.groups()]


where = f"findings.csv:{fline}"
a, = found(r"reaches only ([\d.]+)x", concl)
close("F704 planted ratio A", a, mine["A"]["planted_ratio"], tolerance(mine["A"]["planted_ratio_se"], .01), where)
bar, b = found(r"needed ([\d.]+)x; B ([\d.]+)x", concl)
exact("F704 planted bar", bar, 1.5, where)
close("F704 planted ratio B", b, mine["B"]["planted_ratio"], tolerance(mine["B"]["planted_ratio_se"], .01), where)

lo, hi = found(r"about (\d+)-(\d+) split one-offs", concl)
for L in "AB":
    for name in ("model", "flat"):
        v = mine[L][name]["splits"]
        row(f"F704 about {lo:.0f}-{hi:.0f} split one-offs, {name} {L} median", f"{lo:.0f}-{hi:.0f}", v, "nearest 10",
            lo <= round(v, -1) <= hi, where)
    m = mine[L]["model"]
    row(f"F704 split one-offs per draw, model {L} (lowest-highest)", f"{lo:.0f}-{hi:.0f}",
        f"{m['splits_low']}-{m['splits_high']}", "reported", lo <= m["splits_low"] and m["splits_high"] <= hi, where, False)

al, ah, bl, bh = found(r"ranges (\d+)-(\d+)% \(A\) and (\d+)-(\d+)% \(B\)", concl)
for L, ends in (("A", (al, ah)), ("B", (bl, bh))):
    for key, t in zip(("low", "high"), ends):
        close(f"F704 model {L} {key}", t / 100, mine[L]["model"][key], tolerance(se_of(L, "model", key), .01), where)

before, after = found(r"halves the split one-offs \(A (\d+) to (\d+)\)", concl)
close("F704 split one-offs, model A", before, mine["A"]["model"]["splits"], tolerance(mine["A"]["model"]["se"]["splits"], 1), where)
close("F704 split one-offs, planted A", after, mine["A"]["planted"]["splits"], tolerance(mine["A"]["planted"]["se"]["splits"], 1), where)
for L in "AB":
    r = mine[L]["planted"]["splits"] / mine[L]["model"]["splits"]
    row(f"F704 plant halves split one-offs, {L}", "0.4-0.6", f"{r:.3f}", "range", .4 <= r <= .6, where)

values = (("model share", r"model share A ([\d.]+)%, B ([\d.]+)%", "model"),
          ("planted share", r"planted ([\d.]+)%, ([\d.]+)%", "planted"))
for label, pattern, name in values:
    for L, t in zip("AB", found(pattern, evidence)):
        close(f"F704 {label} {L}", t / 100, mine[L][name]["share"], tolerance(mine[L][name]["se"]["share"], .001), where)
for L, t in zip("AB", found(r"words shuffled ([+-][\d.]+)%, ([+-][\d.]+)%", evidence)):
    close(f"F704 words shuffled {L}", t / 100, mine[L]["flat_rel"], tolerance(mine[L]["flat_rel_se"], .001), where)

assert "equal T592's point in every draw" in f704[6]
row("F704 split counts equal T592 point in every draw", 0, sum(t["mismatches"]["splits"] for t in real["texts"].values()),
    "exact", gate1, where)
assert "controls.json identical" in f704[6]
for name in ("controls.json", "controls.md"):
    same = (rerun / name).read_bytes() == (OLD / name).read_bytes()
    row(f"F704 rerun: {name} identical", "identical", "identical" if same else "differs", "bytes", same, where,
        name == "controls.json")
assert "the Voynich was not scored" in f704[7]
exact("F704 Voynich not scored", True, "voynich" not in old["A"] and not all(gates.values()), where)

with open(OUT / "checks.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T628", "recount", "tolerance", "pass", "deciding", "where"])
    w.writerows(rows)
deciding = [r for r in rows if r[5] == "yes"]
failed = [r for r in deciding if r[4] == "no"]
print(f"rows {len(rows)}, deciding {len(deciding)}, deciding failed {len(failed)}")
for r in failed:
    print("FAIL", r)
for r in rows:
    if r[4] == "no" and r[5] == "no":
        print("reported only, outside:", r)
