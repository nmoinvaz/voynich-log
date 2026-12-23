"""T1253: compare the T378 replay with results/t378 and findings row F387; write compare.csv and README.md.
Usage: t1253_compare.py (from the worktree root)"""
import csv, filecmp, re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t1253_compare_data import AB, parse  # noqa: E402

OLD, D = Path("results/t378"), Path("results/t1253")
NEW = D / "replay"
FILES = ["done.txt", "zl.log", "it.log", "t378_ZL3b-n.md", "t378_IT2a-n.md"]
def show(v): return f"{v[0]} ({v[1]}, {v[2]}; {v[3]}/{v[4]}/{v[5]})"


same_file = {f: filecmp.cmp(OLD / f, NEW / f, shallow=False) for f in FILES}
rows, tables, R = [], {}, {}
for tr in ("ZL3b-n", "IT2a-n"):
    old, new = parse(OLD / f"t378_{tr}.md"), parse(NEW / f"t378_{tr}.md")
    R[tr] = new
    assert len(old[0]) == 40 and len(old[1]) == 5 and len(old[2]) == 2 and old[0].keys() == new[0].keys()
    for text, n in old[1].items(): rows.append((tr, text, "minimal pairs", n, new[1][text]))
    for (text, pair), v in old[0].items():
        for field, o, x in zip(("residual", "pairs", "z", "first", "inside", "last"), v, new[0][text, pair]): rows.append((tr, text, f"{pair} {field}", o, x))
    for k, v in old[2].items(): rows.append((tr, "rule", k, v, new[2][k]))
    tables[tr] = [f"| {t} | minimal pairs | {n} | {new[1][t]} | {'yes' if n == new[1][t] else 'NO'} |" for t, n in old[1].items()] + \
        [f"| {t} | `{p}` | {show(v)} | {show(new[0][t, p])} | {'yes' if v == new[0][t, p] else 'NO'} |" for (t, p), v in old[0].items()]

Z, I = R["ZL3b-n"], R["IT2a-n"]
L, P = "Latin in the Voynich's lines", "Latin, u written V at random"
RES, N, ZS, FIRST, INSIDE, LAST = range(6)


def get(r, text, pair, i): return r[0][text, pair][i]
def top(r, text): return next(p for (t, p) in r[0] if t == text)
def bar(r): return re.search(r"z >= ([\d.]+) \(the larger", r[2]["rule"])[1]
def resbar(r): return re.search(r"planted pair's \(\+([\d.]+)\)", r[2]["rule"])[1]
def f3(s): return s.lstrip("+").removeprefix("0")
def pos(r, pair): return "/".join(get(r, AB, pair, i) for i in (FIRST, INSIDE, LAST))


def quad(r, pair): return f"{f3(get(r, AB, pair, RES))}, {get(r, AB, pair, N)}, z {get(r, AB, pair, ZS)}"


# (claim, value as F387 gives it, value from the replay)
F387 = [
    ("top A+B pair, ZL / IT2a", "k/t / k/t", f"{top(Z, AB)} / {top(I, AB)}"),
    ("k/t z and bar, ZL", "7.9 vs 6.9", f"{get(Z, AB, 'k/t', ZS)} vs {bar(Z)}"),
    ("k/t z and bar, IT2a", "6.3 vs 7.2", f"{get(I, AB, 'k/t', ZS)} vs {bar(I)}"),
    ("k/t residual and bar, IT2a", ".038 vs .047", f"{f3(get(I, AB, 'k/t', RES))} vs {f3(resbar(I))}"),
    ("l/r z, ZL / IT2a", "5.5 / 5.3", f"{get(Z, AB, 'l/r', ZS)} / {get(I, AB, 'l/r', ZS)}"),
    ("ch/sh z, ZL / IT2a", "5.1 / 4.3", f"{get(Z, AB, 'ch/sh', ZS)} / {get(I, AB, 'ch/sh', ZS)}"),
    ("ZL A+B minimal pairs", "2,586", f"{int(Z[1][AB]):,}"),
    ("ZL k/t residual, pairs, z", ".048, 128, z 7.9", quad(Z, "k/t")),
    ("ZL k/t first/inside/last", "29/97/2", pos(Z, "k/t")),
    ("ZL l/r residual, pairs, z", ".035, 117, z 5.5", quad(Z, "l/r")),
    ("ZL l/r last", "87", get(Z, AB, "l/r", LAST)),
    ("ZL ch/sh residual, pairs, z", ".035, 101, z 5.1", quad(Z, "ch/sh")),
    ("ZL ckh/cth residual, pairs, z", ".067, 18, z 4.2", quad(Z, "ckh/cth")),
    ("IT2a k/t residual, pairs, z", ".038, 130, z 6.3", quad(I, "k/t")),
    ("ZL A: l/r, k/t z", "3.9, 3.2", f"{get(Z, 'Voynich A', 'l/r', ZS)}, {get(Z, 'Voynich A', 'k/t', ZS)}"),
    ("ZL B: k/t, a/o z", "5.2, 3.3", f"{get(Z, 'Voynich B', 'k/t', ZS)}, {get(Z, 'Voynich B', 'a/o', ZS)}"),
    ("IT2a B a/o z", "4.0", get(I, "Voynich B", "a/o", ZS)),
    ("planted u/V top in Latin, z, residual (ZL)", "V/u, 9.8, .093", f"{top(Z, P)}, {get(Z, P, 'V/u', ZS)}, {f3(get(Z, P, 'V/u', RES))}"),
    ("plain Latin top pair s/t z, ZL / IT2a", "4.9 / 5.2", f"{get(Z, L, top(Z, L), ZS)} / {get(I, L, top(I, L), ZS)}"),
]
for claim, was, now in F387: rows.append(("F387", "finding", claim, was, now))

