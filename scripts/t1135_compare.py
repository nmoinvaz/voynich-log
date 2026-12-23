"""T1135: cmp the replay with results/t387, list every numeric cell, and check each number F394 and SOURCE.md quote.
Usage: t1135_compare.py DL  (run from the worktree root)"""
import csv, re, sys
from pathlib import Path

OLD, NEW, OUT = Path("results/t387"), Path("results/t1135/replay"), Path("results/t1135")
TITLES = ("main", "lags", "line-end")


def tables(path):
    """{(table, text, L, column): cell} for the three tables of a t387.md."""
    out, t, head = {}, -1, None
    for line in path.read_text().splitlines():
        if not line.startswith("|"): head = None; continue
        c = [x.strip() for x in line.strip("|").split("|")]
        if head is None: head, t = c, t + 1; continue
        if c[0].startswith("---"): continue
        r = dict(zip(head, c))
        for col in head:
            if col not in ("Text", "L"): out[TITLES[t], r["Text"], r["L"], col] = r[col]
    return out


dl = Path(sys.argv[1])
for f in ("t387.md", "run.log"):
    print(f"cmp {f}: {'identical' if (OLD / f).read_bytes() == (NEW / f).read_bytes() else 'DIFFERENT'}")
a, b = tables(OLD / "t387.md"), tables(NEW / "t387.md")
with open(OUT / "compare.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["table", "text", "L", "column", "t387", "replay", "same"])
    for k in sorted(a.keys() | b.keys()): w.writerow([*k, a.get(k), b.get(k), "yes" if a.get(k) == b.get(k) else "no"])
print(f"cells: {len(a)} old, {len(b)} new, {sum(a.get(k) != b.get(k) for k in a.keys() | b.keys())} differ")

SHORT = {"Regimen": "Regimen (rhymed, positive)", "Bible Latin": "Bible Latin (prose, negative)", "Pliny": "Pliny (prose, negative)",
         "Macer": "Macer (unrhymed verse, reported)", "Voynich ZL": "Voynich ZL", "IT2a": "Voynich IT2a"}
m = lambda n, L, c: b["main", SHORT[n], str(L), c]
voy = ("Voynich ZL", "Voynich IT2a")
lag = lambda t, L, k: float(b["lags", t, str(L), str(k)])
r12 = [lag(t, L, k) for t in voy for L in (2, 3) for k in range(1, 13)]
pages = (dl / "regimen/pages.txt").read_text().split()
plain = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", (dl / "regimen" / p).read_text(encoding="latin-1")).replace("&nbsp;", " ")) for p in pages]
chapters = {int(h[1]) for t in plain if (h := re.search(r"(?<!\d)(\d{1,3}) - [A-Z]?[a-z]", t))}  # the opening page has no number
text = (NEW / "t387.md").read_text()
line = lambda n, L, c: b["line-end", n, str(L), c]

# (quantity, quoted, replayed, decisive)
claims = []
for n, q in (("Regimen", ("3.9", "7.0")), ("Bible Latin", ("0.7", "-0.2")), ("Pliny", ("2.4", "4.9")), ("Macer", ("0.7", "2.4")),
             ("Voynich ZL", ("0.7", "1.5")), ("IT2a", ("2.9", "4.7"))):
    claims += [(f"{n} bump z, L{L}", v, m(n, L, "z"), "yes") for L, v in zip((2, 3), q)]
for n, q in (("Regimen", ("4", "4")), ("Pliny", ("6", "6")), ("Voynich ZL", ("9", "10")), ("IT2a", ("10", "10"))):
    claims += [(f"{n} bump lag, L{L}", v, m(n, L, "Bump lag"), "yes") for L, v in zip((2, 3), q)]
claims += [
    ("usable L", "none", re.search(r"Usable L \(controls passed\): (\w+)\.", text)[1], "yes"),
    ("verdict", "control-failed", re.search(r"Verdict: (.+)\.", text)[1], "yes"),
    ("Regimen lines", "397", line("Regimen, its own verse lines", 2, "Lines"), "no"),
    ("Regimen words", "2,453", m("Regimen", 2, "Words"), "no"),
    ("Voynich words (34k)", "34k", f"{int(m('Voynich ZL', 2, 'Words').replace(',', '')) // 1000}k", "no"),
    ("line-end ratio ZL, L3", "1.74", line("Voynich ZL", 3, "Observed / shuffled"), "no"),
    ("line-end ratio IT2a, L3", "1.64", line("Voynich IT2a", 3, "Observed / shuffled"), "no"),
    ("line-end ratio Macer (F394 names no L; L2)", "1.50", line("Macer, its own verse lines", 2, "Observed / shuffled"), "no"),
    ("Voynich r(k) range, lags 1-12, both L", "1.00-1.12", f"{min(r12):.2f}-{max(r12):.2f}", "no"),
    ("Regimen numbered chapters (SOURCE.md)", "103", str(len(chapters)), "no"),
]
with open(OUT / "claims.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow(["quantity", "quoted", "replay", "same", "decisive"])
    for q, old, new, dec in claims:
        w.writerow([q, old, new, "yes" if old == new else "no", dec]); print(f"{q}: {old} | {new} | {'same' if old == new else 'DIFF'}")
print(f"decisive: {sum(d == 'yes' for *_, d in claims)}, differing {sum(d == 'yes' and o != n for _, o, n, d in claims)}")
for t in voy:
    for L in (2, 3): print(t, L, "lags 7-11", [lag(t, L, k) for k in range(7, 12)])
