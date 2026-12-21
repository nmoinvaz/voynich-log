"""T420: can the T347 solver read the Naibbe cipher when it is handed the true cipher units?
Scribe's process tested (Naibbe): each plaintext letter is written as a word (unigram table) or as half of a word (prefix or
suffix table), the table picked by chance among six, so one letter has up to 18 spellings. T351 learned its chunks by pair
merges and could not read Naibbe at 100-1600 merges (T415, T417). This splits each Naibbe word into its true table units (parse
chosen to match the known plaintext) and solves the units as letters, to tell a segmentation failure from a solver failure.
Arms, 5 seeds each, first 23,000 Naibbe words:
- homophonic (positive control): the same plaintext letters, each written as one of k random homophones, k = the number of
  Naibbe units for that letter, grouped into words as the units are; Bible LM. (A one-symbol-per-letter control was dropped
  after a smoke run: the solver's one-type-at-a-time moves cannot swap letters, so it scored .16 on a plain substitution while
  the same smoke gave oracle-bible .88 with one seed; this run confirms rather than tests blind.)
- oracle-bible: true units (role and glyph string) as symbols; letter trigram model from the Latin Bible (as in T351).
- oracle-indomain: true units; trigram model from the plaintext letters after those the 23,000 words encode (held out).
Accuracy: share of solved tokens whose letter matches the plaintext, with j=i and v=u. Gain: real minus words shuffled in page.
Rule: control passes if homophonic's median accuracy >= .80. Then: "reads given the units" if
oracle-bible's median >= .60; "blind even given the units" if oracle-indomain's median < .30 and oracle-bible's < .60; else
undecided (report both). If the control fails, report control-failed and do not score the oracle arms.
Usage: t420_naibbe_oracle.py REPO BIBLES WORK DL OUTDIR WORKERS [run|report] [MOVES [RESTARTS]]"""
import collections, csv, json, os, random, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t351_chunk_solve as C  # noqa: E402

S, LM, bible_letters = C.S, C.LM, C.bible_letters
ARMS, SEEDS, NWORDS, PER, CONTROL_BAR, READ_BAR, BLIND_BAR = ("homophonic", "oracle-bible", "oracle-indomain"), 5, 23000, 250, .80, .60, .30
ARGS = None
NORM = str.maketrans("jv", "iu")


def parse(repo):
    """Pages of words as unit tuples, the true letter per unit token, held-out plaintext, and parse counts."""
    R = Path(repo) / "voynich_20261028/controls"
    T = collections.defaultdict(lambda: collections.defaultdict(set))
    for r in csv.DictReader(open(R / "references/naibbe_tables.csv", encoding="utf-8-sig")):
        role, _, let = r["code"].split("_"); T[role[0].upper()][r["glyphs"]].add(let)
    plain = "".join((R / "generated/normalized_plaintext.txt").read_text().split())
    words = [w for l in open(R / "generated/naibbe_ciphertext.txt") if not l.startswith("#") for w in l.split() if w.isalpha()][:NWORDS]
    out, truth, i, nparse = [], [], 0, collections.Counter()
    for w in words:
        c = ([(("U", w),)] if w in T["U"] else []) + [(("P", w[:k]), ("S", w[k:])) for k in range(1, len(w)) if w[:k] in T["P"] and w[k:] in T["S"]]
        ok = [p for p in c if i + len(p) <= len(plain) and all(plain[i + j] in T[r][s] for j, (r, s) in enumerate(p))]
        nparse[len(c)] += 1
        if not ok: raise SystemExit(f"no parse matches the plaintext at word {w!r}, letter {i}")
        out.append(ok[0]); truth += plain[i:i + len(ok[0])]; i += len(ok[0])
    pages = [out[k:k + PER] for k in range(0, len(out), PER)]
    return pages, truth, plain[i:], dict(nparse)


def lm_from(text):
    o = S.ORDER
    while o > 3 and len(set(text)) ** o > 3e7: o -= 1  # cap the table near 240 MB for large alphabets
    lm = S.NLM(text, o) if o > 3 else LM(text); pc = collections.Counter(zip(text, text[1:])); lm.pf = [pc[(x, y)] for x in lm.al for y in lm.al]
    return lm


