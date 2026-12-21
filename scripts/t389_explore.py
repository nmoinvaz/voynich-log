"""T389 exploratory (decided after seeing the panel): item 4's line-break call on Dante cut to the Voynich's number of line-break
pairs, since the call's cut-off (break z < 2) is an absolute z and Dante has 4x the pairs.
Usage: t389_explore.py REPO BIBLES WORK DL OUT.jsonl"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t389_panel as P  # noqa: E402

if __name__ == "__main__":
    P.setup(sys.argv[1], sys.argv[2], sys.argv[4]); out = Path(sys.argv[5])
    nv = sum(1 for p in P.J.pairs(P.voynich()["L"]) if p[0] == "break")
    D = P.own("Dante"); pages = []
    for l in D["L"]:
        if not pages or pages[-1][-1][1] != l[1]: pages.append([])
        pages[-1].append(l)
    for k in range(1, len(pages) + 1):
        L = [l for pg in pages[:k] for l in pg]
        if sum(1 for p in P.J.pairs(L) if p[0] == "break") >= nv: break
    r = P.item4(dict(L=L))
    rec = dict(stage="explore", text=f"Dante, first {k} pages", item="4", voynich_break_pairs=nv, **r)
    with open(out, "a") as f: f.write(json.dumps(rec) + "\n")
    print(json.dumps(rec))
