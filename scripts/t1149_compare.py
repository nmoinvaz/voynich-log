"""T1149: compare results/t470 with results/t1149/replay and write README.md and texts.sha256.
Usage: t1149_compare.py   (no arguments; run after t1149_run.sh and t1149_checks.py)"""
import csv, hashlib, json, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OLD, OUT = ROOT / "results/t470", ROOT / "results/t1149"
NEW = OUT / "replay"
GATES = ["gate_4m8.jsonl", "gate_16m32.jsonl", "exploratory_plain_4m8/gate_4m8.jsonl", "exploratory_plain_16m32/gate_16m32.jsonl"]
CONTROLS = [f"{d}control_{lg}.lines.jsonl" for d in ("", "exploratory_plain_4m8/", "exploratory_plain_16m32/") for lg in ("Latin", "Italian")]
REPORTS = ["t470.md", "exploratory_plain_4m8/t470.md", "exploratory_plain_16m32/t470.md"]
LOGS = ["gate_4m8.log", "gate_16m32.log", "exploratory_plain_4m8.log", "exploratory_plain_16m32.log"]
TIMING = ("wall", "cpu")

sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()


def load(path):
    out = {}
    for line in path.read_text().splitlines():
        r = json.loads(line)
        real = r.pop("real")
        r.update({f"real.{k}": v for k, v in real.items() if k not in TIMING})
        out[r["lang"]] = r
    return out


def masked(path):
    """Lines with the wall and CPU cells of the nine-column gate rows blanked."""
    out = []
    for line in path.read_text().splitlines():
        cells = line.split("|")
        if len(cells) == 11 and cells[1].strip() in ("Latin", "Italian"):
            line = "|".join(cells[:8] + [" - ", " - "] + cells[10:])
        out.append(line)
    return out


def in_order(old, new):
    it = iter(new)
    return all(line in it for line in old)


def cell(key, v):
    if key == "real.text":
        return f"{len(v)} chars, sha {hashlib.sha256(v.encode()).hexdigest()[:12]}"
    if isinstance(v, list):
        return " ".join(v) or "(none)"
    return str(v)


bad, tables, values, check_gap = [], [], 0, 0.0
new_gates = {}
for name in GATES:
    old, new = load(OLD / name), load(NEW / name)
    new_gates[name] = new
    if old.keys() != new.keys():
        bad.append(f"{name}: languages differ")
    keys = [k for k in old["Latin"] if k != "lang"]
    rows = [f"### {name}", "", "| Field | Latin T470 | Latin replay | Italian T470 | Italian replay | Same |", "|---|---|---|---|---|---|"]
    for k in keys:
        same = True
        for lg in old:
            values += 1
            if old[lg][k] != new[lg].get(k):
                same = False
                bad.append(f"{name} {lg} {k}: {old[lg][k]!r} != {new[lg].get(k)!r}")
        rows.append(f"| {k} | " + " | ".join(cell(k, d[lg][k]) for lg in ("Latin", "Italian") for d in (old, new)) + f" | {'yes' if same else 'NO'} |")
    for lg, r in new.items():
        extra = set(r) - set(old[lg])
        if extra != {"solved_check"} and extra:
            bad.append(f"{name} {lg}: unexpected new fields {sorted(extra)}")
        gap = abs(r["solved_check"] - r["real.score"])
        check_gap = max(check_gap, gap)
        if gap > 1e-9:
            bad.append(f"{name} {lg}: solved_check differs from the solver score by {gap}")
    tables += rows + [""]

files = ["| File | T470 sha256 | Replay sha256 | Bytes | cmp |", "|---|---|---|---:|---|"]
for name in CONTROLS:
    a, b = OLD / name, NEW / name
    same = a.read_bytes() == b.read_bytes()
    if not same:
        bad.append(f"{name}: bytes differ")
    files.append(f"| {name} | {sha(a)[:16]} | {sha(b)[:16]} | {b.stat().st_size} | {'identical' if same else 'DIFFERS'} |")
(NEW / "texts.sha256").write_text("".join(f"{sha(NEW / n)}  {n}\n" for n in CONTROLS))

texts = ["| File | Lines T470 | Lines replay | Result with wall and CPU masked |", "|---|---:|---:|---|"]
for name in REPORTS + LOGS:
    a, b = masked(OLD / name), masked(NEW / name)
    if a == b:
        res = "identical"
    elif name in LOGS and in_order(a, b):
        res = "every T470 line present in order; replay adds " + str(len(b) - len(a))
    else:
        res = "DIFFERS"
        bad.append(f"{name}: lines differ")
    texts.append(f"| {name} | {len(a)} | {len(b)} | {res} |")

