"""T457: score the generated arms or the Voynich through the topic pipeline. Plan: results/t457/plan.md.
Usage: python -I -B t457_score.py SCRIPTS DL OUTDIR WORKDIR PART...   PART is an arm name or `voynich`; one JSON file per part.
WORKDIR holds <arm>/<seed>.json from t457_batches.py. Set OMP_NUM_THREADS, OPENBLAS_NUM_THREADS and VECLIB_MAXIMUM_THREADS to 1."""
import json, sys, time
from pathlib import Path
SCRIPTS, DL, OUT, WORK = map(Path, sys.argv[1:5])
sys.path.insert(0, str(SCRIPTS))
import t457_topics as T  # noqa: E402

P = T.Pages(DL / "t457_topic/repo")
for part in sys.argv[5:]:
    t0 = time.time()
    if part == "voynich":
        V = [P.lines[f] for f in P.folios]
        out = {"as published": T.score(V, P, 10_000, 457)[0], "line joins fixed": T.score(V, P, 10_000, 457, join=" ")[0]}
    else:
        out = {"runs": [], "topics": []}
        made = json.loads((OUT / f"generated_{part}.json").read_text())["sha256"]
        for f in sorted((WORK / part).glob("*.json"), key=lambda f: int(f.stem)):
            text = json.loads(f.read_text())
            assert T.sha(T.jsonl(text)) == made[int(f.stem)]
            r, t = T.score(text, P, 2_000, 457 + int(f.stem))
            if part == "D":
                r["line joins fixed"] = T.score(text, P, 0, 0, join=" ")[0]["hand x section"]
            out["runs"].append(r)
            out["topics"].append("".join(map(str, t)))
        assert len(out["runs"]) == 20
    (OUT / f"score_{part}.json").write_text(json.dumps(T.clean(out), indent=1) + "\n")
    print(part, f"{time.time() - t0:.0f} s", flush=True)
