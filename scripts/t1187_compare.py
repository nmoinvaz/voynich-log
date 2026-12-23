"""Writes results/t1187/README.md: every T790 number beside its replayed value."""
import json
import statistics as st
from pathlib import Path

OLD, NEW = Path("results/t790"), Path("results/t1187/replay")
READINGS, CELLS, TEXTS = ("ZL3b", "IT2a"), ("pooled", "A", "B"), ("bible", "pliny")
jl = lambda p: json.loads(p.read_text())
mean = st.fmean
bad = []


def fmt(v):
    return f"{v:.6g}" if isinstance(v, float) else str(v)


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(r) + " |" for r in rows] + [""]


def pairs(head, keys, get):
    """One row per key; get(dir, key) returns {name: value}. Each cell shows one value when both runs agree."""
    rows, names = [], None
    for k in keys:
        a, b = get(OLD, k), get(NEW, k)
        names = names or list(a)
        cells = []
        for n in names:
            if a[n] == b[n]:
                cells.append(fmt(a[n]))
            else:
                bad.append((k, n, a[n], b[n])); cells.append(f"**{fmt(a[n])} / {fmt(b[n])}**")
        rows.append([*k, *cells])
    return table(head + names, rows), len(rows) * len(names)


def counts(d, k):
    c = jl(d / f"counts_{k[0]}.json")[k[1]]
    return {"Pages": c["pages"], "Words": c["words"], "Slots": c["slots"]}


def gate(d, k):
    g = jl(d / f"gate_{k[0]}_{k[1]}.json")
    return {"Bar": g["bar"], "Null mean": mean(g["neg"]), "Planted median": sorted(g["planted"])[10], "Detected": g["detected"],
            "Gate": g["gate"], "Within bar": g["bar_within"], "Within null mean": mean(g["neg_within"])}


def control(d, k):
    c = jl(d / f"control_{k[0]}_{k[1]}_{k[2]}.json")
    return {"Start": c["start"], "Words": c["words"], "X": c["X"], "Within": c["within"], "Bar": c["bar"],
            "Null mean": mean(c["neg"]), "Within bar": c["bar_within"], "Above": c["present"]}


def score(d, k):
    c = jl(d / "score.json")["cells"][k[0]][k[1]]
    return {"X": c["X"], "Null mean": c["null_mean"], "Bar": c["bar"], "Above": c["present"], "Within": c["within"],
            "Within null mean": c["within_null_mean"], "Within bar": c["bar_within"], "Within above": c["within_present"]}


rc = [(r, c) for r in READINGS for c in CELLS]
rtc = [(r, t, c) for r in READINGS for t in TEXTS for c in CELLS]
sections, scalars = [], 0
for title, head, keys, get in [("Counts", ["Reading", "Cell"], rc, counts), ("Gates", ["Reading", "Cell"], rc, gate),
                               ("Latin controls", ["Reading", "Text", "Cell"], rtc, control), ("Observed", ["Reading", "Cell"], rc, score)]:
    t, n = pairs(head, keys, get); sections += [f"### {title}", ""] + t; scalars += n

draws = 0
for f in sorted([*OLD.glob("gate_*.json"), *OLD.glob("control_*.json")]):
    a, b = jl(f), jl(NEW / f.name)
    for key in ("neg", "neg_within", "planted"):
        if key in a:
            draws += len(a[key])
            if a[key] != b[key]: bad.append((f.name, key, a[key], b[key]))
call_old, call_new = jl(OLD / "score.json")["call"], jl(NEW / "score.json")["call"]
if call_old != call_new: bad.append(("call", "", call_old, call_new))

sc = jl(NEW / "score.json")["cells"]
cn = {r: jl(NEW / f"counts_{r}.json") for r in READINGS}
gt = {k: jl(NEW / f"gate_{k[0]}_{k[1]}.json") for k in rc}
ct = {k: jl(NEW / f"control_{k[0]}_{k[1]}_{k[2]}.json") for k in rtc}
X = lambda r, c: sc[r][c]["X"]
nm = lambda r, c: sc[r][c]["null_mean"]
bar = lambda r, c: sc[r][c]["bar"]
rel = lambda x, m: 100 * (x - m) / m
excess = X("ZL3b", "pooled") - nm("ZL3b", "pooled")
rate = excess / ((sorted(gt["ZL3b", "pooled"]["planted"])[10] - mean(gt["ZL3b", "pooled"]["neg"])) / .005)
ctl_margin = [100 * (ct[r, t, "pooled"]["X"] - ct[r, t, "pooled"]["bar"]) / mean(ct[r, t, "pooled"]["neg"]) for r in READINGS for t in TEXTS]

