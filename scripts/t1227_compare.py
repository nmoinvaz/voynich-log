"""T1227: compare the replay in results/t1227/replay with T771's committed files, README and F863. Writes compare.md."""
import csv
import json
import re
import subprocess
from pathlib import Path

root = Path(__file__).resolve().parents[1]
old, new = root / "results/t771", root / "results/t1227/replay"
ADDED = "fba08726"
bad = []


def row(*cells):
    return "| " + " | ".join(str(c).replace("|", "\\|") for c in cells) + " |"


def check(ok, what):
    if not ok:
        bad.append(what)
    return "same" if ok else "DIFFERS"


files = ["## Files", "", "| File | Comparison | Result |", "|---|---|---|"]
for f in sorted(old.iterdir()):
    n = f.name
    if n in ("plan.md", "README.md"):
        continue
    r = new / n
    if n.startswith("done."):
        a, b = f.read_text().split()[:3], r.read_text().split()[:3]
        files.append(row(n, "exit code", check(a == b, n)))
    elif "mutate" in n:
        norm = lambda s: re.sub(r'File "[^"]*/scripts/', 'File "scripts/', s)
        files.append(row(n, "bytes, script path normalized", check(norm(f.read_text()) == norm(r.read_text()), n)))
    else:
        files.append(row(n, "bytes", check(f.read_bytes() == r.read_bytes(), n)))
for r in sorted(new.glob("done.*")):
    if not (old / r.name).exists():
        p = subprocess.run(["git", "-C", str(root), "show", f"{ADDED}:results/t771/{r.name}"], capture_output=True, text=True)
        if p.returncode == 0:
            files.append(row(r.name, f"exit code, against {ADDED}", check(p.stdout.split()[:3] == r.read_text().split()[:3], r.name)))


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


js = ["## JSON values, leaf by leaf", "", "| File | Values | Equal |", "|---|---:|---:|"]
for f in sorted(old.glob("*.json")):
    a, b = dict(leaves(json.loads(f.read_text()))), dict(leaves(json.loads((new / f.name).read_text())))
    same = sum(k in b and b[k] == v and type(b[k]) is type(v) for k, v in a.items())
    check(same == len(a) == len(b), f.name)
    js.append(row(f.name, len(a), same))

load = lambda n: json.loads((new / f"{n}.json").read_text())
S = {n: load(f"score_{n}") for n in ("ZL3b", "IT2a")}
G = {n: load(f"gate_{n}") for n in ("ZL3b", "IT2a")}
C = load("count")
z, i = S["ZL3b"]["B"], S["IT2a"]["B"]
m, e, ref, near, far = z["main"], z["exact"], z["ref"], z["bins"][0], z["bins"][2]
f3 = lambda v: f"{v:.3f}"
s3 = lambda v: f"{v:+.3f}"
ci = lambda r: f"[{s3(r['lo'])}, {s3(r['hi'])}]"
calls = lambda: ", ".join(S[n]["A"]["call"] for n in S)
pair = lambda a, b: f"{a} and {b}"
gz, gi = G["ZL3b"], G["IT2a"]
nbin = sum(len(S[n][s]["bins"]) for n in S for s in S[n])

quoted = [
    ("README, F863", "call, ZL3b B", "neither", z["call"]),
    ("README, F863", "offset reuse O/E", "1.282", f3(m["off"]["oe"])),
    ("README, F863", "index reuse O/E", "1.173", f3(m["idx"]["oe"])),
    ("README, F863", "difference d", "+0.110", s3(m["d"])),
    ("README, F863", "95% interval of d", "[-0.041, +0.263]", ci(m)),
    ("README, F863", "ZL3b B gates, offset and index", "19 and 20", pair(gz["B"]["off"]["detected"], gz["B"]["idx"]["detected"])),
    ("README, F863", "IT2a B d", "+0.069", s3(i["main"]["d"])),
    ("README", "IT2a B interval", "[-0.078, +0.204]", ci(i["main"])),
    ("README", "IT2a B gates", "20 and 20", pair(gi["B"]["off"]["detected"], gi["B"]["idx"]["detected"])),
    ("README", "ZL3b A gates, offset and index", "14 and 16", pair(gz["A"]["off"]["detected"], gz["A"]["idx"]["detected"])),
    ("README", "IT2a A gates, offset and index", "10 and 13", pair(gi["A"]["off"]["detected"], gi["A"]["idx"]["detected"])),
    ("README, F863", "both A calls", "untestable, untestable", calls()),
    ("README", "planted d, ZL3b B offset plant", "+0.29", f"{gz['B']['off']['mean_d']:+.2f}"),
    ("README", "units with both neighbors", "7,084", f"{ref['units']:,}"),
    ("README, F863", "O/E at offset -1", "1.22", f"{ref['offm']['oe']:.2f}"),
    ("README", "O/E at offset", "1.28", f"{ref['off']['oe']:.2f}"),
    ("README, F863", "O/E at offset +1", "1.15", f"{ref['offp']['oe']:.2f}"),
    ("README", "O/E at index", "1.15", f"{ref['idx']['oe']:.2f}"),
    ("README", "exact hits, offset", "94", f"{e['off']['o']:.0f}"),
    ("README", "exact expected, offset", "68.9", f"{e['off']['e']:.1f}"),
    ("README, F863", "exact O/E, offset", "1.365", f3(e["off"]["oe"])),
    ("README", "exact hits, index", "90", f"{e['idx']['o']:.0f}"),
    ("README", "exact expected, index", "75.4", f"{e['idx']['e']:.1f}"),
    ("README", "exact O/E, index", "1.194", f3(e["idx"]["oe"])),
    ("README", "exact d", "+0.170", s3(e["d"])),
    ("README", "exact interval", "[-0.132, +0.483]", ci(e)),
    ("README", "near bin units", "2,147", f"{near['n']:,}"),
    ("README", "near bin offset O/E", "1.278", f3(near["off"]["oe"])),
    ("README", "near bin index O/E", "1.040", f3(near["idx"]["oe"])),
    ("README, F863", "near bin d", "+0.238", s3(near["d"])),
    ("README, F863", "near bin interval", "[+0.039, +0.456]", ci(near)),
    ("README", "far bin units", "4,596", f"{far['n']:,}"),
    ("README", "far bin offset O/E", "1.265", f3(far["off"]["oe"])),
    ("README", "far bin index O/E", "1.237", f3(far["idx"]["oe"])),
    ("README", "IT2a B near bin d", "+0.056", s3(i["bins"][0]["d"])),
    ("README, F863", "beside bin rows", "12", nbin),
]
for s, want in (("B", "7989"), ("A", "2523")):
    quoted.append(("plan.md", f"ZL3b {s} units", want, C["ZL3b"][s]["units"]))
