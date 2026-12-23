"""T1136: byte-compare the replay with results/t392, then recheck every number F408 states. Run from the worktree root.
Usage: t1136_compare.py REPO BIBLES WORK DL"""
import csv, hashlib, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t392_cv_language as t  # noqa: E402

OLD, NEW = Path("results/t392"), Path("results/t1136/replay")
FILES = ["t392.md", "t392_explore.md", "run.log", "explore.log"]
fails = 0

print("| File | sha256 (first 16) | Byte-identical |\n|---|---|---|")
for f in FILES:
    a, b = (OLD / f).read_bytes(), (NEW / f).read_bytes(); fails += a != b
    print(f"| {f} | {hashlib.sha256(b).hexdigest()[:16]} | {'yes' if a == b else 'NO'} |")
fails += sorted(p.name for p in OLD.iterdir()) != sorted(FILES)

md, ex = (NEW / "t392.md").read_text(), (NEW / "t392_explore.md").read_text()
f408 = " ".join(next(r for r in csv.reader(open("findings.csv")) if r[0] == "F408"))
ctl = {m: re.search(rf"^\| {m} \| (\d+%) \| (\d+%) \| [\d.]+ \| ([\d.]+) \|", md, re.M) for m in ("full", "core")}
plain = {m: re.search(rf"^\| {m} \| (\d+%) \| (\d+%) \|", ex, re.M) for m in ("full", "core")}
miss = {(m, lg): int(r) for m, lg, r in re.findall(r"^\| (full|core) \| (\S+) \| (\d+) \|", md, re.M)}
voy = {}
for line in md.splitlines():
    c = [x.strip() for x in line.split("|")[1:-1]]
    if len(c) == 13 and c[1] in t.VARIANTS: voy[(c[0], c[1])] = [(c[i], float(c[i + 1])) for i in range(3, 13, 2)]
units = {g for f in t.FILES.values() for l in t.lines(Path(sys.argv[1]) / f) if l[0] in "AB" for w in l[2] for g in w}

s = lambda x: f"{x:.3f}"[1:]
names = lambda cell, var, n: ", ".join(l for l, _ in voy[(cell, var)][:n])
rows = [
    ("full: own first", "77%", ctl["full"][1]), ("full: own top 3", "86%", ctl["full"][2]),
    ("core: own first", "62%", ctl["core"][1]), ("core: own top 3", "71%", ctl["core"][2]),
    ("full: own JSD q95", ".48", f"{float(ctl['full'][3]):.2f}"[1:]),
    ("Italian coded, own rank (full)", "39", str(miss[("full", "Italian")])),
    ("Spanish coded, own rank (full)", "19", str(miss[("full", "Spanish")])),
    ("plain full: first / top 3", "99% / 99%", f"{plain['full'][1]} / {plain['full'][2]}"),
    ("plain core: first / top 3", "99% / 100%", f"{plain['core'][1]} / {plain['core'][2]}"),
    ("ZL A midline, 1st", "French .186", f"{voy[('ZL A', 'midline')][0][0]} {s(voy[('ZL A', 'midline')][0][1])}"),
    ("IT A midline, 1st", "French .201", f"{voy[('IT A', 'midline')][0][0]} {s(voy[('IT A', 'midline')][0][1])}"),
    ("ZL B midline, 1st", "Lithuanian .283", f"{voy[('ZL B', 'midline')][0][0]} {s(voy[('ZL B', 'midline')][0][1])}"),
    ("IT B midline, 1st", "Lithuanian .287", f"{voy[('IT B', 'midline')][0][0]} {s(voy[('IT B', 'midline')][0][1])}"),
    ("A nearest three (ZL midline)", "French, Spanish, Esperanto", names("ZL A", "midline", 3)),
    ("B nearest two (ZL midline)", "Lithuanian, Italian", names("ZL B", "midline", 2)),
    ("A core, 1st (ZL / IT2a)", "French / French", f"{names('ZL A', 'core', 1)} / {names('IT A', 'core', 1)}"),
    ("B core top three, any order (ZL)", "Cabecar-NT, Croatian, Romani-NT", ", ".join(sorted(l for l, _ in voy[("ZL B", "core")][:3]))),
    ("B core top three, any order (IT2a)", "Cabecar-NT, Croatian, Romani-NT", ", ".join(sorted(l for l, _ in voy[("IT B", "core")][:3]))),
    ("languages", "78", re.search(r"^(\d+) alphabetic", md, re.M)[1]),
    ("held-out words each", "40000", str(t.HALF)),
    ("Voynich units in the key", "28", str(min(28, len(units)))),
    ("verdict cells control-failed", "4", str(md.rsplit("Verdict: ", 1)[1].count("control-failed"))),
]
for quoted in ("77% and top 3 in 86%", "62% / 71%", "39th, Spanish 19th", "99% / 99% and 99% / 100%", "French .186 (ZL) .201 (IT2a)",
               "Lithuanian .283 / .287", "q95 .48", "78 alphabetic", "40k words", "28 Voynich units"):
    if quoted not in f408: print(f"F408 does not say {quoted!r}"); fails += 1
print("\n| Number | Stated | Replay | Match |\n|---|---|---|---|")
for name, old, new in rows:
    fails += old != new
    print(f"| {name} | {old} | {new} | {'yes' if old == new else 'NO'} |")
print(f"\n{len(rows)} numbers, {len(FILES)} files, {fails} differences")
sys.exit(1 if fails else 0)
