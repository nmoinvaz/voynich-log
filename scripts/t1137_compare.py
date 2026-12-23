"""Compare results/t1137/replay with results/t450: bytes, every value, every number quoted in REPORT.md and F546.
Writes results/t1137/{files.csv, compare.csv, quoted.md, tables.md}. Usage: t1137_compare.py (from the repo root)"""
import csv, hashlib, json, math, sys
from pathlib import Path
sys.argv += [str(Path.home() / "Source/voynich-research"), str(Path.home() / "Source/voynich-log/dl/bible"), "unused",
             str(Path.home() / "Source/voynich-log/dl")]
sys.path.insert(0, str(Path(__file__).parent))
import t450_lull as T  # noqa: E402

OLD, NEW, OUT = Path("results/t450"), Path("results/t1137/replay"), Path("results/t1137")
TEXTS = ["Voynich", "Bible plain", "Pliny plain", "Timm"] + T.VARIANTS
load = lambda d: {L: json.load(open(d / f"res_{L}.json")) for L in "AB"}
O, N = load(OLD), load(NEW)


def shown(R, L, c, k):
    v = R[L][c][k]
    return T.T4.fmt(k, v) + ("" if c == "Voynich" else (" ✓" if T.SC.match(k, v, R[L]["Voynich"][k]) else " ✗"))


def nmiss(R, L, c): return len(T.T4.misses(R[L][c], R[L]["Voynich"]))


