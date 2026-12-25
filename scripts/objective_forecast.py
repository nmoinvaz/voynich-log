"""Gate dry run for a length-fair solver objective (exploratory). T844's frozen search (solver_t844, temper 8 10000 1.5,
128 restarts x 500,000 sweeps, order 5) is rerun on a cipher and its found state and truth-pinned state are kept; the
score phase rates every kept state under the current objective and candidate ones. Truth is used only to pin the
truth-pinned state and to report accuracy.

The current objective (t618_check.objective) is LM - sum_c m_c ln(m_c / (M q_c)) + sum_id n_id ln(n_id / M): the letter
model's log-probability, less the letter-share penalty, plus the unit stream's unigram log-likelihood. Each emitted unit
costs about ln(unit types) in the last term and a letter's log-probability in the first, so a state that leaves more
cipher words whole, emitting fewer letters, gains whatever it reads.

Usage (VOYNICH_ANNEAL=<solver_t844 binary>, VOYNICH_ORDER=5, VOYNICH_INIT_NOISE=0.001):
  objective_forecast.py REPO BIBLES WORK DL OUTDIR state TEXT SEED found|pinned
  objective_forecast.py REPO BIBLES WORK DL OUTDIR score"""
import collections, json, math, os, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx  # noqa: E402
import t844_run as R  # noqa: E402

S, P, O, H, L, C = R.S, R.P, R.O, R.H, R.L, R.C
TEMPER = (8, 10000, 1.5)
MOVES, RESTARTS = int(os.environ.get("OBJF_MOVES", 500_000)), int(os.environ.get("OBJF_RESTARTS", 128))  # smoke runs only


def setup(argv):
    repo, bib, dl = (Path(argv[i]).resolve() for i in (0, 1, 3))
    H.ARGS = O.ARGS = (repo, bib, dl)
    mx.setup(str(repo), str(dl))
    S.MOVES, S.RESTARTS = MOVES, RESTARTS
    return Path(argv[4]).resolve()


def state(od, text, seed, kind):
    repo, bib, dl = H.ARGS
    tw, truth, gwords, words, seq, tid = R.prepare(text, seed)
    lm = O.lm_from(R.bible_letters(bib, "Latin", "tail"))
    of, cands = L.lattice(gwords, words, seq, tid, True)
    fixed = None
    if kind == "pinned":
        votes, it = collections.defaultdict(collections.Counter), iter(truth)
        for w in tw:
            ys = [next(it).translate(O.NORM) for _ in w]
            if len(w) != 2:
                w, ys = [("", "".join(u[1] for u in w))], ys[:1] if len(w) == 1 else []
            for role, u, y in zip("PS" if len(w) == 2 else "W", w, ys):
                votes[role, u[1]][y] += 1
        ix = {}
        for i, c in enumerate(lm.al):
            ix.setdefault(c.translate(O.NORM), i)
        fixed = {i: ix[votes[u].most_common(1)[0][0]] for u, i in tid.items() if u in votes}
    L.Tap.tail, L.Tap.seen = R.with_tail(of, cands, None, TEMPER), []
    S.subprocess = L.Tap
    S.solve(seq, [-1] * len(seq), lm, random.Random(f"587-{text}-mdl-{seed}"), False, None, fixed)
    lines = L.Tap.seen[0][1].split("\n")
    K = [int(x) for x in lines[1].split()]
    choice = [int(x) for x in lines[3].split()] or [0] * len(cands)
    end, ids = L.final(of, cands, choice, seq, words)
    got = P.score(end, tw, truth, {u: K[i] for u, i in tid.items()}, ids, lm)
    row = dict(text=text, seed=seed, kind=kind, K=K, choice=choice, acc=got["acc_all"], split_match=got["split_all"],
               objective=C.objective(of, cands, choice, seq, words, K, lm), per_letter=float(lines[0]))
    os.unlink(lm.lpf)
    (od / f"{text}_{seed}_{kind}.json").write_text(json.dumps(row) + "\n")
    print(text, seed, kind, f"acc {row['acc']:.3f} objective {row['objective']:,.2f}", flush=True)


def terms(text, seed, K, choice):
    """The current objective's three terms and the candidate ones, for one state."""
    repo, bib, dl = H.ARGS
    tw, truth, gwords, words, seq, tid = R.prepare(text, seed)
    lm = O.lm_from(R.bible_letters(bib, "Latin", "tail"))
    of, cands = L.lattice(gwords, words, seq, tid, True)
    end, ids = L.final(of, cands, choice, seq, words)
    k = lm.order
    win = [i for i in range(k - 1, len(ids)) if all(t >= 0 for t in ids[i - k + 1:i + 1])]
    lmt = L.recompute(ids, K, lm) * len(win)
    q = [max(lm.freq[c], 1e-6) for c in range(len(lm.al))]
    null = sum(math.log(q[K[ids[i]]]) for i in win)
    n = collections.Counter(t for t in ids if t >= 0)
    m = collections.Counter()
    for t, c in n.items():
        m[K[t]] += c
    M = sum(n.values())
    share = sum(v * math.log(v / (M * q[c])) for c, v in m.items())
    unit = sum(v * math.log(v / M) for v in n.values())
    channel = sum(v * math.log(v / m[K[t]]) for t, v in n.items())
    if hasattr(lm, "lpf"):
        os.unlink(lm.lpf)
    return dict(units=M, windows=len(win), lm=lmt, null=null, share=share, unit=unit, channel=channel,
                current=lmt - share + unit, llr=lmt - null - share + unit, chan=lmt - share + channel,
                both=lmt - null - share + channel, per_letter=lmt / len(win))


CANDS = ("current", "llr", "chan", "both", "per_letter")


def score(od):
    rows = [json.loads(p.read_text()) for p in sorted(od.glob("*_*_*.json"))]
    out = []
    for r in rows:
        t = terms(r["text"], r["seed"], r["K"], r["choice"])
        assert abs(t["current"] - r["objective"]) < 1e-6 * abs(r["objective"]), (r["objective"], t["current"])
        out.append(dict(text=r["text"], seed=r["seed"], kind=r["kind"], acc=r["acc"], **t))
    (od / "terms.jsonl").write_text("".join(json.dumps(x) + "\n" for x in out))
    by = {(x["text"], x["seed"], x["kind"]): x for x in out}
    print("| cell | state | acc | units | " + " | ".join(CANDS) + " |")
    print("|---|---|---:|---:|" + "---:|" * len(CANDS))
    for (text, seed, kind), x in sorted(by.items()):
        print(f"| {text} {seed} | {kind} | {x['acc']:.3f} | {x['units']:,} | " +
              " | ".join(f"{x[c]:,.4f}" if c == "per_letter" else f"{x[c]:,.0f}" for c in CANDS) + " |")
    print("\n| objective | truth-pinned minus found, per cell | pinned wins |")
    print("|---|---|---:|")
    cells = sorted({(t, s) for t, s, _ in by if (t, s, "found") in by and (t, s, "pinned") in by})
    for c in CANDS:
        gaps = [by[t, s, "pinned"][c] - by[t, s, "found"][c] for t, s in cells]
        fmt = (lambda g: f"{g:+.4f}") if c == "per_letter" else (lambda g: f"{g:+,.0f}")
        print(f"| {c} | " + ", ".join(fmt(g) for g in gaps) + f" | {sum(g > 0 for g in gaps)} of {len(gaps)} |")


if __name__ == "__main__":
    a = sys.argv[1:]
    od = setup(a)
    od.mkdir(parents=True, exist_ok=True)
    if a[5] == "state":
        state(od, a[6], int(a[7]), a[8])
    else:
        score(od)
