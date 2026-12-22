"""T785 check: page-first and paragraph-edge words of T362's layout units, to count how many the rare reading moves.
Usage: t785_heads.py REPO BIBLES WORK DL OUT.json (run through t785_rerun.py)"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); out = {}
    for layout in "AB":
        seen, heads, edges = set(), [], []
        for u in Q.layout_units(repo, layout):
            ws = [w for l in u["lines"] for w in l]
            if not ws: continue
            edges.append([u["sec"], "".join(ws[0]), "".join(ws[-1])])
            if u["page"] not in seen:
                seen.add(u["page"]); heads.append([u["page"], "".join(ws[0])])
        out[layout] = {"heads": heads, "edges": edges}
    Path(sys.argv[5]).write_text(json.dumps(out))