claims = []


def claim(where, what, logged, got, holds):
    claims.append([where, what, logged, got, "yes" if holds else "**no**"])
    if not holds: bad.append((where, what, logged, got))


def near(where, what, logged, value, places):
    claim(where, what, f"{logged:.{places}f}", f"{value:.{places + 2}f}" if places else f"{value:g}", abs(value - logged) <= .5 * 10 ** -places + 1e-9)


for r, c, what, logged, value, places in [
        ("ZL3b", "pooled", "X", 195, X, 0), ("ZL3b", "pooled", "null mean", 166.3, nm, 1), ("ZL3b", "pooled", "bar", 184.5, bar, 1),
        ("IT2a", "pooled", "X", 172, X, 0), ("IT2a", "pooled", "null mean", 140.6, nm, 1), ("IT2a", "pooled", "bar", 169.0, bar, 1),
        ("ZL3b", "B", "X", 120, X, 0), ("ZL3b", "B", "bar", 114.5, bar, 1), ("IT2a", "B", "X", 112, X, 0), ("IT2a", "B", "bar", 109.2, bar, 1),
        ("ZL3b", "A", "X", 48, X, 0), ("ZL3b", "A", "null mean", 47.3, nm, 1)]:
    near("F884", f"{r} {c} {what}", logged, value(r, c), places)
near("F884", "ZL3b pooled excess %", 17, rel(X("ZL3b", "pooled"), nm("ZL3b", "pooled")), 0)
near("F884", "IT2a pooled excess %", 22, rel(X("IT2a", "pooled"), nm("IT2a", "pooled")), 0)
for t, name, logged in [("bible", "Latin Bible", 18), ("pliny", "Pliny", 22)]:
    near("F884", f"{name} ZL3b pooled excess %", logged, rel(ct["ZL3b", t, "pooled"]["X"], mean(ct["ZL3b", t, "pooled"]["neg"])), 0)
claim("F884", "excess slots, ZL3b pooled", "about 28", f"{excess:.2f}", 28 <= excess < 29)
near("F884", "slots, ZL3b pooled", 17512, cn["ZL3b"]["pooled"]["slots"], 0)
near("F884", "plant rate equal to the excess", .0016, rate, 4)
claim("F884", "that rate over .005", "a third", f"{rate / .005:.3f}", .28 <= rate / .005 <= .38)
for r, logged in (("ZL3b", 6), ("IT2a", 2)):
    near("F884", f"{r} pooled margin over bar, % of null mean", logged, 100 * (X(r, "pooled") - bar(r, "pooled")) / nm(r, "pooled"), 0)
claim("F884", "control pooled margins, % of null mean", "15-21", f"{min(ctl_margin):.2f} to {max(ctl_margin):.2f}",
      (round(min(ctl_margin)), round(max(ctl_margin))) == (15, 21))
near("F884", "IT2a pooled margin in slots", 3, X("IT2a", "pooled") - bar("IT2a", "pooled"), 0)
claim("F884", "call", "one language's, B", f"{call_new}; held: " + ", ".join(c for c in ("A", "B") if all(sc[r][c]["present"] for r in READINGS)),
      call_new == "one language's" and all(sc[r]["B"]["present"] and not sc[r]["A"]["present"] for r in READINGS))
claim("F884", "gates", "20 of 20 in all 12 cells", f"20 of 20 in all {len(gt)} gate cells", len(gt) == 12 and all(g["detected"] == 20 for g in gt.values()))
claim("F884", "controls above their bars", "all 12 cells", f"{sum(c['present'] for c in ct.values())} of {len(ct)}", all(c["present"] for c in ct.values()))
claim("F884", "within-page pooled above its bar", "neither reading", str([sc[r]["pooled"]["within_present"] for r in READINGS]),
      not any(sc[r]["pooled"]["within_present"] for r in READINGS))
claim("T790 row", "ZL3b pages, slots", "173, 17512", f"{cn['ZL3b']['pooled']['pages']}, {cn['ZL3b']['pooled']['slots']}",
      (cn["ZL3b"]["pooled"]["pages"], cn["ZL3b"]["pooled"]["slots"]) == (173, 17512))