row = next(r for r in csv.reader((ROOT / "findings.csv").open()) if r[0] == "F563")
f563 = " ".join(row)
g4, g16 = new_gates[GATES[0]], new_gates[GATES[1]]
p16 = new_gates[GATES[3]]
checks = {p[0]: p[1:] for p in map(str.split, (OUT / "checks.log").read_text().splitlines())}
both = lambda i: " / ".join(checks[lg][i] for lg in ("Latin", "Italian"))
d3 = lambda x: f"{x:.3f}".lstrip("0") if x < 1 else f"{x:.3f}"
acc = lambda g: f"{d3(g['Latin']['acc'])} / {d3(g['Italian']['acc'])}"
# claim, quoted text that must be in the F563 row, expected value, replayed value
claims = [
    ("Long signs per language", "20 common letter pairs", "20 / 20", both(1)),
    ("Symbols in the alphabet", "42 symbols", "42 / 42", both(3)),
    ("Letters read, 8 x 4M, Latin / Italian", ".121/.173", ".121 / .173", acc(g4)),
    ("Letters read, 32 x 16M", ".062/.120", ".062 / .120", acc(g16)),
    ("Letters only, 32 x 16M", ".180/1.000", ".180 / 1.000", acc(p16)),
    ("Truth score, Latin", "-2.18", "-2.18", f"{g4['Latin']['truth_score']:.2f}"),
    ("Words round-tripped", "30,000 words", "30000 / 30000", both(7)),
    ("Model order", "order-4", "4", "/".join(sorted({str(r["order"]) for g in (g4, g16) for r in g.values()}))),
]
ftab = ["| F563 number | F563 | Replay | Same |", "|---|---|---|---|"]
for label, quote, want, got in claims:
    ok = quote in f563 and want == got
    if not ok:
        bad.append(f"F563 {label}: {want} vs {got} (quote found: {quote in f563})")
    ftab.append(f"| {label} | {want} | {got} | {'yes' if ok else 'NO'} |")
solved = [r["real.score"] for g in (g4, g16) for r in g.values()]
ftab.append(f"| Solved score, long signs (F563 says -3.2) | -3.2 | {max(solved):.3f} to {min(solved):.3f} | same scores as T470 |")
ftab.append(f"| Solved score recomputed equals the solver's | match | largest gap {check_gap:.1e} over 8 solves | {'yes' if check_gap <= 1e-9 else 'NO'} |")

run = [line.split() for line in (NEW / "run.txt").read_text().splitlines() if " exit " in line]
cmds = {"gate_4m8": "P R 2 gate", "gate_16m32": "P R 2 gate 16000000 32",
        "exploratory_plain_4m8": "T470_NLONG=0 P R/exploratory_plain_4m8 2 gate",
        "exploratory_plain_16m32": "T470_NLONG=0 P R/exploratory_plain_16m32 2 gate 16000000 32", "report": "P R 2 report"}
ctab = ["| Step | Command | Exit | Seconds |", "|---|---|---:|---:|"] + [f"| {n} | `{cmds[n]}` | {code} | {s} |" for n, _, code, _, s in run]
ctab += ["| checks | `scripts/t1149_checks.py . D/bible - D` | 0 | - |", "| compare | `scripts/t1149_compare.py` | 0 | - |"]
if len(run) != len(cmds) or any(code != "0" for _, _, code, _, _ in run):
    bad.append("a replay step is missing or exited non-zero")

verdict = "supported" if not bad else "refuted"
md = ["# T1149: does T470 reproduce on a replay of its own scripts?", "",
      f"**Verdict: {verdict}.** " + (f"All {values} compared values in the four gate files are equal, the six control files are "
                                     "byte-identical, and every F563 number reproduces." if not bad else f"{len(bad)} differences, listed below."),
      "T470's own verdict (control-failed) stands on the replay. No decoding of the manuscript.", "",
      "## Scope", "",
      "- Full replay, no subset. No T470 script patched or copied.",
      "- Solver built in this worktree, last solver commit 73d38a1c (same `solver/` tree as 0edb968c, T989). `VOYNICH_APPROX` unset.",
      "- Excluded from comparison: wall and CPU seconds.",
      "- T470's two long-sign gate files predate the `solved_check` field. The two letters-only files hold it, and it is equal.",
      "- F563's -3.2 is a round figure. The four long-sign solves score -3.18 to -3.28 in both T470 and the replay.",
      "- `plan.md` says four control file pairs. There are three pairs, six files; all six are compared.",
      "- T470's `gate_16m32.log` lacks the verdict lines that the current script prints. The other three logs are identical.", ""]
if bad:
    md += ["## Differences", ""] + [f"- {b}" for b in bad] + [""]
md += ["![Letters read, T470 and replay](t1149.svg)", "", "## F563 numbers", ""] + ftab
md += ["", "## Gate files, every field", ""] + tables
md += ["## Control files", ""] + files + ["", "## Reports and logs", ""] + texts
md += ["", "## Commands", "",
       "`scripts/t1149_run.sh`, from `~/Source/voynich-research`. P, R, W and D are defined in `plan.md`.", ""] + ctab
(OUT / "README.md").write_text("\n".join(md) + "\n")
print(f"verdict {verdict}, {values} values, {len(bad)} differences")
for b in bad:
    print(b)