for s, want in (("B", "7686"), ("A", "2264")):
    quoted.append(("plan.md", f"IT2a {s} units", want, C["IT2a"][s]["units"]))

t371 = (root / "results/t371/t371_ZL3b-n.md").read_text()
t922 = {(r[0], r[1]): r for r in (l.strip("| ").split(" | ") for l in (root / "results/t922/README.md").read_text().splitlines())
        if len(r) > 4 and r[0] in ("ZL3b", "IT2a")}
hit = re.search(r"\| Voynich B \| (\d+) \(([\d.]+),", t371)
other = [
    ("README", "T371 exact hits", "186", hit[1]),
    ("README, F863", "T371 exact O/E", "1.51", hit[2]),
    ("F863", "T922 B units that move, IT2a and ZL3b", "15 to 16%", f"{float(t922['IT2a', 'B'][4][:-1]):.0f} to {float(t922['ZL3b', 'B'][4][:-1]):.0f}%"),
]


full = {"planted d, ZL3b B offset plant": gz["B"]["off"]["mean_d"], "O/E at offset": ref["off"]["oe"]}
rounding = []


def result(what, a, b):
    """A quoted value that is the 3-decimal figure rounded again is a slip in the write-up, not a replay difference."""
    x = full.get(what)
    if str(a) != str(b) and x is not None and f"{float(f'{x:.3f}') + 1e-9:.2f}" == a.lstrip("+"):
        rounding.append(what)
        return f"rounded twice, exact value {x:.6f}"
    return check(str(a) == str(b), what)


def table(title, column, items):
    out = ["## " + title, "", f"| Where | Number | Quoted | {column} | Result |", "|---|---|---|---|---|"]
    return out + [row(w, what, a, b, result(what, a, b)) for w, what, a, b in items]


text = table("Numbers in T771's README, plan and F863", "Replay", quoted) + [""] + table("Quoted from other tasks (not rerun)", "Their committed result", other)

plan = ["## Expected counts in T771's plan.md", "", "| Cell | Partner and kind | plan.md | Replayed count.json | Rounded |", "|---|---|---:|---:|---:|"]
differ = 0
for line in (old / "plan.md").read_text().splitlines():
    c = [x.strip() for x in line.strip("|").split("|")]
    if len(c) != 7 or c[0].split()[0] not in C:
        continue
    n, s = c[0].split()
    for p, col in (("off", c[5]), ("idx", c[6])):
        for kind, v in zip(("both", "exact", "edit"), col.split(" / ")):
            x = C[n][s]["expected"][kind][p]
            if f"{x:.0f}" != v:
                differ += 1
                plan.append(row(f"{n} {s}", f"{p} {kind}", v, f"{x:.4f}", f"{x:.0f}"))
plan += ["", f"{differ} of 24 entries differ from the rounded value."]

commit = subprocess.run(["git", "-C", str(root), "diff", "--quiet", ADDED, "HEAD", "--", "scripts/t771_reuse.py", "results/t771/count.json"]).returncode
text += ["", *plan, "", *files, "", *js, "", f"Script and count.json unchanged since {ADDED}: {'yes' if commit == 0 else 'no'}.",
         f"Differences in files, JSON values and quoted numbers: {len(bad)}" + (f" ({', '.join(bad)})" if bad else "") + "."]
(root / "results/t1227/compare.md").write_text("# T1227 comparison\n\n" + "\n".join(text) + "\n")
print(f"differences {len(bad)} {bad}; README rounding {len(rounding)}; plan.md rounding {differ}")
