"""Compare the replay with results/t375 and with the numbers quoted in F383 and F391. Usage: t998_compare.py, from the worktree root"""
import re
from pathlib import Path
OLD, NEW = Path("results/t375"), Path("results/t998/replay")

pairs = [(f"t375_{t}.{e}", f"t375_{t}.{e}") for t in ("ZL3b-n", "IT2a-n") for e in ("md", "corrected.md")]
pairs += [("zl.log", "ZL3b-n.first.log"), ("it.log", "IT2a-n.first.log"), ("ZL3b-n.fix.log", "ZL3b-n.fix.log"), ("IT2a-n.fix.log", "IT2a-n.fix.log")]
for a, b in pairs:
    same = (OLD / a).read_bytes() == (NEW / b).read_bytes()
    nums = len(re.findall(r"[+-]?\d+(?:\.\d+)?%?", (OLD / a).read_text()))
    print(f"file | results/t375/{a} | replay/{b} | numbers {nums} | {'identical' if same else 'DIFFERS'}")


def read(name):
    d, side = {}, None
    for l in (NEW / name).read_text().splitlines():
        if m := re.match(r"### (End|Start) glyph \((\d+) line-edge tokens, (\d+) at stems; replication: gap vs line excess r (\S+), z (\S+)\)", l):
            side = m[1].lower(); d[side, "vec r"], d[side, "repz"] = m[4].rstrip(","), m[5]
        elif m := re.match(r"\| `(\w+)` \| (\S+) \| (\S+) \| (\S+) \| (\S+) \|", l):
            d[side, m[1]] = m.groups()[1:]
        elif m := re.match(r"Undo `(\w+)` -> `(\w+)` on (\d+) .*mid-line (\d+)% as written, (\d+)% after.*\((.*)\)\.", l):
            d["undo", m[1]] = (m[3], m[4], m[5], re.findall(r"(\d+)%", m[6]))
    return d


V = {(t, v): read(f"t375_{t}.{'md' if v == 'first' else 'corrected.md'}") for t in ("ZL3b-n", "IT2a-n") for v in ("first", "corrected")}
for row, t, v, label, key, i, logged in [
    *[("F383", "ZL3b-n", "first", f"end {g} excess", ("end", g), 0, x) for g, x in (("m", "+0.152"), ("r", "-0.088"), ("l", "-0.024"), ("o", "-0.024"))],
    ("F383", "ZL3b-n", "first", "end m z", ("end", "m"), 1, "36.2"), ("F383", "ZL3b-n", "first", "end r z", ("end", "r"), 1, "-16.8"),
    *[("F383", "ZL3b-n", "first", f"stem {g} excess", ("end", g), 2, x) for g, x in (("r", "-0.054"), ("o", "-0.029"), ("n", "+0.035"), ("y", "+0.180"), ("m", "+0.007"))],
    ("F383", "ZL3b-n", "first", "stem r z", ("end", "r"), 3, "-5.8"), ("F383", "ZL3b-n", "first", "stem y z", ("end", "y"), 3, "2.7"),
    ("F383", "ZL3b-n", "first", "stem m z", ("end", "m"), 3, "2.6"),
    ("F383", "ZL3b-n", "first", "vector r", ("end", "vec r"), None, "+0.74"), ("F383", "ZL3b-n", "first", "vector z", ("end", "repz"), None, "4.2"),
    ("F383", "IT2a-n", "first", "vector z", ("end", "repz"), None, "4.8"),
    *[("F383", t, "first", f"undo {n}", ("undo", "m"), i, x) for t, vals in (("ZL3b-n", ("543", "56", "77")), ("IT2a-n", ("576", "56", "76")))
      for i, (n, x) in enumerate(zip(("words", "as written %", "after m->r %"), vals))],
    ("F383", "ZL3b-n", "first", "other partners %", ("undo", "m"), 3, "10"), ("F383", "IT2a-n", "first", "other partners %", ("undo", "m"), 3, "11"),
    *[("F383", "ZL3b-n", "first", f"start {g} excess", ("start", g), 0, x) for g, x in (("y", "+0.121"), ("s", "+0.093"), ("d", "+0.058"))],
    ("F383", "ZL3b-n", "first", "start vector r", ("start", "vec r"), None, "+0.72"), ("F383", "ZL3b-n", "first", "start vector z", ("start", "repz"), None, "3.7"),
    *[("F391", "ZL3b-n", "corrected", f"end {g} excess", ("end", g), 0, x) for g, x in
      (("m", "+0.142"), ("r", "-0.118"), ("l", "-0.049"), ("o", "-0.021"), ("y", "+0.018"), ("g", "+0.016"), ("d", "+0.011"), ("n", "+0.011"))],
    *[("F391", "ZL3b-n", "corrected", f"end {g} z", ("end", g), 1, x) for g, x in
      (("m", "36.2"), ("r", "-16.8"), ("l", "-7.6"), ("o", "-6.7"), ("y", "3.9"), ("g", "11.2"), ("d", "5.2"), ("n", "4.0"))],
    *[("F391", "ZL3b-n", "corrected", f"stem {g} excess", ("end", g), 2, x) for g, x in (("m", "+0.015"), ("r", "-0.068"), ("d", "+0.036"), ("y", "+0.031"), ("n", "+0.016"))],
    *[("F391", "ZL3b-n", "corrected", f"stem {g} z", ("end", g), 3, x) for g, x in (("m", "2.6"), ("r", "-5.8"), ("d", "7.2"), ("y", "2.7"))],
    ("F391", "IT2a-n", "corrected", "end m excess", ("end", "m"), 0, "+0.152"), ("F391", "IT2a-n", "corrected", "end m z", ("end", "m"), 1, "33.9"),
    ("F391", "IT2a-n", "corrected", "stem m z", ("end", "m"), 3, "3.1"),
    ("F391", "ZL3b-n", "corrected", "undo as written %", ("undo", "m"), 1, "56"), ("F391", "ZL3b-n", "corrected", "undo m->r %", ("undo", "m"), 2, "77"),
    ("F391", "ZL3b-n", "corrected", "best other partner %", ("undo", "m"), (3, 0), "76"), ("F391", "ZL3b-n", "corrected", "non-form glyphs to r %", ("undo", "m"), (3, 1), "25"),
    ("F391", "ZL3b-n", "first", "uncentered y excess", ("end", "y"), 0, "+0.148"),
    *[("F388", "ZL3b-n", "first", f"end {g} excess", ("end", g), 0, x) for g, x in (("m", "+0.152"), ("r", "-0.088"), ("l", "-0.024"), ("o", "-0.024"), ("n", "+0.033"))],
    ("F388", "ZL3b-n", "first", "end n z", ("end", "n"), 1, "4.0"),
]:
    d = V[t, v]; got = d[key]
    if isinstance(i, tuple): got = got[i[0]][i[1]]
    elif i is not None: got = got[i]
    if isinstance(got, list): got = got[0]
    print(f"num | {row} | {t} | {label} | {logged} | {got} | {'yes' if got == logged else 'NO'}")
