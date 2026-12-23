"""Compare the T719 replay with T719's committed results.
Usage: t1100_compare.py OLD NEW OUTDIR   (OLD results/t719, NEW the replay; writes compare.csv, files.csv, claims.csv, texts.sha256)"""
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

OLD, NEW, OUT = (Path(a) for a in sys.argv[1:4])
CELLS = ("1", "2", "3", "5", "A-1")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{path}.{k}" if path else k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, f"{path}[{i}]")
    else:
        yield path, x


def load(d, name):
    return json.loads((d / name).read_text())


files = sorted(p.relative_to(OLD) for p in OLD.rglob("*") if p.is_file())
rows, values = [], []
for f in files:
    if f.parts[0] == "superseded" or f.name in ("plan.md", "order.txt"):
        rows.append((str(f), "not replayed", ""))
        continue
    new = NEW / f
    if not new.exists():
        rows.append((str(f), "MISSING", ""))
        continue
    same = (OLD / f).read_bytes() == new.read_bytes()
    note = ""
    if not same:
        a, b = (OLD / f).read_text().splitlines(), new.read_text().splitlines()
        diff = [(i + 1, x, y) for i, (x, y) in enumerate(zip(a, b)) if x != y]
        note = f"{len(diff)} of {len(a)} lines differ, {len(b)} replayed lines, first at line {diff[0][0] if diff else min(len(a), len(b)) + 1}"
    rows.append((str(f), "identical" if same else "DIFFERS", note))
    if f.suffix == ".json":
        a, b = dict(leaves(load(OLD, f))), dict(leaves(load(NEW, f)))
        for k in list(a) + [k for k in b if k not in a]:
            x, y = a.get(k, "absent"), b.get(k, "absent")
            values.append((str(f), k, repr(x), repr(y), type(x) is type(y) and x == y))

claims = []


def claim(source, what, logged, got):
    claims.append((source, what, logged, got, logged == got))


# hashes T719 recorded before its gate and score
for line in (OLD / "order.txt").read_text().splitlines():
    m = re.match(r"([0-9a-f]{60,64})\s+(\S+)$", line)
    if m and (NEW / m[2]).is_file() and not m[2].startswith(".."):
        claim("order.txt", f"sha256 {m[2]}", m[1][:16], sha(NEW / m[2])[:16])

score = {r: {c: load(NEW, f"score_{r}_{c}.json") for c in CELLS} for r in ("ZL3b", "IT2a")}
calib = {(r, l, h): load(NEW, f"calib_{r}_{l}_{h}.json") for r in score for l in "AB" for h in ("mi", "same")}


def per_hand(reading, f, hands="123"):
    return ", ".join(f(score[reading][c]) for c in hands)


def short(x):
    return f"{x:.2f}".replace("0.", ".", 1)


F = "findings.csv F831"
claim(F, "ZL MI plant found /20, hands 1-3", "20, 20, 20", per_hand("ZL3b", lambda s: str(s["hits_mi"])))
claim(F, "ZL same-glyph plant found /20, hands 1-3", "20, 17, 17", per_hand("ZL3b", lambda s: str(s["hits_same"])))
claim(F, "ZL MI z, hands 1-3", "31.9, 65.7, 71.6", per_hand("ZL3b", lambda s: f"{s['value']['mi_z']:.1f}"))
claim(F, "ZL same-glyph z, hands 1-3", "-7.1, -6.5, -4.3", per_hand("ZL3b", lambda s: f"{s['value']['same_z']:.1f}"))
claim(F, "ZL same-glyph O/E, hands 1-3", ".72, .74, .83", per_hand("ZL3b", lambda s: short(s["value"]["same_oe"])))
claim(F, "IT2a same-glyph z, hands 1-3", "-5.5, -4.9, -1.3", per_hand("IT2a", lambda s: f"{s['value']['same_z']:.1f}"))
claim(F, "IT2a same-glyph O/E, hands 1-3", ".77, .81, .94", per_hand("IT2a", lambda s: short(s["value"]["same_oe"])))
claim(F, "IT2a same-glyph plant found /20, hands 1-3", "19, 9, 15", per_hand("IT2a", lambda s: str(s["hits_same"])))
claim(F, "all three ZL hands testable and past both bars", "yes, yes, yes",
      per_hand("ZL3b", lambda s: "yes" if s["testable_item2"] and s["present_item2"] else "no"))
