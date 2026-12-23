"""T1166: compare the replayed T655 outputs with the old files, the findings rows and the README counts.

Usage: t1166_compare.py WORKTREE LEDGER_7b24ac2 (writes nothing)"""
import csv, re, sys
from pathlib import Path

W, snap = Path(sys.argv[1]), Path(sys.argv[2])
old, new = W / "results/t655", W / "results/t1166/replay"
rows = lambda p: list(csv.DictReader(open(p, newline="", encoding="utf-8")))
bad = 0


def show(what, logged, replayed):
    global bad
    ok = logged == replayed; bad += not ok
    print(f"| {what} | {logged} | {replayed} | {'yes' if ok else 'NO'} |")


print("| Number | Logged | Replayed | Match |\n|---|---|---|---|")
yn = (new / "rerun/yn_facts.txt").read_text()
blocks = dict(re.findall(r"===== (\S+ [AB]): \d+ words\n(.*?)(?=\n=====)", yn, re.S))
for src, a, b in (("ZL3b-n", "91.8%", "95.5%"), ("IT2a-n", "92.2%", "95.8%")):
    for lg, want in (("A", a), ("B", b)):
        show(f"F746 closers {src} {lg}", want, re.search(r"words ending in y/n/r/l/m/s/g: (\S+)", blocks[f"{src} {lg}"]).group(1))
for lg, want in (("A", "n 48%, i 44%, r 5%, m 1%"), ("B", "n 54%, i 38%, r 6%, l 1%")):
    got = re.search(r"after i: (.*)", blocks[f"ZL3b-n {lg}"]).group(1).split(", ")[:4]
    show(f"F746 after i, {lg}", want, ", ".join(got))
    show(f"F746 after i, {lg}, sum of the four", {"A": 98, "B": 99}[lg], sum(int(x.split()[1][:-1]) for x in got))
for cls, want, pct in (("o", "375/1080", "34.7%"), ("closer", "1869/28540", "6.5%"), ("other", "179/859", None)):
    m = re.search(rf"  {cls}: (\S+) = (\S+)", yn)
    show(f"F746 uncertain space after {cls}", want, m.group(1))
    if pct: show(f"F746 uncertain space after {cls}, share", pct, m.group(2))
cores = {c[0]: c[1:] for c in ([x.strip() for x in l.strip("| \n").split("|")] for l in open(new / "rerun/cores.txt"))}
for lg, tok, types, ctypes, c3, cover in (("A", "11194", "3198", "1391", "1390", "0.58"), ("B", "22996", "4757", "2220", "2219", "0.51")):
    w, c = cores[f"Voynich {lg} words"], cores[f"Voynich {lg} cores (first and last glyph stripped)"]
    show(f"F747 tokens {lg}", tok, w[0]); show(f"F747 word types {lg}", types, w[1]); show(f"F747 core types {lg}", ctypes, c[1])
    show(f"F747 core types, 3+ glyph words, {lg}", c3, cores[f"Voynich {lg} cores, 3+ glyph words only"][1])
    show(f"F747 top 25 cores cover {lg}", cover, c[2])
mp = (new / "rerun/margin_premise.txt").read_text()
for lg, want in (("A", ("1321", "3.035", "2.764", "9")), ("B", ("1928", "3.114", "2.956", "10"))):
    got = re.search(rf"^{lg} lines (\d+) H (\S+) H\(next\|prev\) (\S+) symbols>=1% (\d+)", mp, re.M).groups()
    for name, x, y in zip(("lines", "H", "H(next given prev)", "symbols at 1% or more"), want, got): show(f"F748 {name} {lg}", x, y)
got = re.search(r"Pliny letters H (\S+) H\(next\|prev\) (\S+) n letters (\d+)", mp).groups()
for name, x, y in zip(("H", "H(next given prev)", "letters"), ("3.969", "3.497", "22"), got): show(f"F748 Pliny {name}", x, y)

ledger = {r["id"]: r for r in rows(W / "findings.csv")}
made = rows(new / "new_findings.csv")
for fid, r in zip(("F746", "F747", "F748"), made):
    for col in ("verdict", "finding", "key_numbers", "controls", "caveats", "result_file"):
        show(f"{fid} ledger {col} equals the rebuilt row", "same", "same" if ledger[fid][col] == r[col] else "differs")

show("empty control cells at 7b24ac2", 47, sum(not r["controls"] for r in rows(snap / "findings.csv")))
for name, n in (("corrections", 53), ("corrections_beyond", 2), ("new_tasks", 6), ("new_findings", 11), ("structure_wording", 5)):
    show(f"rows in {name}.csv", n, len(rows(new / f"{name}.csv")))
show("corrections in column controls", 47, sum(r["column"] == "controls" for r in rows(new / "corrections.csv")))
for f in ("rerun/yn_facts.txt", "rerun/cores.txt", "rerun/margin_premise.txt", "corrections.csv", "corrections_beyond.csv",
          "new_tasks.csv", "new_findings.csv", "structure_wording.csv", "dry_run.txt", "dry_run_beyond.txt"):
    show(f"bytes of {f}", "same", "same" if (old / f).read_bytes() == (new / f).read_bytes() else "differs")
print(f"{bad} mismatches")
sys.exit(bool(bad))
