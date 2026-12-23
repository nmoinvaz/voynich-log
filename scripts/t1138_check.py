"""Check the numbers quoted in the T714 README and F810 against the replayed tables."""
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "results/t1138/replay"
text = (root / "tables.md").read_text()


def section(title):
    body = text.split(f"## {title}\n", 1)[1].split("\n## ")[0]
    rows = [[c.strip() for c in line.split("|")[1:-1]]
            for line in body.splitlines() if line.startswith("|")]
    return rows[2:]


paired = {tuple(r[:3]): r[3:] for r in section("Paired GC minus ZL")}
lines = {tuple(r[:2]): r[2:] for r in section("Group inventory")}
print("| Source | Number | Logged | Replayed | Match |\n| --- | --- | --- | --- | --- |")
bad = 0


def show(source, name, logged, value):
    global bad
    places = Decimal(1).scaleb(-len(logged.split(".")[1])) if "." in logged else Decimal(1)
    got = Decimal(value).quantize(places, ROUND_HALF_UP)
    ok = got == Decimal(logged)
    bad += not ok
    print(f"| {source} | {name} | {logged} | {value} | {'yes' if ok else 'no'} |")


def triple(source, key, logged):
    for part, was, value in zip(("estimate", "low", "high"), logged.split(), paired[key]):
        show(source, f"{' '.join(key)} {part}", was, value)


for source, key, logged in (
        ("README", ("B", "differ", "identical"), "+0.0169 +0.0084 +0.0282"),
        ("README", ("B", "differ", "other"), "+0.0205 +0.0075 +0.0391"),
        ("README", ("B", "differ", "other−identical"), "+0.0037 -0.0146 +0.0254"),
        ("README", ("B", "differ", "different"), "+0.0206 +0.0019 +0.0461"),
        ("README", ("B", "differ", "different−identical"), "+0.0037 -0.0197 +0.0314"),
        ("README", ("A", "differ", "other−identical"), "+0.0564 +0.0032 +0.1171"),
        ("README", ("A", "differ", "different−identical"), "+0.0062 -0.0773 +0.1043"),
        ("F810", ("B", "differ", "identical"), "+.017 +.008 +.028"),
        ("F810", ("B", "differ", "other"), "+.021 +.008 +.039"),
        ("F810", ("B", "differ", "other−identical"), "+.004 -.015 +.025"),
        ("F810", ("B", "differ", "different"), "+.021 +.002 +.046"),
        ("F810", ("B", "differ", "different−identical"), "+.004 -.020 +.031")):
    triple(source, key, logged)
show("F810", "A other−identical estimate", "+.056", paired["A", "differ", "other−identical"][0])
show("F810", "A other−identical low", "+.003", paired["A", "differ", "other−identical"][1])
show("F810", "A other−identical high", "+.117", paired["A", "differ", "other−identical"][2])
show("F810", "A readable gap estimate", "+.006", paired["A", "differ", "different−identical"][0])
for source, key, column, logged in (
        ("README, F810", ("B", "differ"), 1, "719"), ("README, F810", ("B", "differ"), 2, "637"),
        ("README", ("B", "differ"), 3, "415")):
    show(source, f"{' '.join(key)} lines, {'identical other readable'.split()[column-1]}", logged,
         lines[key][column])
finals = {tuple(r[:4]): int(r[4]) for r in section("Changed final glyphs")}
pairs = {k[2:]: v for k, v in finals.items() if k[:2] == ("B", "differ")}
for name, logged, value in (("r to s", "15", pairs["r", "s"]), ("s to r", "15", pairs["s", "r"]),
                            ("y to o", "8", pairs["y", "o"]),
                            ("other pairs", "28", sum(pairs.values()) - 38),
                            ("all changes", "66", sum(pairs.values()))):
    show("README", f"B differ finals, {name}", logged, str(value))
for label in ("identical", "other"):
    lo, hi = map(Decimal, paired["B", "agree", label][1:])
    ok = lo <= 0 <= hi
    bad += not ok
    print(f"| README, F810 | B agree {label} interval holds 0 | yes | {lo} to {hi} | {'yes' if ok else 'no'} |")
call = "mixed" if "Exploratory decision in B — mixed." in text else "other"
bad += call != "mixed"
print(f"| README, F810 | decision | mixed | {call} | {'yes' if call == 'mixed' else 'no'} |")
print(f"\nMismatches: {bad}")
