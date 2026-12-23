"""T989 phase 2 (information only): final score and key accuracy over seeds for a solver build with and without VOYNICH_APPROX.
  t989_phase2.py BIN BENCH OUT SEEDS FLAGS [p1 p2 p3]    FLAGS is the VOYNICH_APPROX value ('' for none)
p1 and p3 accuracy: share of tokens whose key letter equals the true letter. p2 accuracy: t618's P.score acc_all, which needs the research
modules; run it from voynich-research as t989_capture.py is (REPO BIBLES SCRIPTS DL as extra arguments after the problems)."""
import json, os, statistics, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from t989_bench import CASES, body

NOISE = {"p1": "0.001", "p2": "0.001", "p3": "0.001"}


def solve(binary, data, noise, flags):
    env = {**os.environ, "VOYNICH_INIT_NOISE": noise}
    if flags: env["VOYNICH_APPROX"] = flags
    else: env.pop("VOYNICH_APPROX", None)
    t = time.time()
    out = subprocess.run(["nice", "-n", "10", binary], input=data, stdout=subprocess.PIPE, env=env, check=True).stdout.decode()
    return out.split("\n"), time.time() - t


def token_acc(truth, lines):
    K = [int(x) for x in lines[1].split()]
    al = truth["al"]
    hit = tot = 0
    for t, w in zip(truth["seq"], truth["truth"]):
        if t >= 0: tot += 1; hit += al[K[t]] == w
    return hit / tot


def main():
    binary, bench, out, seeds, flags = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
    probs = [a for a in sys.argv[6:] if a in ("p1", "p2", "p3")] or ["p1", "p2", "p3"]
    extra = [a for a in sys.argv[6:] if a not in ("p1", "p2", "p3")]
    out.mkdir(parents=True, exist_ok=True); rows = []
    for prob in probs:
        truth = json.loads((bench / f"{prob}.truth.json").read_text())
        score_p2 = None
        if prob == "p2": score_p2 = p2_scorer(bench, truth, extra)
        for s in range(seeds):
            lines, secs = solve(binary, body(bench, prob, s), NOISE[prob], flags)
            acc = score_p2(lines) if prob == "p2" else token_acc(truth, lines)
            rows.append(dict(prob=prob, seed=s, flags=flags, score=float(lines[0]), acc=acc, secs=secs))
            print(rows[-1], flush=True)
    (out / f"phase2_{flags.replace(',', '_') or 'none'}.json").write_text(json.dumps(rows))
    for prob in probs:
        r = [x for x in rows if x["prob"] == prob]
        print(f"{prob} flags={flags or 'none'}: median score {statistics.median(x['score'] for x in r):.4f}, median acc {statistics.median(x['acc'] for x in r):.4f}, n {len(r)}")


def p2_scorer(bench, truth, extra):
    repo, bib, scripts, dl = (Path(a).resolve() for a in extra[:4])
    sys.path.insert(0, str(scripts)); os.environ["VOYNICH_ANNEAL"] = "/nonexistent"; os.environ["VOYNICH_ORDER"] = "5"
    import random
    import t347_design_sweep as S, t420_naibbe_oracle as O, t423_halves_solve as H, t618_solve as Q
    H.ARGS = (repo, bib, dl); O.ARGS = H.ARGS; S.ARGS = H.ARGS; S.mx.setup(str(repo), str(dl))
    tw, tr, gwords, words, flags, seq, tid = Q.prepare("t580", "L", 0)
    lm = O.lm_from(Q.bible_letters(bib, "Latin", "tail"))
    of, cands = Q.lattice(gwords, words, seq, tid, True)

    def score(lines):
        K = [int(x) for x in lines[1].split()]
        choice = [int(x) for x in lines[3].split()] or [0] * len(cands)
        end, ids = Q.final(of, cands, choice, seq, words)
        key = {u: K[i] for u, i in tid.items()}
        return Q.P.score(end, tw, tr, key, ids, lm)["acc_all"]
    return score


if __name__ == "__main__": main()