with open(OUT / "files.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["file", "identical", "old_sha256", "new_sha256"])
    for name in ["control1.md", "run_A.log", "run_B.log", "t450.md", "res_A.json", "res_B.json"]:
        a, b = (hashlib.sha256((d / name).read_bytes()).hexdigest() for d in (OLD, NEW))
        w.writerow([name, a == b, a, b])

with open(OUT / "compare.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["layout", "text", "trait", "part", "old", "new", "exact", "rel_diff", "old_shown", "new_shown"])
    for L in "AB":
        assert list(O[L]) == list(N[L]) == TEXTS
        for c in TEXTS:
            assert O[L][c].keys() == N[L][c].keys() and set(O[L][c]) == set(T.T4.KEYS)
            for k in T.T4.KEYS:
                a, b = O[L][c][k], N[L][c][k]
                parts = zip(("rho", "p"), a, b) if k == "drift" else [("value", a, b)]
                for part, x, y in parts:
                    same = x == y or (math.isnan(x) and math.isnan(y))
                    rel = 0 if same else abs(x - y) / max(abs(x), abs(y))
                    w.writerow([L, c, k, part, repr(x), repr(y), same, f"{rel:.2g}", shown(O, L, c, k), shown(N, L, c, k)])

tables = []
for L in "AB":
    tables += [f"### Layout {L}", "", "| Trait | " + " | ".join(TEXTS) + " |", "|---|" + "---:|" * len(TEXTS)]
    for k in T.T4.KEYS:
        cells = []
        for c in TEXTS:
            a, b = shown(O, L, c, k), shown(N, L, c, k)
            cells.append(a if a == b else f"**{a} → {b}**")
        tables.append(f"| {T.SC.LABEL[k]} | " + " | ".join(cells) + " |")
    cells = ["-" if c == "Voynich" else str(nmiss(O, L, c)) if nmiss(O, L, c) == nmiss(N, L, c)
             else f"**{nmiss(O, L, c)} → {nmiss(N, L, c)}**" for c in TEXTS]
    tables += ["| Traits missed (of 12) | " + " | ".join(cells) + " |", ""]
(OUT / "tables.md").write_text("\n".join(tables))

m = {(L, c): nmiss(N, L, c) for L in "AB" for c in TEXTS[1:]}
match = lambda L, c, k: T.SC.match(k, N[L][c][k], N[L]["Voynich"][k])
val = lambda L, c, k: N[L][c][k]
fig = ["FigRot", "FigRand"]
Q = []  # source, claim, replay, holds


def q(src, claim, got, ok): Q.append((src, claim, got, "yes" if ok else "NO"))


def span(xs): return f"{min(xs):g} to {max(xs):g}"


va = [m["A", v] for v in T.VARIANTS]; vb = [m["B", v] for v in T.VARIANTS]
q("F546", "Lull variants miss 9-11 of 12 on A", span(va), (min(va), max(va)) == (9, 11))
q("F546", "and 9-10 on B", span(vb), (min(vb), max(vb)) == (9, 10))
q("F546", "plain Latin misses 9 / 8", f"{m['A','Bible plain']} / {m['B','Bible plain']}", (m["A", "Bible plain"], m["B", "Bible plain"]) == (9, 8))
q("F546", "Timm misses 7 / 4", f"{m['A','Timm']} / {m['B','Timm']}", (m["A", "Timm"], m["B", "Timm"]) == (7, 4))
q("F546", "never fewer than plain Latin", "all variants >= Bible plain", all(m[L, v] >= m[L, "Bible plain"] for L in "AB" for v in T.VARIANTS))
q("F546", "always more than Timm", "all variants > Timm", all(m[L, v] > m[L, "Timm"] for L in "AB" for v in T.VARIANTS))
for v, want in (("TableSeq", (11, 10)), ("FigRot", (9, 10)), ("TableRand", (10, 9))):
    q("F546", f"{v} {want[0]}/{want[1]}", f"{m['A',v]}/{m['B',v]}", (m["A", v], m["B", v]) == want)
e = [f"{val(L,c,'edge'):+.2f}" for c in ("TableSeq", "Voynich") for L in "AB"]
q("F546, REPORT", "edge MI +.29 / +.34 vs +.12 / +.23", " ".join(e), e == ["+0.29", "+0.34", "+0.12", "+0.23"])
mf = [f"{val(L,c,'MF'):.2f}" for c in ("TableSeq", "Voynich") for L in "AB"]
q("F546, REPORT", "end lock .36 vs .78 / .81", " ".join(mf), mf == ["0.36", "0.36", "0.78", "0.81"])
cv = [val(L, v, "CV") for L in "AB" for v in T.VARIANTS]; vcv = [val(L, "Voynich", "CV") for L in "AB"]
q("F546, REPORT", "word-length CV 0 vs .35-.39", f"{max(cv):.3f} vs {min(vcv):.2f}-{max(vcv):.2f}",
  max(cv) == 0 and (f"{min(vcv):.2f}", f"{max(vcv):.2f}") == ("0.35", "0.39"))
ty = [round(val(L, v, "types")) for L in "AB" for v in T.VARIANTS]; vty = [round(val(L, "Voynich", "types")) for L in "AB"]
q("F546, REPORT", "types 816 or 84 per 10k vs 2,966 / 2,307", f"{sorted(set(ty))} vs {vty}", set(ty) == {816, 814, 84} and vty == [2966, 2307])
ctl1 = (NEW / "control1.md").read_text()
q("F546, REPORT", "816 distinct cells, 84 headings, 1,680 positions, BCTB in 7 columns, control 1 passes", "control1.md",
  all(s in ctl1 for s in ("distinct cell strings 816", "table positions 1680", "equals the table's 84", "'bck']: pass", "Control 1 passes: True")))
md = (NEW / "t450.md").read_text()
q("F546", "harness reproduction failed at 1e-9", "Passes: False", "\nPasses: False\n" in md)
bad = [(L, c, k) for L in "AB" for c in ("Voynich", "Bible plain", "Timm") for k in T.T4.KEYS
       if any(abs(x - y) >= 1e-9 for x, y in zip(*[[r] if not isinstance(r, list) else r
              for r in (N[L][c][k], json.load(open("results/t448/t448.json"))[L][c][k])]))]
q("F546, REPORT", "on drift only, in 6 cells", f"{len(bad)} cells: {sorted({k for *_, k in bad})}", len(bad) == 6 and {k for *_, k in bad} == {"drift"})
t448 = json.load(open("results/t448/t448.json"))
gap = [abs(N[L][c]["drift"][0] - t448[L][c]["drift"][0]) for L in "AB" for c in ("Voynich", "Bible plain", "Timm")]
q("F546, REPORT", "drift rho differs from T448 by about 3e-5", f"largest {max(gap):.1e}", max(gap) < 5e-5)
q("REPORT", "p values equal T448's in control 2", "6 cells", all(N[L][c]["drift"][1] == t448[L][c]["drift"][1] for L in "AB" for c in ("Voynich", "Bible plain", "Timm")))
q("REPORT", "exploratory re-read passes", "True", "control 2 passes: True): refuted" in md)
q("F546, REPORT", "verdict control-failed as written, refuted exploratively", "both lines", "Verdict (rule as written): control-failed" in md)
for L, want in (("A", [7, 9, 9, 11, 11, 10, 9, 10]), ("B", [4, 8, 10, 10, 10, 9, 10, 10])):
    got = [m[L, c] for c in ["Timm", "Bible plain", "Pliny plain"] + T.VARIANTS]
    q("REPORT", f"miss table {L}: {want}", str(got), got == want)
q("REPORT", "FigRot ties plain Latin in A, 9 vs 9", f"{m['A','FigRot']} vs {m['A','Bible plain']}", m["A", "FigRot"] == m["A", "Bible plain"] == 9)
q("REPORT", "TableSeq misses edge and end lock in both layouts", "match flags", not any(match(L, "TableSeq", k) for L in "AB" for k in ("edge", "MF")))
q("REPORT", "TableSeq matches halves in B only", f"A {match('A','TableSeq','halves')}, B {match('B','TableSeq','halves')}",
  not match("A", "TableSeq", "halves") and match("B", "TableSeq", "halves"))
hit = sorted({v for L in "AB" for v in T.VARIANTS if match(L, v, "MF")})
q("REPORT", "only the figure variants hit the end-lock band (.68)", f"{hit}, " + " ".join(f"{val(L,v,'MF'):.2f}" for L in "AB" for v in fig),
  hit == sorted(fig) and {f"{val(L,v,'MF'):.2f}" for L in "AB" for v in fig} <= {"0.68", "0.69"})
q("REPORT", "figure variants have halves undefined", "nan", all(math.isnan(val(L, v, "halves")) for L in "AB" for v in fig))
wm = [val(L, v, "wordmi") for L in "AB" for v in ("TableSeq", "TableCol", "FigRot")]; vw = [f"{val(L,'Voynich','wordmi'):+.2f}" for L in "AB"]
q("REPORT", "word-pair MI +1.7 to +5.1 vs +.06 / +.08", f"{min(wm):+.1f} to {max(wm):+.1f} vs {vw} (TableSeq, TableCol, FigRot)",
  (f"{min(wm):.1f}", f"{max(wm):.1f}") == ("1.7", "5.1") and vw == ["+0.06", "+0.08"])
nr = [100 * val(L, v, "near") for L in "AB" for v in ("TableSeq", "TableCol")]
vn = [round(100 * val(L, "Voynich", "near")) for L in "AB"]
q("REPORT", "near-repeat +273% to +655% vs +25% / +29%", f"{min(nr):+.0f}% to {max(nr):+.0f}% vs {vn} (TableSeq, TableCol only)",
  (round(min(nr)), round(max(nr))) == (273, 655) and vn == [25, 29])
q("REPORT", "no vocabulary drift in any Lull variant", "no variant passes the drift rule", not any(T.SC.drifts(val(L, v, "drift")) for L in "AB" for v in T.VARIANTS))
q("REPORT", "TableRand edge MI 0.000", " ".join(f"{val(L,'TableRand','edge'):.3f}" for L in "AB"), all(f"{abs(val(L,'TableRand','edge')):.3f}" == "0.000" for L in "AB"))
one = [c for c in T.T4.KEYS if all(match(L, v, c) for L in "AB" for v in T.VARIANTS)]
q("REPORT", "only the one-edit-neighbor trait is matched by all", str(one), one == ["oneedit"])

(OUT / "quoted.md").write_text("\n".join(["| Source | Claim | Replay | Holds |", "|---|---|---|---|"] + [f"| {' | '.join(r)} |" for r in Q]) + "\n")
rows = list(csv.DictReader(open(OUT / "compare.csv")))
moved = [r for r in rows if r["exact"] == "False"]
print(len(rows), "values;", len(moved), "not exact;", "traits:", sorted({r["trait"] for r in moved}))
for r in moved: print("  ", r["layout"], r["text"], r["trait"], r["part"], r["old"], r["new"], r["rel_diff"], "|", r["old_shown"], "->", r["new_shown"])
print("quoted", len(Q), "failed:", [r for r in Q if r[3] != "yes"])
