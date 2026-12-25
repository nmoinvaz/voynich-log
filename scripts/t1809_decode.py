"""T1809: run solver_obj on a T1806 benchmark target or on consensus text. Interfaces: results/t1809/plan.md.

Usage (from the worktree root; DL is ~/Source/voynich-log/dl):
  t1809_decode.py bench TARGET --repo REPO --bibles BIBLES --dl DL --solver BIN --out DIR [options]
  t1809_decode.py voynich --section S --language A|B --repo REPO --bibles BIBLES --dl DL --solver BIN [options]
Nothing printed holds cipher or manuscript text."""
import argparse, collections, csv, hashlib, json, os, random, re, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
argv, sys.argv = sys.argv, sys.argv[:1] + ["."] * 8  # modules t420 imports read paths from argv on import
import t1800_run as T  # noqa: E402
import t1808_lm as M  # noqa: E402
sys.argv = argv

R, S, P, O, H, L, mx = T.R, T.S, T.P, T.O, T.H, T.L, T.R.mx
GLYPH = re.compile(r"cth|ckh|cph|cfh|ch|sh|[a-z]")  # T1806's cipher glyphs
UNITS = re.compile(r"@\d{3};|cth|ckh|cph|cfh|ch|sh|.")  # T1802's consensus glyphs
NWORDS, UNKNOWN = 23000, -2
LMS = ("bible", "domain-folded", "domain-literal")


# loaders

def bench_lines(dl, target):
    """Cipher lines, each a list of words, each a tuple of glyphs."""
    out = []
    for ln in (Path(dl) / "t1806_bench/cipher" / f"{target}.txt").read_text().splitlines():
        words = [tuple(GLYPH.findall(w)) for w in ln.split(" ")]
        assert " ".join("".join(w) for w in words) == ln, "a cipher word holds something other than glyphs"
        out.append(words)
    return out


def readable(glyphs):
    return all(GLYPH.fullmatch(g) for g in glyphs)


def voynich_lines(path, section, language, cut=("all", "end")):
    """(locus ids, lines of glyph words, counts) of one section and Currier language; words are cut at the spaces named."""
    loci, lines, count, open_word = [], [], collections.Counter(), []
    with open(path, encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            if (r["section"], r["language"]) != (section, language): continue
            if not loci or loci[-1] != r["locus"]:
                assert not open_word, "a locus did not end with an 'end' space"
                loci.append(r["locus"]); lines.append([])
            glyphs = UNITS.findall(r["consensus"])
            count["words"] += 1
            count["space_" + r["space"]] += 1
            count["empty_words"] += not glyphs
            count["glyphs"] += len(glyphs)
            open_word += glyphs
            if r["space"] not in cut and r["space"] != "end": continue
            if open_word:
                lines[-1].append(tuple(open_word))
                count["unreadable"] += not readable(open_word)
            else:
                count["dropped_empty"] += 1
            open_word = []
    assert loci and not open_word, "no rows, or the last locus did not end"
    count["loci"], count["joined_words"] = len(loci), sum(map(len, lines))
    return loci, lines, count


def split_units(path, words):
    """The true splits of a unit record file, as unit tuples (role, glyph string), checked against the cipher words."""
    recs = [w for x in Path(path).read_text().splitlines() for w in json.loads(x)][:NWORDS]
    out = [tuple((u[0], u[1]) for u in w) for w in recs]
    assert [("".join(u[1] for u in w)) for w in out] == ["".join(g) for g in words], "splits file is not of this cipher"
    return out


# the stream and the solve

def stream(words, text, seed, splits=None):
    """Glyph words to the solver's stream and split lattice. splits pins one unit tuple per word."""
    ok = [readable(w) for w in words]
    if splits:
        start, keys = splits, splits
    else:
        gwords = [w for w, o in zip(words, ok) if o]
        main = H.seg_mdl(collections.Counter(gwords), random.Random(f"587-{text}-seg-mdl-{seed}"))
        start = [main[w] if o else (("W", "".join(w)),) for w, o in zip(words, ok)]
        keys = words
    fit = [u for u, o in zip(start, ok) if o]
    seq_fit, tid = P.fit_stream("", fit, [True] * len(fit))
    it, seq = iter(seq_fit), []
    for u, o in zip(start, ok):
        seq += [next(it) for _ in u] if o else [UNKNOWN] * len(u)
    of, cands = L.lattice(keys, start, seq, tid, splits is None)
    return start, ok, seq, tid, of, cands


def configure(solver, order, restarts, moves):
    assert not S.NOISE_SET, "unset VOYNICH_NOISE_SET"
    S.RUST, S.ORDER, S.RESTARTS, S.MOVES = str(solver), order, restarts, moves
    S.T0, S.T1, S.SRATE, S.GRATE = 2.0, .01, .0005, .5
    os.environ["VOYNICH_INIT_NOISE"] = "0.001"


def letter_model(name, order, bibles, dl):
    if name == "bible":
        text = T.R.bible_letters(Path(bibles), "Latin", "tail")
    else:
        text = M.domain_letters(str(dl), name == "domain-folded")
    lm = O.lm_from(text)
    lm.order = getattr(lm, "order", 3)
    return lm


def solve(words, text, lm, a, splits=None):
    """One solve. Returns the chosen split and letters of every word, and what the checks need."""
    start, ok, seq, tid, of, cands = stream(words, text, a.seed, splits)
    temper = None if a.temper == ["none"] else (int(a.temper[0]), int(a.temper[1]), float(a.temper[2]))
    tail = T.with_tail(of, cands, a.joint, temper, a.objective)
    try:
        got = T.run(S.RUST, T.body(text, a.seed, seq, lm, tail))
    finally:
        if hasattr(lm, "lpf"):
            os.unlink(lm.lpf)
            del lm.lpf
    per, K, choice = T.parse(got["out"], len(cands))
    end, ids = L.final(of, cands, choice, seq, start)
    key = {u: K[i] for u, i in tid.items()}
    letter = lambda i: lm.al[K[i]] if i >= 0 else ""
    it, reading = iter(ids), []
    for glyphs, units, o in zip(words, end, ok):
        got_ids = [next(it) for _ in units]
        if o:
            reading.append([[u[1], letter(i)] for u, i in zip(units, got_ids)])
        else:
            reading.append([[g, ""] for g in glyphs])
    assert ["".join(g for g, _ in w) for w in reading] == ["".join(w) for w in words]
    return dict(reading=reading, end=end, ids=ids, key=key, seq=seq, reported=got["reported"], per_letter=per,
                units=len(ids), types=len(tid))


# writers

def write_guess(path, lines):
    """T1806's format. lines: per cipher line, the words, each a list of [glyphs, letter]."""
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("".join(json.dumps([u for w in ln for u in w], separators=(",", ":")) + "\n" for ln in lines))


def relines(reading, lines):
    it = iter(reading)
    return [[next(it) for _ in ln] for ln in lines]


def write_readings(path, loci, lines):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text("".join(json.dumps(dict(locus=i, words=ln), separators=(",", ":")) + "\n" for i, ln in zip(loci, lines)))


def meta(a, got):
    keep = ("objective", "lm", "order", "restarts", "moves", "temper", "joint", "seed")
    return dict({k: getattr(a, k) for k in keep}, solver_sha256=hashlib.sha256(Path(a.solver).read_bytes()).hexdigest(),
                reported=got["reported"], per_letter=got["per_letter"], units=got["units"], unit_types=got["types"])


def parser():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("bench", "voynich"))
    ap.add_argument("target", nargs="?", help="bench: a cipher name, with or without _noisy")
    for k in ("--repo", "--bibles", "--dl"):
        ap.add_argument(k, required=True, type=Path)
    ap.add_argument("--solver", default=os.environ.get("VOYNICH_ANNEAL"), help="solver_obj binary (or VOYNICH_ANNEAL)")
    ap.add_argument("--objective", choices=T.NAMES, default="current")
    ap.add_argument("--lm", choices=LMS, default="bible")
    ap.add_argument("--order", type=int, default=5)
    ap.add_argument("--restarts", type=int, default=128)
    ap.add_argument("--moves", type=int, default=500_000)
    ap.add_argument("--temper", nargs="+", default=["8", "10000", "1.5"], help="R SWAP SPACING, or none")
    ap.add_argument("--joint", type=float)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--splits", type=Path, help="bench: pin the word splits of a unit record file (checks only)")
    ap.add_argument("--out", type=Path, help="bench: output folder; voynich: default DL/t1809_readings")
    ap.add_argument("--section", help="consensus section code, e.g. H herbal, B biological, S stars, P pharmaceutical")
    ap.add_argument("--language")
    ap.add_argument("--consensus", type=Path, help="voynich: default DL/t1802_consensus/consensus.tsv")
    return ap


