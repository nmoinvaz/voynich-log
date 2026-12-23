"""Page-first and paragraph-first words of the layout units, to count how many the rare reading moves.
Run through t1583_run.py in own and rare mode. Usage: t1583_heads.py REPO BIBLES WORK DL OUT.json"""
import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t362_square as Q  # noqa: E402

mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); out = {}
for layout in "AB":
    pages, paras = {}, {}
    for u in Q.layout_units(repo, layout):
        ws = [w for l in u["lines"] for w in l]
        if not ws: continue
        pages.setdefault(u["page"], "".join(ws[0]))
        if u["sec"] == "H": paras[f"{u['page']} {len(paras)}"] = "".join(ws[0])
    out[f"{layout} page-first"] = pages
    out[f"{layout} H paragraph-first"] = paras
Path(sys.argv[5]).write_text(json.dumps(out))
