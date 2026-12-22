"""Why T514's legality control failed. Usage: PYTHONHASHSEED=0 t514_diag.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import scorecard as SC  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t498_sheet_mutate as T8  # noqa: E402
import t514_pen_slips as P  # noqa: E402

mx.setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5])
tab = TW.table(SC.words(SC.structure("A")))
grammar = [set().union(*map(T8.pairs, col)) for col in tab]
lines = [[tuple(w) for w in json.loads(ln)] for ln in open(out.parent / "t503" / "common_r020_A.lines.jsonl")]
_, made = P.slipped([[lines]], .2, 455, grammar)
bad = [(a, b) for a, b in made if not P.grammatical(b, grammar)]
ok = lambda w: all(T8.pairs(p) <= g for p, g in zip(TW.parts(w), grammar))
print("columns allowing an empty part:", [("^", "$") in g for g in grammar])
print(f"A seed 455, v 0.2: {len(made)} slips, {len(bad)} illegal")
print("intended words all legal:", all(P.grammatical(a, grammar) for a, _ in made))
print("illegal slips whose intended word is illegal as parts() splits it:", sum(not ok(a) for a, _ in bad))
print("illegal slips from a word with no core:", sum(not TW.parts(a)[1] for a, _ in bad))
