"""T1161. Compare the replay with T623's table, README and finding F696, and write README.md.
Usage: t1161_compare.py (from the repo root)"""
import csv
import hashlib
import re
from pathlib import Path

D = Path("results/t1161")
R = D / "replay"
OLD = Path("results/t623")
NAMES = ["Matched / eligible", "Full bands", "Same labels, bands", "First", "Last", "Both", "Change", "Lower p"]
CONTROL = ["Matched / eligible", "Band only", "Adjusted", "Planted", "Plant p"]


def table(text):
    out = {}
    for line in text.splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if c[0] in ("ZL", "IT2a") and len(c) == 10:
            out.update({(f"{c[0]} {c[1]}", n): v for n, v in zip(NAMES, c[2:])})
        elif c[0] == "80/81":
            out.update({("Control", n): v for n, v in zip(CONTROL, c)})
    return out


old_text, new_text = (OLD / "t623.md").read_text(), (R / "t623.md").read_text()
old, new = table(old_text), table(new_text)
assert len(old) == 85 and old.keys() == new.keys()
rows = [("t623.md", f"{a}: {b}", v, new[a, b], v == new[a, b]) for (a, b), v in old.items()]

# pharmacy table of the old README
readme, seen = (OLD / "README.md").read_text(), 0
for line in readme.splitlines():
    c = [x.strip().replace("−", "-") for x in line.strip("|").split("|")]
    if c[0] in ("ZL", "IT2a"):
        for name, v in zip(["Matched / eligible", "Same labels, bands", "Both", "Change", "Lower p"], c[1:]):
            got = new[f"{c[0]} Pharmacy", name]
            same = v == got or (v.startswith(".") and v == got.lstrip("0"))
            rows.append(("README.md", f"{c[0]} Pharmacy: {name}", v, got, same))
            seen += 1
assert seen == 10

# F696: each quoted phrase rebuilt from the replay and searched in the old row
f696 = next(r for r in csv.reader(open("findings.csv")) if r[0] == "F696")
quote = " | ".join(f696)


def val(group, name): return float(new[group, name])


def p(group): return new[group, "Lower p"].lstrip("0")


change = [val(g, "Change") for g, n in new if n == "Change"]
phrases = [
    f"by +{min(change):.0f} to +{max(change):.0f} points",
    f"ZL {val('ZL Pharmacy', 'Both'):.1f} points, p {float(p('ZL Pharmacy')):.3f}".replace("p 0.", "p ."),
    f"IT2a {val('IT2a Pharmacy', 'Both'):.1f}, p {float(p('IT2a Pharmacy')):.2f}".replace("p 0.", "p ."),
    f"ZL {val('ZL Bath', 'Both'):.1f}, p {p('ZL Bath')}",
    f"IT2a {val('IT2a Bath', 'Both'):.1f}, p {p('IT2a Bath')}",
    f"pharmacy matched {new['ZL Pharmacy', 'Matched / eligible']} ZL, {new['IT2a Pharmacy', 'Matched / eligible']} IT2a",
    f"bath {new['ZL Bath', 'Matched / eligible']}, {new['IT2a Bath', 'Matched / eligible']}",
    f"plant p {new['Control', 'Plant p'].lstrip('0')}",
]
for s in phrases:
    rows.append(("F696", "quoted phrase", s if s in quote else "not found", s, s in quote))

# prose claims of the old README and F696
log = dict(line.split(" ", 1) for line in (R / "run.log").read_text().splitlines())
mutate = (R / "mutate.stderr").read_text()
low = {g: int(a) / int(b) for (g, n), v in new.items() if n == "Matched / eligible" and g != "Control" for a, b in [v.split("/")]}
claims = [
    ("Matched-only baseline is more negative than full bands, pharmacy, both readings",
     all(val(f"{r} Pharmacy", "Same labels, bands") < val(f"{r} Pharmacy", "Full bands") for r in ("ZL", "IT2a"))),
    ("Bath contrast stays negative in both readings", all(val(f"{r} Bath", "Both") < 0 for r in ("ZL", "IT2a"))),
    ("Text labels have the lowest coverage in both readings",
     all(min((g for g in low if g.startswith(r)), key=low.get) == f"{r} Text" for r in ("ZL", "IT2a"))),
    ("Unmatched dummy label drops out (80 of 81 matched)", new["Control", "Matched / eligible"] == "80/81"),
    ("Removing the plant halts the run", log["no-plant"].startswith("exit=1") and "within-group plant missed" in mutate),
    ("A fresh process repeats all rows (cmp)", (R / "t623.rerun.md").read_bytes() == (R / "t623.md").read_bytes()),
    ("Verdict line is Undecided", new_text.rstrip().endswith("\nUndecided.") and old_text.rstrip().endswith("\nUndecided.")),
]
identical = (R / "t623.md").read_bytes() == (OLD / "t623.md").read_bytes()
good = identical and all(r[4] for r in rows) and all(ok for _, ok in claims)
verdict = "supported" if good else "refuted"

hashes = "".join(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f}\n" for f in sorted(R.iterdir()) if f.name != "texts.sha256")
(R / "texts.sha256").write_text(hashes)

exits = [f"| {k} | {v.split()[0][5:]} | {v.split()[1][8:]} |" for k, v in log.items()]
out = f"""# T1161 · Does T623 reproduce on a replay of its own scripts?

**{verdict.capitalize()}.** The replayed `t623.md` is {"byte-identical to" if identical else "different from"} `results/t623/t623.md`.
{sum(r[4] for r in rows)} of {len(rows)} compared numbers and quotes match, and {sum(ok for _, ok in claims)} of {len(claims)} prose claims hold.
T623's own verdict stays undecided. This replay says nothing about what the labels mean.

![Label contrasts per reading and group in the replay of T623](contrast.svg)

## Commands

See [plan.md](plan.md). `scripts/t1161_run.sh` ran the three commands, one process at
`nice -n 10`, with Python 3.14.10 and `-I -B`. The old scripts ran unchanged, with no
patch. The solver was not called (last solver commit 73d38a1c).

```sh
bash scripts/t1161_run.sh
python3.14 -I -B scripts/t1161_compare.py
python3.14 -I -B scripts/t1161_graph.py
```

| Run | Exit | Seconds |
|---|---:|---:|
{chr(10).join(exits)}

Exit 1 is expected for `no-plant`: it raises `ValueError: within-group plant missed`.
The other scripts are `t1161_time.py` (timing step for the plan), `t1161_compare.py`
(this file) and `t1161_graph.py`. Hashes are in [replay/texts.sha256](replay/texts.sha256).

## Prose claims

| Claim | Holds |
|---|---|
{chr(10).join(f"| {c} | {'yes' if ok else 'NO'} |" for c, ok in claims)}

## Every compared number

| Source | Item | T623 | Replay | Match |
|---|---|---|---|---|
{chr(10).join(f"| {s} | {i} | {a} | {b} | {'yes' if ok else 'NO'} |" for s, i, a, b, ok in rows)}

F696's "rerun here: t623.md identical" is the byte comparison above. The constants in the
old plan match the code: 200 paragraph samples (`t385_b_jars.py:9`), seed 3855, 4,999
draws, and the cutoffs of 30 labels, p .01 and .03 (`t623_labels.py`). The plan declared
these not decisive, along with the README's remarks on the T385bx table and issue #35.
"""
(D / "README.md").write_text(out)
print(verdict, identical, len(rows), sum(r[4] for r in rows), claims)
