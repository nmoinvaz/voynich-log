"""T479 exploratory, chosen after seeing the Czech A share: the Voynich A gain under other shuffle seeds, and the Czech control's gain
taken from its true key instead of the found one. Usage: t479_check.py REPO BIBLES WORK DL OUTDIR"""
import json, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t479_word_sum as W  # noqa: E402

repo, bib, dl, od = Path(sys.argv[1]).resolve(), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])
mx.setup(str(repo), str(dl)); W.RESTARTS = 0; lm = W.LM(bib, "Czech")
rows = {(r["kind"], r["layout"]): r for f in ("control", "voynich") for r in W.load(od / f"{f}.jsonl") if r["lang"] == "Czech"}
ctl, v = rows[("control", "A")], rows[("voynich", "A")]
truth_gain = ctl["real"]["truth"]["score"] - ctl["shuffled"][ctl["shuffled"]["best"]]["score"]
real = v["real"][v["real"]["best"]]["score"]; out = dict(control_gain_found_key=ctl["gain"], control_gain_true_key=truth_gain, voynich_gain_first=v["gain"], voynich_gain_other_seeds=[])
print(json.dumps(out), flush=True)
for seed in (1, 2, 3):
    r = W.solve(W.shuffled(W.voynich("A"), random.Random(seed)), lm)
    out["voynich_gain_other_seeds"].append(real - r[r["best"]]["score"]); print(json.dumps(out), flush=True)
    (od / "check.json").write_text(json.dumps(out, indent=1) + "\n")
