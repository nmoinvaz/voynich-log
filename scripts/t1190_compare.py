"""Compare a replayed T807 folder with results/t807 and the logged numbers."""
import csv
import filecmp
import hashlib
from pathlib import Path
import re
import sys

new = Path(sys.argv[1])
old = Path(sys.argv[2])
log = sys.argv[3] if len(sys.argv) > 3 else ""


def read(name):
    with (new/(name+".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


print("## Files\n\n| File | Bytes | Identical |\n|---|---:|---|")
for p in sorted(old.glob("*.csv")):
    q = new/p.name
    same = q.exists() and filecmp.cmp(p, q, shallow=False)
    print(f"| {p.name} | {p.stat().st_size:,} | {'yes' if same else 'NO'} |")
extra = sorted({p.name for p in new.glob('*.csv')}-{p.name for p in old.glob('*.csv')})
print("\nExtra replayed files:", extra or "none")

units = {(r["scope"], r["unit"], r["field"]): r for r in read("units")
         if r["reader"] == "normal" and r["branch"] == "any"}
pos = {r["position"]: r for r in read("positions") if r["edition"] == "3b"}
src = {r["edition"]: r for r in read("sources")}["3b"]
counts, inventory = read("counts"), read("inventory")
assigned = {r["finding"] for r in counts}
named = {r["finding"] for r in counts if r["role"] != "token-screen"}
flags = read("flagged")
rows = []


def add(name, logged, got):
    rows.append((name, logged, got, "yes" if str(logged) == str(got) else "NO"))


def ratio(name, logged, key):
    r = units[key]
    n, d = int(r["affected"]), int(r["original"])
    add(name, logged, f"{n:,}/{d:,} {100*n/d:.2f}%")


for r in read("gate"):
    add("gate: "+r["test"], {"original all loci": "658 728 failed", "lowercase first branch": "658 658 pass",
        "expanded inventory": "728 728 pass"}[r["test"]], f"{r['expected']} {r['observed']} {r['status']}")
add("bracket loci, two-choice, three-choice groups", "728 814 3",
    f"{src['bracket_loci']} {src['binary']} {src['ternary']}")
branches = [r for r in read("branches") if r["edition"] == "3b"]
add("single changes tried", 820, sum(int(r["branch"]) > 1 for r in branches))
if log:
    got = re.search(r"Reader lines (\d+) (\d+) (\d+)", Path(log).read_text())
    add("vx, T130, T328 lines", "4118 4118 4023", " ".join(got.groups()))
for name, key, logged in [("all", "all", "809/39,020 2.07%"), ("paragraph text", "type-P", "650/35,069 1.85%"),
        ("line first", "first", "107/4,130 2.59%"), ("line last", "last", "138/4,130 3.34%"),
        ("before gap", "before-gap", "21/746 2.82%"), ("after gap", "after-gap", "16/746 2.14%"),
        ("either side", "gap-adjacent", "33/1,411 2.34%"), ("paragraph head", "marked-head", "18/740 2.43%"),
        ("head including @", "head-or-locator", "18/744 2.42%"), ("label", "type-L", "70/1,199 5.84%")]:
    r = pos[key]
    add("position: "+name, logged,
        f"{int(r['touched']):,}/{int(r['slots']):,} {100*int(r['touched'])/int(r['slots']):.2f}%")
for name, logged, key in [
        ("A/B paragraph tokens", "571/34,190 1.67%", ("All", "word", "word")),
        ("line-opening words", "103/4,023 2.56%", ("All", "first", "word")),
        ("line-opening glyphs", "30/4,023 0.75%", ("All", "first", "initial")),
        ("paired opening words", "166/3,311 5.01%", ("All", "pair", "word")),
        ("paired opening glyphs", "49/3,311 1.48%", ("All", "pair", "initial")),
        ("T679 later-line words", "37/624 5.93%", ("All", "seven", "word")),
        ("label spellings", "59/1,159 5.09%", ("All", "type-L", "word")),
        ("T409 label closers", "13/1,072 1.21%", ("All", "closer-label", "closer")),
        ("T294 paragraph edges", "23/225 10.22%", ("All", "catch", "word")),
        ("T294 full sides", "47/225 20.89%", ("All", "foot", "word")),
        ("T294 quire joins", "6/17 35.29%", ("All", "foot-quire", "word")),
        ("T790 pooled windows", "1,029/17,512 5.88%", ("All", "phrase", "word")),
        ("T790/T799 B windows", "503/9,425 5.34%", ("B", "phrase", "word")),
        ("T782 plant pairs", "14/14 100.00%", ("All", "plant-original", "word")),
        ("T789 literal pairs", "13/13 100.00%", ("All", "plant-literal", "word")),
        ("T789 no-arum pairs", "12/12 100.00%", ("All", "plant-no-arum", "word"))]:
    ratio(name, logged, key)
r = units["All", "closer-label", "closer"]
add("T409 category changes, losses, gains", "4 9 8", f"{r['changed_only']} {r['lost']} {r['gained']}")
add("findings: named frame, screen only, none, total", "221 570 103 894",
    f"{len(named)} {len(assigned-named)} {len(inventory)-len(assigned)} {len(inventory)}")
add("findings with any flag", 32, len({r['finding'] for r in flags}))
add("findings flagged on input or page-input rows", "F296 F373 F763 F874 F880 F884 F893",
    " ".join(sorted({r['finding'] for r in flags if r['role'] in ('input', 'page-input')})))
add("F373 flagged input", "B section-H-last",
    ", ".join(sorted({f"{r['scope']} {r['unit']}" for r in flags
                      if r['finding'] == 'F373' and r['role'] == 'input'})))
word = {b: set() for b in "23"}
for r in read("events_normal"):
    if r["unit"] == "word" and r["field"] == "word" and r["language"] in "AB" and r["state"] != "gain":
        word[r["branch"]].add(r["key"])
add("A/B word positions of third choices also in second", "3 of 3",
    f"{len(word['3'] & word['2'])} of {len(word['3'])}")

print("\n## Numbers\n\n| Number | Logged | Replayed | Match |\n|---|---|---|---|")
for row in rows:
    print("| "+" | ".join(map(str, row))+" |")
print("\nCompared:", len(rows), "mismatches:", sum(r[3] == "NO" for r in rows))
