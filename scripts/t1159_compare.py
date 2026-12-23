"""T1159: compare the replay with results/t614 and finding F712. Usage: t1159_compare.py
Writes files.csv, compare.csv (every JSON value) and quoted.md under results/t1159/."""
import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OLD, OUT = ROOT / "results/t614", ROOT / "results/t1159"
NEW = OUT / "replay"
JSONS = ["ctl1.json", "controls.json"] + [f"plant_{lo}_{lo + 25}.json" for lo in range(0, 200, 25)]
TEXTS = ["controls.md", "log_ctl1_.txt"] + [f"log_plant_{lo}.txt" for lo in range(0, 200, 25)]


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def write_csv(name, head, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def first_diff(a, b):
    for n, (x, y) in enumerate(zip(a.splitlines(), b.splitlines()), 1):
        if x != y:
            return n
    return min(len(a.splitlines()), len(b.splitlines())) + 1 if a != b else 0


files, cmp_rows = [], []
for name in JSONS + TEXTS:
    old, new = (OLD / name).read_bytes(), (NEW / name).read_bytes()
    line = first_diff(old.decode(), new.decode())
    files.append((name, len(old), len(new), hashlib.sha256(new).hexdigest(), old == new, line))
    if name in JSONS:
        a, b = dict(leaves(json.loads(old))), dict(leaves(json.loads(new)))
        for k in a.keys() | b.keys():
            cmp_rows.append((name, k, a.get(k), b.get(k), a.get(k) == b.get(k)))
write_csv("files.csv", ["file", "old_bytes", "new_bytes", "new_sha256", "byte_identical", "first_diff_line"], files)
write_csv("compare.csv", ["file", "path", "old", "new", "equal"], sorted(cmp_rows, key=lambda r: (JSONS.index(r[0]), r[1])))

old_c, new_c = json.loads((OLD / "controls.json").read_text()), json.loads((NEW / "controls.json").read_text())
f712 = next(r for r in csv.reader(open(ROOT / "findings.csv")) if r[0] == "F712")
quoted = [
    ("p < .05 in 6.0% of 200 page shuffles", f"{new_c['control1']['share_p_lt_05']:.1%}", 6.0, new_c["control1"]["share_p_lt_05"] * 100),
    ("49.5% of 200 plants (bar 80%)", f"{new_c['control2']['share_p_lt_05']:.1%}", 49.5, new_c["control2"]["share_p_lt_05"] * 100),
    ("rho SD 0.23 (controls.md)", f"{new_c['control1']['pool_sd']:.2f}", 0.23, round(new_c["control1"]["pool_sd"], 2)),
    ("95th pct +0.38 (controls.md)", f"{new_c['control1']['pool_q95']:+.2f}", 0.38, round(new_c["control1"]["pool_q95"], 2)),
    ("planted rho median +.40", f"{new_c['control2']['median_rho']:+.2f}", 0.40, round(new_c["control2"]["median_rho"], 2)),
    ("planted rho 5th pct +.13", f"{new_c['control2']['p5_rho']:+.2f}", 0.13, round(new_c["control2"]["p5_rho"], 2)),
    ("planted rho 95th pct +.58", f"{new_c['control2']['p95_rho']:+.2f}", 0.58, round(new_c["control2"]["p95_rho"], 2)),
]
md = ["| F712 quoted number | Replay | Quoted | Match |", "|---|---|---|---|"]
for label, shown, q, v in quoted:
    md.append(f"| {label} | {shown} | {q} | {'yes' if abs(q - v) < 1e-9 else 'NO'} |")
md += ["", f"Finding row text checked: `{f712[3][:60]}...`", f"F712 'controls failed' flag matches replay: {not new_c['pass']}"]
(OUT / "quoted.md").write_text("\n".join(md) + "\n")
bad = [r for r in cmp_rows if not r[4]]
print(f"{len(files)} files, {sum(f[4] for f in files)} byte-identical; {len(cmp_rows)} values, {len(bad)} differ")
for r in bad[:20]:
    print(r)
