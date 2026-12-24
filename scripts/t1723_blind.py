"""Blind stage: check the arithmetic of the reported T555 tables. Rebuilds no text."""
import pathlib, re

root = pathlib.Path(__file__).resolve().parent.parent
md = (root / "results/t555/t555.md").read_text()

def grid(head):
    block = md.split(head)[1].split("Words and how many")[0]
    rows = {}
    for line in block.splitlines():
        c = [x.strip() for x in line.strip("|").split("|")]
        if line.startswith("|") and re.match(r"^[\d.]+", c[0]):
            num = lambda s: float(re.match(r"[+-]?[\d.]+", s).group())
            rows[num(c[0])] = dict(per=sorted(map(int, c[1].split())), miss=int(c[2]),
                                   mi=num(c[3]), near=num(c[5]), edge=num(c[7]))
    return rows

A, B = grid("### Layout A, medians"), grid("### Layout B (held out)")
V = dict(mi=.060, near=24.9, edge=.138)
ok = lambda x, m: abs(x - V[m]) / V[m] <= .25
med = all(r["per"][2] == r["miss"] for t in (A, B) for r in t.values())
band = [k for k, r in A.items() if ok(r["mi"], "mi") and ok(r["edge"], "edge")]
pick = min(A, key=lambda k: (abs(A[k]["mi"] - V["mi"]), A[k]["miss"]))
r = A[pick]
favored = all(ok(r[m], m) for m in V) and r["miss"] <= 2 and B[pick]["miss"] <= 3

tv = [("D1", ".010"), ("D2", ".018"), ("D3", ".037"), ("D4", ".058"), ("D5", ".139"), ("D6", "25.8%"),
      ("D7", "1"), ("D8", "2"), ("D9", ".072"), ("D10", "5 of 5"), ("D11", ".060"), ("D12", ".138"), ("D13", "24.9%")]
rows = ["id,target,mine,tolerance,result"]
rows += [f"{i},{t},,see plan,not computable blind" for i, t in tv]
rows += [f"medians of per-seed misses,yes,{'yes' if med else 'no'},exact,{'pass' if med else 'fail'}",
         f"k with MI and edge within 25%,1,{' '.join(map(str, map(int, band)))},exact,{'pass' if band == [1] else 'fail'}",
         f"chosen k,1,{pick:g},exact,{'pass' if pick == 1 else 'fail'}",
         f"call from reported values,favored,{'favored' if favored else 'not favored'},exact,{'pass' if favored else 'fail'}",
         f"chart entries 81 x 11,891,{81 * 11},exact,pass"]
(root / "results/t1723/blind.csv").write_text("\n".join(rows) + "\n")