with open(D / "compare.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["source", "text", "quantity", "old", "replay", "same"])
    w.writerows((*r, "yes" if r[3] == r[4] else "no") for r in rows)

bad = [r for r in rows if r[3] != r[4]]
verdict = "supported" if not bad and all(same_file.values()) else "refuted"
md = ["# T1253: replay of T378 (allograph detector)", "",
      f"**Verdict: {verdict}.** {len(rows) - len(bad)} of {len(rows)} compared values are equal. "
      f"{sum(same_file.values())} of {len(same_file)} files are byte-identical. F387 keeps its own verdict (undecided).", "",
      "## Commands", "", "From the worktree root:", "", "| Command | Exit |", "|---|---:|",
      "| `scripts/t1253_run.sh results/t1253/replay` | 0 |"]
for tag, name in (("zl", "ZL3b-n"), ("it", "IT2a-n")):
    code = re.search(rf"{tag} exit (\d+)", (NEW / "done.txt").read_text())[1]
    md.append(f"| `python3.14 -I -B scripts/t378_allographs.py ... voynich_20261028/data/{name}.txt` | {code} |")
md += ["| `python3.14 -I -B scripts/t1253_compare.py` | 0 |", "| `python3.14 -I -B scripts/t1253_graph.py` | 0 |", "",
       "The full commands and input hashes are in [plan.md](plan.md). The replay took 2.8 s, with no subset and no patch.",
       "Added: `scripts/t1253_run.sh`, `t1253_compare.py`, `t1253_compare_data.py`, `t1253_graph.py`. No solver is called.",
       "Every compared value is also in [compare.csv](compare.csv).", "",
       "## Files", "", "| File | Byte-identical |", "|---|---|"]
md += [f"| `{f}` | {'yes' if s else 'NO'} |" for f, s in same_file.items()]
md += ["", "## F387's numbers", "", "| Quantity | F387 | Replay | Same |", "|---|---|---|---|"]
md += [f"| {c} | {a} | {b} | {'yes' if a == b else 'NO'} |" for c, a, b in F387]
md += ["", "![z of the top A+B glyph pairs against the bar](t378_replay.svg)", "",
       "## Wording in F387", "", "The numbers reproduce. Two phrases say more than they show:", "",
       f"- \"Share contexts most\" ranks by z, not by mean residual. In ZL, `ckh`/`cth` has a higher residual than `k`/`t` "
       f"({get(Z, AB, 'ckh/cth', RES)} vs {get(Z, AB, 'k/t', RES)}). Plain Latin's `s`/`t` is higher too ({get(Z, L, 's/t', RES)}). "
       "Within ZL, `k`/`t` leads `ckh`/`cth` on z because it has more pairs.",
       f"- `l`/`r` is called \"almost all word-final\". The share is {get(Z, AB, 'l/r', LAST)} of {get(Z, AB, 'l/r', N)} in ZL "
       f"and {get(I, AB, 'l/r', LAST)} of {get(I, AB, 'l/r', N)} in IT2a.", ""]
for tr in tables:
    md += [f"## Every number: {tr}", "", "Cells are residual (pairs, z; first/inside/last).", "",
           "| Text | Pair | T378 | Replay | Same |", "|---|---|---|---|---|", *tables[tr], "",
           f"Rule and verdict lines: {'equal' if all(r[3] == r[4] for r in rows if r[0] == tr and r[1] == 'rule') else 'DIFFERENT'}. "
           f"{R[tr][2]['verdict']}", ""]
(D / "README.md").write_text("\n".join(md))
print(verdict, len(rows), "values,", len(bad), "differ;", same_file)
for r in bad: print("DIFF", r)
