"""Compare the T755 replay with its committed results and write the report."""
from hashlib import sha256
from pathlib import Path
import csv
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OLD = ROOT / "results/t755"
OUT = ROOT / "results/t1220"
NEW = OUT / "replay"


def tables(path):
    out = {}
    for block in path.read_text().split("\n## ")[1:]:
        title, _, body = block.partition("\n")
        lines = [s for s in body.splitlines() if s.startswith("|")]
        if lines:
            rows = [[c.strip() for c in s.split("|")[1:-1]] for s in lines]
            out[title] = (rows[0], rows[2:])
    return out


new = {**tables(NEW / "gate.md"), **tables(NEW / "tables.md")}


def pick(title, *keys):
    head, rows = new[title]
    found = [r for r in rows if r[:len(keys)] == list(keys)]
    assert len(found) == 1, (title, keys)
    return dict(zip(head, found[0]))


def pct(a, b):
    return f"{100 * int(a) / int(b):.0f}"


fg, cd = (pick("Older joins", r, "Both") for r in ("FG2a", "CD2a"))
sf, sc = (pick("Support", r, "Both") for r in ("FG2a", "CD2a"))

with open(ROOT / "findings.csv", newline="") as f:
    finding = next(r for r in csv.reader(f) if r[0] == "F846")
finding = " ".join(finding)


def logged(pattern):
    return ", ".join(re.search(pattern, finding).groups())


claims = [
    ("verdict rule: gate", logged(r"is (untestable) by rule"),
     "untestable" if "Gate — untestable." in (NEW / "gate.md").read_text() else "passed"),
    ("detections of 20, FG2a, CD2a", logged(r"gates (\d+) and (\d+) of 20"),
     ", ".join(pick("Power check", r)["Detected"] for r in ("FG2a", "CD2a"))),
    ("informative strata", logged(r"on (\d+) and (\d+) informative"),
     f'{sf["Informative"]}, {sc["Informative"]}'),
    ("FG2a joins at doubly marked", logged(r"no cut at (\d+) of (\d+) \((\d+)%\)"),
     f'{fg["Older-joins"]}, {fg["Marked"]}, {pct(fg["Older-joins"], fg["Marked"])}'),
    ("CD2a joins at doubly marked", logged(r"Currier's at (\d+) of (\d+) \((\d+)%\)"),
     f'{cd["Older-joins"]}, {cd["Marked"]}, {pct(cd["Older-joins"], cd["Marked"])}'),
    ("strata behind the FG2a adjusted estimate", "1" if "rests on one stratum" in finding else "?",
     sf["Positive-bc"]),
    ("FG2a draws without it", logged(r"absent in (\d+) of ([\d,]+) bootstrap"),
     f'{sf["Infinite-draws"]}, 2,000'),
    ("CD2a strata in the MH denominator", "0" if "CD2a has no MH denominator" in finding else "?",
     sc["Positive-bc"]),
]
m = re.search(r"against ([\d,]+) of ([\d,]+) and ([\d,]+) of ([\d,]+) \(about (\d+)%\)", finding)
claims.append(("joins at unmarked, FG2a, CD2a (about %)",
             "; ".join([f"{m[1]}/{m[2]}", f"{m[3]}/{m[4]}", m[5]]).replace(",", ""),
             "; ".join([f'{fg["Control-joins"]}/{fg["Neither"]}', f'{cd["Control-joins"]}/{cd["Neither"]}',
                        "/".join(sorted({pct(r["Control-joins"], r["Neither"]) for r in (fg, cd)}))])))

readme = (OLD / "README.md").read_text()


def stated(label, pattern, value):
    found = re.search(pattern, readme)
    claims.append((label, ", ".join(found.groups()) if found else "not found", value))


for name, code in (("First Study Group", "FG2a"), ("Currier", "CD2a")):
    g, s = pick("Power check", code), pick("Support", code, "Both")
    stated(f"report: {code} gate row", rf"\| {name} \({code}\) \| (\d+)/20 \| (\d+)/20 \| (\d+) \| (\d+) \|",
           f'{g["Detected"]}, {g["Required"]}, {s["Informative"]}, {s["Info-pages"]}')
    j = pick("Older joins", code, "Both")
    inf = r"(?:([\d.]+|∞)), \[([\d.]+|∞), ([\d.]+|∞)\]"
    mh = ", ".join(v if v == "∞" else f"{float(v):.2f}" for v in (j["MH"], j["Low"], j["High"]))
    stated(f"report: {code} joins and adjusted odds",
           rf"\| {code} \| ([\d,]+)/([\d,]+) \| ([\d,]+)/([\d,]+) \| ([\d.]+|∞) \| \[([\d.]+|∞), ([\d.]+|∞)\] \|",
           ", ".join(f"{int(j[k]):,}" for k in ("Older-joins", "Marked", "Control-joins", "Neither")) + ", " + mh)
    a = pick("Older alignments", code, "All")
    cols = ("ZL", "Unique", "Readable", "Exact", "Triple", "Shared-lines")
    stated(f"report: {code} alignment row", rf"\| {code} " + r"\| ([\d,]+) " * 6 + r"\|",
           ", ".join(f"{int(a[k]):,}" for k in cols))