def job(spec):
    arm, seed = spec; repo, bib, dl = ARGS; mx.setup(str(repo), str(dl)); rnd = random.Random(f"420-{arm}-{seed}")
    pages, truth, held, _ = parse(repo)
    lm = lm_from(held if arm == "oracle-indomain" else bible_letters(bib, "Latin", "tail"))
    if arm == "homophonic":
        k = collections.Counter(); seen = set()
        for u, y in zip((u for pg in pages for w in pg for u in w), truth):
            if u not in seen: seen.add(u); k[y] += 1
        it = iter(truth); pages = [[tuple(("H", y, rnd.randrange(k[y])) for y in (next(it) for _ in w)) for w in pg] for pg in pages]
    out = {}
    for order, pg in (("real", pages), ("shuffled", C.shuffle_words(pages, rnd))):
        seq, nt = C.stream(pg); s, K, _ = S.solve(seq, [-1] * len(seq), lm, rnd, False)
        L = [K[t] if t >= 0 else -1 for t in seq]
        out[order] = dict(score=s, types=nt, known=sum(t >= 0 for t in seq) / len(seq), text="".join(lm.al[x] if x >= 0 else "." for x in L[:400]))
        if order == "real":
            hit = sum(1 for x, y in zip(L, truth) if x >= 0 and lm.al[x].translate(NORM) == y.translate(NORM))
            out["acc"] = hit / max(sum(x >= 0 for x in L), 1)
    if hasattr(lm, "lpf"): os.unlink(lm.lpf)
    return dict(arm=arm, seed=seed, gain=out["real"]["score"] - out["shuffled"]["score"], **out)


def init(args, moves, restarts):
    global ARGS
    ARGS = args; C.init(args, moves, restarts)


def run(workers, path):
    done = {(r["arm"], r["seed"]) for r in S.load(path)} if path.exists() else set()
    todo = [(a, k) for a in ARMS for k in range(SEEDS) if (a, k) not in done]
    with ProcessPoolExecutor(workers, initializer=init, initargs=(ARGS, S.MOVES, S.RESTARTS)) as ex, open(path, "a") as f:
        for r in ex.map(job, todo):
            f.write(json.dumps(r, ensure_ascii=False) + "\n"); f.flush()
            print(f"{r['arm']} seed {r['seed']}: acc {r['acc']:.3f} gain {r['gain']:+.4f}", file=sys.stderr, flush=True)


def report(od, repo):
    rs = S.load(od / "t420.jsonl"); by = collections.defaultdict(list)
    for r in rs: by[r["arm"]].append(r)
    med = {a: statistics.median(r["acc"] for r in by[a]) for a in ARMS if by[a]}
    pages, truth, held, nparse = parse(repo)
    md = ["## T420: the solver on Naibbe with the true cipher units\n",
          f"First {NWORDS:,} Naibbe words, parsed into table units matching the plaintext: {len(truth):,} letters; {len(held):,} later "
          f"plaintext letters held out for the in-domain model. Candidate parses per word: {nparse}. Solver: T347 (Rust), "
          f"{S.RESTARTS} restarts x {S.MOVES:,} moves, units seen {S.MINCOUNT}+ times.\n",
          "| Arm | Seeds | Accuracy, median (min-max) | Gain, median | Unit types | Text (seed 0) |", "|---|---:|---|---:|---:|---|"]
    for a in ARMS:
        if not by[a]: continue
        acc = [r["acc"] for r in by[a]]; r0 = min(by[a], key=lambda r: r["seed"])
        md.append(f"| {a} | {len(acc)} | {med[a]:.3f} ({min(acc):.3f}-{max(acc):.3f}) | {statistics.median(r['gain'] for r in by[a]):+.4f} | "
                  f"{r0['real']['types']} | `{r0['real']['text'][:60]}` |")
    if len(med) < len(ARMS): verdict = "incomplete"
    elif med["homophonic"] < CONTROL_BAR: verdict = f"control-failed (homophonic {med['homophonic']:.3f} < {CONTROL_BAR})"
    elif med["oracle-bible"] >= READ_BAR: verdict = "reads given the units: T351's blindness to Naibbe is a segmentation failure"
    elif med["oracle-indomain"] < BLIND_BAR: verdict = "blind even given the units: this solver cannot test the Naibbe family"
    else: verdict = "undecided"
    md.append(f"\nRule: control passes at homophonic >= {CONTROL_BAR}; reads if oracle-bible >= {READ_BAR}; blind if oracle-indomain < "
              f"{BLIND_BAR} and oracle-bible < {READ_BAR}; else undecided. Verdict: {verdict}\n")
    (od / "t420.md").write_text("\n".join(md)); print("\n".join(md))


if __name__ == "__main__":
    repo, bib, dl, od, workers, phase = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
    S.MOVES = int(sys.argv[8]) if len(sys.argv) > 8 else S.MOVES
    S.RESTARTS = int(sys.argv[9]) if len(sys.argv) > 9 else 8
    ARGS = (repo, bib, dl); od.mkdir(parents=True, exist_ok=True); mx.setup(str(repo), str(dl))
    if phase == "run": run(workers, od / "t420.jsonl")
    report(od, repo)
