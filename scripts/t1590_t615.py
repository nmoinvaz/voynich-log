"""T1590: check the recount's model, controls and draws against T615's code, run unedited.
Usage: python3.14 -I -B t1590_t615.py stub|real REPO DL SCRATCH OUTFILE
stub replaces t252_joins with the recount's rule, so the closed file is not imported."""
import json, random, sys, types
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1590_count as C  # noqa: E402

mode, repo, dl, scratch, outfile = sys.argv[1], *(Path(a).resolve() for a in sys.argv[2:6])
if mode == "stub":
    stub = types.ModuleType("t252_joins")
    stub.joins = C.joins
    sys.modules["t252_joins"] = stub
else:
    assert mode == "real"
work = scratch / "work"
work.mkdir(parents=True, exist_ok=True)
sys.argv = ["t615_local_vocab.py", str(repo), str(dl / "bible"), str(work), str(dl), str(work), "controls"]
import t615_local_vocab as T  # noqa: E402

S = T.S
T.H.R.setup(work)
_, mo = T.texts()
res = {"mode": mode, "stubbed": mode == "stub", "texts": {}}
for L in "AB":
    base = C.model(L)
    for name, mine, theirs in (("model", base, mo[L]), ("planted", C.planted(base, L), T.planted(mo[L], L)),
                               ("flat", C.flat(base, L), T.flat_shuffle(mo[L], L))):
        rnd = random.Random(628)
        bad = {"sample": 0, "curve": 0, "splits": 0, "oneoff": 0}
        draws = 0
        for words in C.samples(mine):
            order = list(range(len(theirs)))
            rnd.shuffle(order)
            point = S.point(words)
            cut = S.curve(theirs, order)["4000"]
            count, split = C.splits(words)
            bad["sample"] += cut["words"] != len(words)
            bad["curve"] += cut != point
            bad["splits"] += point["splits"] != len(split)
            bad["oneoff"] += point["oneoff"] != sum(n == 1 for n in count.values())
            draws += 1
        res["texts"][f"{name} {L}"] = {"pages_equal": mine == theirs, "draws": draws, "mismatches": bad}
res["pass"] = all(t["pages_equal"] and not any(t["mismatches"].values()) for t in res["texts"].values())
outfile.write_text(json.dumps(res, indent=1) + "\n")
print(json.dumps(res))
