import sys, json
from pathlib import Path
L = sys.argv[1]; lang = sys.argv[2]
sys.argv = ['x', '.', L + '/dl/bible', L + '/scripts', L + '/dl', '/dev/null']; sys.path.insert(0, L + '/scripts')
import t436_order5_diag as D
args = (Path('.').resolve(), Path(L + '/dl/bible').resolve(), Path(L + '/dl').resolve())
D.S.MOVES, D.S.RESTARTS = 1000000, int(__import__("os").environ.get("R", "2")); D.init(args, D.S.MOVES, D.S.RESTARTS)
r = D.case(("control", lang)); print(json.dumps(dict(lang=lang, noise=__import__("os").environ.get("VOYNICH_INIT_NOISE"), restarts=D.S.RESTARTS, score=r["solve_score"], acc=round(r['acc423'], 3), found=round(r['found'][1]), true=round(r['true'][1]))), flush=True)
