"""T1665 score on the manuscript; refuses unless the committed gates passed. Usage: t1665_score.py OUT.json"""
import collections
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1665_lib as lib  # noqa: E402


def within(L):
    """Adjacent repeats inside lines against a shuffle of all the page's readable words."""
    pages = collections.defaultdict(list)
    for l in L:
        pages[l[1]].append(l[2])
    o, e, n_pairs = 0, 0.0, 0
    for rows in pages.values():
        c = collections.Counter(w for ws in rows for w in ws if w)
        n = sum(c.values())
        pairs = [(a, b) for ws in rows for a, b in zip(ws, ws[1:]) if a and b]
        if n > 1:
            e += len(pairs) * sum(v * (v - 1) for v in c.values()) / (n * (n - 1))
            o += sum(a == b for a, b in pairs)
            n_pairs += len(pairs)
    return {"pairs": n_pairs, "O": o, "E": e, "OE": o / e if e else None}


if __name__ == "__main__":
    if not json.loads((lib.OUT / "controls.json").read_text())["passed"]:
        sys.exit("gates failed: the manuscript is not scored")
    out = {}
    for name, f in lib.TRANSCRIPTIONS.items():
        L = lib.lines(lib.DL / "ivtff" / f)
        T = lib.turns(L)
        row = {"all": lib.test(L, T), "near": lib.test(L, T, lib.near), "within": within(L),
               "repeats": [[L[i][3], L[i + 1][3], L[i][2][-1]] for i in T if L[i][2][-1] == L[i + 1][2][0]]}
        for lg in "AB":
            row[lg] = lib.test(L, [i for i in T if L[i][0] == lg])
            row[f"within_{lg}"] = within([l for l in L if l[0] == lg])
        out[name] = row
        print(name, row["all"])
    rows = [out[n]["all"] for n in lib.TRANSCRIPTIONS]
    out["verdict"] = ("supported" if all(r["OE"] > 1 and r["p"] < .01 for r in rows) else
                      "refuted" if all(r["p"] > .05 and r["OE"] <= 1.5 for r in rows) else "mixed")
    print(out["verdict"])
    lib.dump(Path(sys.argv[1]), out)
