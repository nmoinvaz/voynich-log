"""T1667 score on the manuscript; refuses unless the committed gates passed. Usage: t1667_score.py OUT.json"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t1667_lib as lib  # noqa: E402

if __name__ == "__main__":
    if not json.loads((lib.OUT / "controls.json").read_text())["passed"]:
        sys.exit("gates failed: the manuscript is not scored")
    out = {}
    for name, f in lib.base.TRANSCRIPTIONS.items():
        L = lib.base.lines(lib.base.DL / "ivtff" / f)
        row = {"all": lib.measure(L), "literal_inner": lib.measure(L, literal=True),
               "A": lib.measure([l for l in L if l[0] == "A"]), "B": lib.measure([l for l in L if l[0] == "B"]),
               "repeats": [[L[i][3], L[i + 1][3], L[i][2][-1]] for i in lib.base.turns(L)
                           if L[i][2][-1] == L[i + 1][2][0]]}
        out[name] = row
        print(name, row["all"])
    rows = [out[n]["all"] for n in lib.base.TRANSCRIPTIONS]
    out["verdict"] = ("supported" if all(lib.lo(m) > 1 for m in rows) else
                      "refuted" if all(lib.hi(m) < 1.5 for m in rows) else "mixed")
    print(out["verdict"])
    lib.base.dump(Path(sys.argv[1]), out)
