"""T1104: compare the replay with T765's files, and recompute the numbers T765 and F857 state by hand.

Usage: t1104_compare.py REPO BIBLES DL"""
import csv
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t765_len as T  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OLD, NEW = ROOT / "results/t765", ROOT / "results/t1104/replay"
FILES = ("gate_ZL3b.json", "gate_IT2a.json", "score_ZL3b.json", "score_IT2a.json", "t765.md", "t765.svg")


def leaves(v, path=""):
    if isinstance(v, (dict, list)):
        for k, x in v.items() if isinstance(v, dict) else enumerate(v):
            yield from leaves(x, f"{path}.{k}" if path else str(k))
    else:
        yield path, v


print("## Files\n\n| File | Bytes compare | Numbers | Differing |\n|---|---|---:|---:|")
rows = []
for name in FILES:
    same = "identical" if (OLD / name).read_bytes() == (NEW / name).read_bytes() else "DIFFERENT"
    count = differ = "-"
    if name.endswith(".json"):
        old = dict(leaves(json.loads((OLD / name).read_text())))
        new = dict(leaves(json.loads((NEW / name).read_text())))
        keys = sorted(old.keys() | new.keys())
        rows += [(name, k, old.get(k), new.get(k)) for k in keys]
        count, differ = len(keys), sum(old.get(k) != new.get(k) for k in keys)
    print(f"| `{name}` | {same} | {count} | {differ} |")