for r, w, b in (("ZL3b", 10, 11.15), ("IT2a", 9, 9.15)):
    near("report text", f"{r} pooled within-page repeats", w, sc[r]["pooled"]["within"], 0)
    near("report text", f"{r} pooled within-page bar", b, sc[r]["pooled"]["bar_within"], 2)
claim("report text", "within-page B above", "ZL3b only", str([r for r in READINGS if sc[r]["B"]["within_present"]]),
      [r for r in READINGS if sc[r]["B"]["within_present"]] == ["ZL3b"])
near("report text", "A pages", 114, cn["ZL3b"]["A"]["pages"], 0)
near("report text", "B pages", 59, cn["ZL3b"]["B"]["pages"], 0)
near("report text", "B slots", 9425, cn["ZL3b"]["B"]["slots"], 0)
near("report text", "ZL3b A excess %", 1.5, rel(X("ZL3b", "A"), nm("ZL3b", "A")), 1)
near("report text", "IT2a A excess %", 7.7, rel(X("IT2a", "A"), nm("IT2a", "A")), 1)

decisive = [b for b in bad if b[1] != "gates"]
if decisive:
    raise SystemExit(f"decisive differences: {decisive}")

files = sorted(p.relative_to(OLD).as_posix() for p in OLD.rglob("*") if p.is_file())
differ = [f for f in files if (OLD / f).read_bytes() != (NEW / f).read_bytes()]
a, b = (OLD / "t790.svg").read_text().splitlines(), (NEW / "t790.svg").read_text().splitlines()
lines = [i + 1 for i, (x, y) in enumerate(zip(a, b)) if x != y]
if differ != ["t790.svg"] or len(a) != len(b) or len(lines) != 1:
    raise SystemExit(f"unexpected file differences: {differ} {lines}")
host = lambda s: s.split(">")[1].split("<")[0]

md = ["# T1187: replay of T790", "",
      "**Verdict: supported.** Every number T790's scripts wrote reproduces exactly on macmini (arm64); T790 ran on dh170 (x86).", "",
      f"* {len(files) - 3} of the {len(files) - 2} replayed files are byte-identical to `results/t790/`, including every JSON, the old logs and `REPORT.md`.",
      f"* `t790.svg` differs on line {lines[0]} only, the host footnote: `{host(a[lines[0] - 1])}` became `{host(b[lines[0] - 1])}`.",
      f"* {scalars} table values and {draws} raw null and planted draws are equal. The call is again **{call_new}**.", "",
      "## Two wording errors in the old record", "",
      "Neither changes a number or the call. Nothing outside `results/t1187/` was edited.", "",
      f"1. F884 (`findings.csv:885`) says the gates were 20 of 20 \"in all 12 cells\". There are {len(gt)} gate cells (2 readings by 3 cells), all 20 of 20. The 12 are the control cells.",
      "2. `results/t790/REPORT.md`, typed at `scripts/t790_report.py:52`, says the gate shows the test would have seen a plant of .002. The gate planted .005 only. No run tested .002.", "",
      "## Numbers in F884, the T790 row and the report text", ""]
md += table(["Source", "Number", "Logged", "From the replay", "Holds"], claims)
md += ["Not compared:", "",
       "* The seed 788 pilot in `plan.md` (20 of 20 in every cell). Its script and output were not committed.",
       "* T686's 4,800 lines in `REPORT.md`. That is another task's number.",
       "* Drift rho and p: T790 has none.", "",
       "No replayed file is over 100 kB and T790 writes no text or layout files, so there is no `texts.sha256`.", ""]
md += ["## Every compared value", "", "One value per cell means old and replay are equal.", ""] + sections
md += ["## Commands", "", "`scripts/t1187_run.sh` from the worktree root, then `python3.14 -I -B scripts/t1187_compare.py` (exit 0). Old scripts ran unchanged; no patched copy.",
       "It first copied `plan.md` and `plan.sha256` from `results/t790/`, which `score` needs. Those two match by construction and are not evidence.", "", "```", "exit  step  command"]
md += Path("results/t1187/exit_codes.txt").read_text().splitlines()
md += ["```", "", "`git log` shows T790's counts, gates and controls (0626f7ab) committed before its score (e01e8b86), as F884 says.", "",
       "Solver built at task start from 73d38a1c; no script calls it."]
Path("results/t1187/README.md").write_text("\n".join(md) + "\n")
print(f"files {len(files)}, same {len(files) - len(differ)}, scalars {scalars}, draws {draws}, claims {len(claims)}, failed {[b[:2] for b in bad]}")