def main(args=None):
    ap = parser()
    a = ap.parse_args(args)
    if not a.solver: ap.error("--solver or VOYNICH_ANNEAL is required")
    if a.mode == "bench" and not (a.target and a.out): ap.error("bench needs TARGET and --out")
    if a.mode == "voynich" and not (a.section and a.language): ap.error("voynich needs --section and --language")
    if a.mode == "voynich" and a.splits: ap.error("--splits is for bench")
    repo, bib, dl = (p.resolve() for p in (a.repo, a.bibles, a.dl))
    mx.setup(str(repo), str(dl))
    configure(Path(a.solver).resolve(), a.order, a.restarts, a.moves)
    lm = letter_model(a.lm, a.order, bib, dl)
    if a.mode == "bench":
        lines = bench_lines(dl, a.target)
        words = [w for ln in lines for w in ln]
        splits = split_units(a.splits, words) if a.splits else None
        got = solve(words, a.target.removesuffix("_noisy"), lm, a, splits)
        path = a.out / f"{a.target}.guess.jsonl"
        write_guess(path, relines(got["reading"], lines))
        (a.out / f"{a.target}.meta.json").write_text(json.dumps(meta(a, got)) + "\n")
    else:
        source = a.consensus or dl / "t1802_consensus/consensus.tsv"
        loci, lines, count = voynich_lines(source, a.section, a.language)
        got = solve([w for ln in lines for w in ln], f"voy-{a.section}-{a.language}", lm, a)
        name = f"{a.section.replace(' ', '-')}_{a.language}_{a.objective}_{a.lm}_s{a.seed}"
        out = a.out or dl / "t1809_readings"
        path = out / f"{name}.jsonl"
        write_readings(path, loci, relines(got["reading"], lines))
        (out / f"{name}.meta.json").write_text(json.dumps(dict(meta(a, got), counts=count)) + "\n")
    print(json.dumps(dict(written=path.name, reported=got["reported"], units=got["units"], unit_types=got["types"])))
    return got


if __name__ == "__main__":
    main()