with open(ROOT / "results/t1104/compare.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(("file", "value", "t765", "replay"))
    w.writerows(rows)

gate = {r: json.loads((NEW / f"gate_{r}.json").read_text()) for r in T.READINGS}
score = {r: json.loads((NEW / f"score_{r}.json").read_text()) for r in T.READINGS}
Z, I = score["ZL3b"], score["IT2a"]


def dec(v, n=3, sign=True):
    """A number as T765 writes it: no leading zero."""
    return f"{v:{'+' if sign else ''}.{n}f}".replace("0.", ".", 1)


def p(v):
    return dec(v, 2 if v >= .05 else 3, False)


def span(v):
    return f"{dec(v[0])} to {dec(v[1])}"


def first_line_share(section):
    L = T.W.loader("logged")(Path(sys.argv[1]) / "voynich_20261028/data/ZL3b-n.txt")
    ups = [a[4] for a, b in zip(L, L[1:]) if a[1] == b[1] and not a[5] and not b[4] and b[0] == section]
    assert len(ups) == Z[section]["class"]["pairs"]
    return f"{100 * sum(ups) / len(ups):.0f}%"


claims = []


def claim(where, what, stated, got):
    claims.append((where, what, stated, got))


for s, excess, pval in (("A", "-.020", ".87"), ("B", "+.011", ".26")):
    v = Z[s]["class"]
    claim("README, F857", f"ZL {s} excess", excess, dec(v["excess"]))
    claim("README, F857", f"ZL {s} p", pval, p(v["p"]))
for r, s, n, excess, interval, pval in (("ZL3b", "A", "1323", "-.020", "-.055 to +.015", ".87"),
                                        ("ZL3b", "B", "1988", "+.011", "-.027 to +.045", ".26"),
                                        ("IT2a", "A", "1304", "+.003", "-.025 to +.035", ".42"),
                                        ("IT2a", "B", "1973", "+.034", "-.003 to +.069", ".023")):
    v = score[r][s]["class"]
    claim("README table", f"{r} {s} pairs, excess, interval, p", f"{n}, {excess}, {interval}, {pval}",
          f"{v['pairs']}, {dec(v['excess'])}, {span(v['interval'])}, {p(v['p'])}")
claim("F857", "IT2a B excess (p)", "+.034 (.023)", f"{dec(I['B']['class']['excess'])} ({p(I['B']['class']['p'])})")
claim("README", "both ZL intervals stop short of +.05", "True",
      str(all(Z[s]["class"]["interval"][1] < .05 for s in "AB")))
for r, s, n in (("ZL3b", "A", "20/20"), ("ZL3b", "B", "19/20"), ("IT2a", "A", "19/20"), ("IT2a", "B", "19/20")):
    claim("README, F857" if r == "ZL3b" else "README", f"{r} {s} plants detected", n, f"{gate[r][s]['detected']}/20")
claim("README", "excess needed, ZL A and B", "+.029, +.029", ", ".join(dec(gate["ZL3b"][s]["needed"]) for s in "AB"))
claim("README", "92 ZL (IT2a 27) pairs differ as written", "92, 27",
      f"{Z['differ_as_written']}, {I['differ_as_written']}")
claim("README", "as written: ZL A p, ZL B p, IT2a B p", ".62, .33, .019",
      f"{p(Z['A']['written']['p'])}, {p(Z['B']['written']['p'])}, {p(I['B']['written']['p'])}")
claim("README", "two classes held: IT2a B", "+.025 (.031)",
      f"{dec(I['B']['class2']['excess'])} ({p(I['B']['class2']['p'])})")
v = Z["B"]["second"]
claim("README", "second class, ZL B: O/E, same, expected, p", "1.06, 472, 445.7, .010",
      f"{v['ratio']:.2f}, {v['same']}, {v['same_expected']:.1f}, {p(v['same_p'])}")
claim("F857", "second class, ZL B: O/E, p", "1.06, .010", f"{v['ratio']:.2f}, {p(v['same_p'])}")
claim("README", "second class, IT2a B: O/E, p", "1.05, .040",
      f"{I['B']['second']['ratio']:.2f}, {p(I['B']['second']['same_p'])}")
claim("README", "mutual information p, ZL B and IT2a B", ".035, .26",
      f"{p(v['mi_p'])}, {p(I['B']['second']['mi_p'])}")
claim("README", "second class in A: no p below .05", "True",
      str(all(score[r]["A"]["second"][k] >= .05 for r in T.READINGS for k in ("same_p", "mi_p"))))
claim("README", "page held only: ZL A, IT2a A excess", "-.087, -.058",
      f"{dec(Z['A']['page']['excess'])}, {dec(I['A']['page']['excess'])}")
claim("README", "page held only: both A intervals below 0", "True",
      str(all(score[r]["A"]["page"]["interval"][1] < 0 for r in T.READINGS)))
for s, stated, share in (("A", "a third", "33%"), ("B", "a sixth", "16%")):
    claim("README", f"ZL {s} openers with no different partner ({stated})", share,
          f"{100 * (1 - Z[s]['class']['movable'] / Z[s]['class']['pairs']):.0f}%")
for s, share in (("A", "18%"), ("B", "24%")):
    claim("README", f"ZL {s} pairs whose upper line starts a paragraph", share, first_line_share(s))
claim("README", "B excess, IT2a minus ZL", ".023", dec(I["B"]["class"]["excess"] - Z["B"]["class"]["excess"], 3, False))
calls = [T.verdict([score[r][s]["class"]["p"] for s in "AB"], [gate[r][s]["detected"] for s in "AB"])
         for r in T.READINGS]
claim("README, F857", "verdict ZL, IT2a", "first glyph only, mixed", ", ".join(calls))


def at_gate_commit(name):
    r = subprocess.run(["git", "-C", str(ROOT), "show", f"d9a5131b:results/t765/{name}"], capture_output=True)
    return r.stdout if r.returncode == 0 else None


claim("README, F857", "gate files at d9a5131b equal the replay", "True",
      str(all(at_gate_commit(f"gate_{r}.json") == (NEW / f"gate_{r}.json").read_bytes() for r in T.READINGS)))
claim("README, F857", "no score file at d9a5131b", "True",
      str(all(at_gate_commit(f"score_{r}.json") is None for r in T.READINGS)))

print("\n## Numbers written by hand\n\n| Source | Value | T765 states | Replay | Same |\n|---|---|---|---|---|")
for where, what, stated, got in claims:
    print(f"| {where} | {what} | {stated} | {got} | {'yes' if stated == got else 'NO'} |")
print(f"\n{sum(a[2] == a[3] for a in claims)} of {len(claims)} rows match.")
