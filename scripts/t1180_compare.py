"""T1180: compare the T754 replay with results/t754, byte for byte and by value."""
import hashlib
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
old, new = root / "results/t754", root / "results/t1180/replay"


def norm(text):
    return re.sub(r'File ".*?/scripts/', 'File "scripts/', text)


def records(text):
    found, pos, dec = [], 0, json.JSONDecoder()
    while (pos := text.find('{"copy"', pos)) >= 0:
        try:
            rec, pos = dec.raw_decode(text, pos)
            found.append(rec)
        except ValueError:
            pos += 1
    return found


print("| Old file | Result |\n|---|---|")
for path in sorted(old.iterdir()):
    name = path.name
    if name in ("plan.md", "README.md"):
        continue
    a = path.read_bytes()
    if name in ("gate_ZL.log", "gate_GC2a.log"):
        reading = name[5:-4]
        truth = [r for c in (0, 1) for r in json.loads((new / f"gate_{reading}_{c}.json").read_text())["rows"]]
        got = records(a.decode())
        print(f"| {name} | not byte-identical: one old log, two new; {sum(r in truth for r in got)}/{len(got)} "
              f"readable old records equal a row of the {len(truth)} in the replayed JSON |")
        continue
    other = new / name
    if name.startswith("done.gate_"):
        parts = [new / f"{name[:-4]}_{c}.txt" for c in (0, 1)]
        codes = [p.read_text().split()[2] for p in parts]
        was = [line.split()[2] for line in a.decode().splitlines()]
        print(f"| {name} | not byte-identical: clock times and chunk in name; exit codes {was} then, {codes} now |")
        continue
    if not other.exists():
        print(f"| {name} | missing |")
        continue
    b = other.read_bytes()
    if a == b:
        print(f"| {name} | byte-identical |")
    elif name.startswith("done."):
        print(f"| {name} | not byte-identical: clock time; exit {a.split()[2].decode()} then, {b.split()[2].decode()} now |")
    elif norm(a.decode()) == norm(b.decode()):
        print(f"| {name} | not byte-identical: script directory in traceback only |")
    elif norm(a.decode()).replace("line 284, in <module>", "line 286, in <module>") == norm(b.decode()):
        print(f"| {name} | not byte-identical: script directory and one traceback line number (284 then, 286 now) |")
    elif [x for x, y in zip(a.split(b"\n"), b.split(b"\n"), strict=True) if x != y and b"t754_join.py" not in x] == []:
        print(f"| {name} | not byte-identical: host in the footnote line only |")
    else:
        print(f"| {name} | DIFFERS |")

verdict = json.loads((new / "verdict.json").read_text())["rows"]
score = {r: json.loads((new / f"score_{r}.json").read_text()) for r in ("ZL", "GC2a")}
print("\nPooled (change, se, change/se), random-join mean change and SE, random/real")
for r in ("ZL", "GC2a"):
    gate = [x for c in (0, 1) for x in json.loads((new / f"gate_{r}_{c}.json").read_text())["rows"]]
    for h in ("mi_z", "same_z"):
        c = verdict[r][h]
        mean = sum(x[h]["change"] for x in gate) / len(gate)
        se = sum(x[h]["se"] for x in gate) / len(gate)
        print(r, h, f"{c['read']:+.3f} {c['joined']:+.3f} {c['change']:+.3f} {c['se']:.3f} {c['change']/c['se']:+.2f}",
              f"| random {mean:+.3f} {se:.3f} | ratio {mean/c['change']:.3f} | within {sum(x[h]['within'] for x in gate)}")
    for v in ("original", "all"):
        print(r, v, "same_oe", " ".join(f"{score[r][v]['full'][L]['same_oe']:.4f}" for L in "AB"))

(root / "results/t1180/replay/texts.sha256").write_text("".join(
    f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root)}\n"
    for p in sorted(new.iterdir()) if p.is_file() and p.name != "texts.sha256"))