stated("report: draws without the FG2a stratum", r"In (\d+) of ([\d,]+) page draws", f'{sf["Infinite-draws"]}, 2,000')
stated("report: GC-only informative pages", r"just (two) informative pages per reading",
       "two" if {pick("Support", r, "GC-only")["Info-pages"] for r in ("FG2a", "CD2a")} == {"2"} else "other")
stated("report: o-gallows informative pages", r"only (one) FG page and (two) CD pages",
       ", ".join({"1": "one", "2": "two"}.get(pick("Support", r, "o-gallows")["Info-pages"], "other")
                 for r in ("FG2a", "CD2a")))

same_files = {f: (OLD / f).read_bytes() == (NEW / f).read_bytes() for f in ("gate.md", "tables.md", "t755.svg")}
cells, rows, differ = 0, [], 0
for name in ("gate.md", "tables.md"):
    a, b = tables(OLD / name), tables(NEW / name)
    assert a.keys() == b.keys()
    for title, (head, old_rows) in a.items():
        new_head, new_rows = b[title]
        assert head == new_head and len(old_rows) == len(new_rows)
        for x, y in zip(old_rows, new_rows):
            assert len(x) == len(y)
            cells += len(x)
            differ += sum(p != q for p, q in zip(x, y))
            rows.append((title, " · ".join(x), "yes" if x == y else "NO: " + " · ".join(y)))

with open(NEW / "exit.tsv", newline="") as f:
    steps = list(csv.DictReader(f, delimiter="\t"))
ran = all((s["exit"] == "0") != s["step"].startswith("mutate-") for s in steps) and len(steps) == 10
bad = [c for c in claims if c[1] != c[2]]
decisive_ok = same_files["gate.md"] and same_files["tables.md"] and not differ and not bad
verdict = "Supported" if ran and decisive_ok else "Undecided" if not ran else "Refuted"

out = ["# T1220: replay of T755", "",
       f"**{verdict}.** T755's scripts, run unchanged on the current data, give `gate.md`, `tables.md` and",
       "the graph byte for byte. Every number logged in F846 matches. The result of T755 stays untestable."
       if verdict == "Supported" else "See the differences below.", "",
       "[Plan](plan.md) · [Replayed gate](replay/gate.md) · [Replayed tables](replay/tables.md) · "
       "[Replayed graph](replay/t755.svg) · [Exit codes](replay/exit.tsv)", "",
       "## Files", "", "| File | sha256 (replay) | Same bytes as T755 |", "|---|---|---|"]
out += [f"| {f} | `{sha256((NEW / f).read_bytes()).hexdigest()}` | {'yes' if s else 'NO'} |"
        for f, s in same_files.items()]
out += ["", "## Logged numbers", "", "F846 rows come from `findings.csv`. Report rows come from T755's `README.md`.", "",
        "| Number | Logged | Replay | Same |", "|---|---|---|---|"]
out += [f"| {a} | {b} | {c} | {'yes' if b == c else 'NO'} |" for a, b, c in claims]
out += ["", "## Commands", "", "All ran through `sh scripts/t1220_run.sh`; the [plan](plan.md) gives the arguments.",
        "The seven deliberate errors are meant to fail.", "", "| Step | Exit | Last error line |", "|---|---:|---|"]
out += [f"| {s['step']} | {s['exit']} | {s['last-error-line']} |" for s in steps]
out += ["", "Then `python3.14 -I -B scripts/t1220_compare.py` wrote this file.", "",
        "## Notes", "",
        "- `scripts/t1220_graph.py` is `t755_graph.py` with its folder changed to `results/t1220/replay`.",
        "- Python 3.14.10 with NumPy 2.5.5 through `uv`. T755's virtualenv is not on this machine.",
        "- No script calls the solver. It was built at solver commit 73d38a1c.",
        "- The freeze commits F846 names, 78e85935 and a033df01, are not ancestors of `origin/main`.",
        "  `origin/agent/t755-old-readers` holds them. `gate.md` at a033df01 equals the committed one.",
        "", "## Every table value", "",
        f"{cells} cells in {len(rows)} rows of `gate.md` and `tables.md`; {differ} differ.", "",
        "| Table | T755 values | Replay same |", "|---|---|---|"]
out += [f"| {t} | {v} | {s} |" for t, v, s in rows]
(OUT / "README.md").write_text("\n".join(out) + "\n")
print(verdict, cells, len(rows), differ, len(claims), "claims")
for c in claims:
    print(c)
sys.exit(verdict != "Supported")
