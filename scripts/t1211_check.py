"""Compare the old T723 write-up and finding F812 with the replayed tables."""
import csv
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
replay = root / "results/t1211/replay"


def rows(path):
    return [[s.strip() for s in r.split("|")[1:-1]] for r in path.read_text().splitlines() if r.startswith("|")]


gate, tables = rows(replay / "gate.md"), rows(replay / "tables.md")
inv = {(r[0], r[1]): r for r in gate if len(r) == 10 and r[0] in "AB"}
shift = {(r[0], r[1]): r for r in gate if len(r) == 12 and r[0] in "AB"}
est = {(r[0], r[1], r[2]): r for r in tables if len(r) == 10 and r[0] in "AB"}


def short(x, sign=True):
    s = f"{float(x):+.3f}" if sign else f"{float(x):.3f}"
    return s.replace("0.", ".", 1).replace("-", "−")


def interval(r):
    return f"{short(r[6])} [{short(r[7], False)}, {short(r[8], False)}]"


out, bad = ["| Source | Item | Logged | Replayed | Match |", "|---|---|---|---|---|"], 0


def compare(source, item, logged, replayed):
    global bad
    ok = logged == replayed
    bad += not ok
    out.append(f"| {source} | {item} | {logged} | {replayed} | {'yes' if ok else 'NO'} |")


readme = (root / "results/t723/README.md").read_text()
names = {"A continuing last": ("A", "Main"), "A continuing first": ("A", "First"), "A paragraph last": ("A", "Final"),
         "B continuing last": ("B", "Main"), "B continuing first": ("B", "First"), "B paragraph last": ("B", "Final")}
table = [r for r in rows(root / "results/t723/README.md") if r[0] in names]
assert len(table) == 6
for r in table:
    k = names[r[0]]
    clean, rest = est[(*k, "Clean")], est[(*k, "Complement")]
    n, eligible = int(clean[3]), int(clean[3]) + int(rest[3])
    for column, logged, replayed in [
            ("clean / eligible", r[1], f"{n}/{eligible:,}"), ("clean share", r[2], inv[k][9]),
            ("hits", r[3], shift[k][10]), ("full D", r[4], short(clean[5])),
            ("clean D", r[5], interval(clean)), ("remaining D", r[6], interval(rest))]:
        compare("README table", f"{r[0]}, {column}", logged, replayed)

for section in "AB":
    a = inv[section, "All"]
    text = f"{int(a[8])} of {int(a[2]):,}"
    compare("README text", f"{section} clean / all lines", text if text in " ".join(readme.split()) else "absent", text)
compare("README text", "required detections", "16 in 20 trials",
        "16 in 20 trials" if all(int(r[10]) < 16 and r[9] == "20" and r[11] == "untestable" for r in shift.values()) else "differs")
compare("README text", "uncertain spaces exclude the most lines (A, B)", "yes",
        "yes" if all(int(inv[s, "All"][6]) == max(map(int, inv[s, "All"][3:8])) for s in "AB") else "no")
compare("README text", "missing loci in eligible samples", "0", str(sum(int(r[3]) for k, r in inv.items() if k[1] != "All")))

finding = next(r for r in csv.reader((root / "findings.csv").open()) if r and r[0] == "F812")
assert finding[1] == "T723"
text = " ".join(finding)


def logged(phrase, item, replayed):
    compare("F812", item, phrase if phrase in text else "absent", replayed)


n = lambda s, t, i=3: int(est[s, t, "Clean"][i])
el = lambda s, t: n(s, t) + int(est[s, t, "Complement"][3])
d = lambda s, t, sample="Clean", i=6: short(est[s, t, sample][i])
shares = [float(r[9].rstrip("%")) for k, r in inv.items() if k[1] != "All"]
hits = [int(r[10]) for r in shift.values()]
logged("only 14-22% of lines are clean", "eligible clean share range", f"only {min(shares):.0f}-{max(shares):.0f}% of lines are clean")
logged("A continuing 168/829, paragraph-final 27/137", "A clean / eligible",
       f"A continuing {n('A','Main')}/{el('A','Main'):,}, paragraph-final {n('A','Final')}/{el('A','Final'):,}")
logged("B continuing 205/1,432, paragraph-final 93/420", "B clean / eligible",
       f"B continuing {n('B','Main')}/{el('B','Main'):,}, paragraph-final {n('B','Final')}/{el('B','Final'):,}")
logged("gate hits 1-10 of 20", "gate hits range", f"gate hits {min(hits)}-{max(hits)} of 20")
logged("-.417, interval -.543 to -.293, against -.216", "B continuing last",
       f"{d('B','Main')}, interval {d('B','Main',i=7)} to {d('B','Main',i=8)}, against {d('B','Main','Complement')}".replace("−", "-"))
logged("(+.020 against +.223)", "A continuing first", f"({d('A','First')} against {d('A','First','Complement')})")
logged("(+.009 against +.338)", "B paragraph last", f"({d('B','Final')} against {d('B','Final','Complement')})")
logged("B continuing first +.194 clean against +.140", "B continuing first",
       f"B continuing first {d('B','First')} clean against {d('B','First','Complement')}")
logged("A paragraph last +.634 clean (27 lines)", "A paragraph last",
       f"A paragraph last {d('A','Final')} clean ({n('A','Final')} lines)")

(root / "results/t1211/compare.md").write_text("\n".join(out) + "\n")
print(len(out) - 2, "compared,", bad, "differ")