verdicts = load(NEW, "verdicts.json")
claim(F, "ZL MI half, same-glyph half, item 2", "shared, shared, shared", ", ".join(verdicts["ZL3b"][k] for k in ("mi", "same", "item2")))
claim(F, "IT2a MI half, same-glyph half, item 2", "shared, untestable, untestable", ", ".join(verdicts["IT2a"][k] for k in ("mi", "same", "item2")))
claim(F, "IT2a hands testable on same-glyph half (of 1-3)", "1", ",".join(c for c in "123" if score["IT2a"][c]["testable_same"]))
claim(F, "hand 5 and A-1 untestable on same-glyph half, both readings", "yes",
      "yes" if not any(score[r][c]["testable_same"] for r in score for c in ("5", "A-1")) else "no")
claim(F, "pooled item 2 checks against T389 and T690", "all true", "all true" if all(load(NEW, "repro.json")["checks"].values()) else "not all")
claim(F, "cells whose unplanted bases equal T690's", "10", str(sum(load(NEW, f"gate_{r}_{c}.json")["unplanted_equals_t690"] for r in score for c in CELLS)))
claim(F, "cells whose real values equal T690's", "10", str(sum(s["equals_t690"] for r in score.values() for s in r.values())))
off = max(abs(c["planted_mean"] - c["target"]) / abs(c["target"]) for c in calib.values())
claim(F, "8 calibrations within 4% of halfway", "yes", "yes" if off <= .04 else "no")

# T719's plan.md tables
plan = (OLD / "plan.md").read_text().splitlines()
for line in plan:
    c = [x.strip() for x in line.strip().strip("|").split("|")]
    if len(c) == 9 and c[0] in score and c[1] in ("A", "B"):
        k = calib[c[0], c[1], "mi" if c[2].startswith("MI") else "same"]
        got = [f"{k['logged']:.2f}", f"{k['base_mean']:.2f}", f"{k['target']:.2f}", f"{k['strength']:.4f}", f"{k['planted_mean']:.2f}",
               f"{(k['planted_mean'] - k['target']) / abs(k['target']):+.1%}"]
        claim("plan.md calibration", f"{c[0]} {c[1]} {c[2]}: logged, base, target, strength, planted, off", " / ".join(c[3:]), " / ".join(got))
expect = [l for l in (NEW / "expect.md").read_text().splitlines() if re.match(r"\| (ZL3b|IT2a) ", l)]
for a, b in zip([l for l in plan if re.match(r"\| (ZL3b|IT2a) \| (\d|A-1) \|", l)], expect, strict=True):
    claim("plan.md expected detection", " ".join(x.strip() for x in a.split("|")[1:3]), a, b)

OUT.mkdir(parents=True, exist_ok=True)
for name, head, data in (("files.csv", ("file", "bytes", "note"), rows),
                         ("compare.csv", ("file", "key", "t719", "replay", "equal"), values),
                         ("claims.csv", ("source", "claim", "logged", "replay", "equal"), claims)):
    with open(OUT / name, "w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head)
        w.writerows(data)
(OUT / "replay" / "texts.sha256").write_text("".join(
    f"{sha(p)}  {p.relative_to(OUT / 'replay')}\n" for p in sorted(NEW.rglob("*")) if p.is_file()))

for r in rows:
    print(*r)
print("json values", len(values), "unequal", sum(not v[4] for v in values))
for v in [v for v in values if not v[4]][:20]:
    print("  UNEQUAL", v)
print("claims", len(claims), "unequal", sum(not c[4] for c in claims))
for c in claims:
    if not c[4]:
        print("  UNEQUAL", c)
