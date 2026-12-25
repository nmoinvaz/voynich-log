"""T1809 controls and checks. Plan: results/t1809/plan.md. Prints numbers only, no cipher or manuscript text.

Usage: t1809_checks.py control|check1|check2|check3|check4|unreadable REPO DL SOLVER SCRATCH OUTDIR"""
import collections, csv, hashlib, json, os, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1809_decode as D  # noqa: E402
import t1806_bench as B  # noqa: E402

RES = HERE.parent / "results"
UNITS = {"t580": RES / "t587/t580_B_units.jsonl", "t535": RES / "t587/t535_B_units.jsonl",
         "pliny": RES / "t814/units/t580_pliny_B.jsonl"}
phase, REPO, DL, SOLVER, WORK, OUT = sys.argv[1], *(Path(x).resolve() for x in sys.argv[2:7])
BIB = DL / "bible"


def emit(name, **row):
    with open(OUT / f"{name}.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)


def records(name):
    """A target's true units, cut as T1806 cuts them, written where t1806_score.py reads truth."""
    lines = B.cut([json.loads(x) for x in UNITS[name].read_text().splitlines()])
    path = WORK / "data/sealed" / f"{name}.units.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(B.dump(lines))
    return lines, path


def score(data, target, guess):
    run = subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1806_score.py"), str(data), target, str(guess)],
                         capture_output=True, text=True, check=True)
    got = json.loads(run.stdout)
    return got["acc"], got["split"]


def shifted(lines, path):
    """The guess with each line's letters rotated by one unit."""
    out = []
    for ln in lines:
        flat = [u for w in ln for u in w]
        ys = [y for _, y in flat]
        ys = ys[1:] + ys[:1]
        out.append([[[g, y] for (g, _), y in zip(flat, ys)]])
    D.write_guess(path, out)
    return path


def control():
    rows = ["locus\ttype\tsection\tlanguage\tword\tconsensus\tflag\tZL\tIT\tGC\tmask\tspace\tsupport\tinner"]
    row = lambda locus, section, word, space: "\t".join([locus, "P0", section, "B", "1", word] + [""] * 5 + [space, "", ""])
    for x in (("p.1", "toy", "abch", "all"), ("p.1", "toy", "de", "some"), ("p.1", "toy", "sho", "doubtful"),
              ("p.1", "toy", "cthy", "all"), ("p.1", "toy", "k?l", "all"), ("p.1", "toy", "", "all"),
              ("p.1", "toy", "m", "end"), ("p.2", "other", "zz", "end"), ("p.3", "toy", "no", "some"),
              ("p.3", "toy", "pq", "end")):
        rows.append(row(*x))
    path = WORK / "toy.tsv"
    path.write_text("\n".join(rows) + "\n")
    want = [[("a", "b", "ch"), ("d", "e", "sh", "o", "cth", "y"), ("k", "?", "l"), ("m",)], [("n", "o", "p", "q")]]
    keys = ("words", "space_all", "space_some", "space_doubtful", "space_end", "empty_words", "dropped_empty",
            "unreadable", "loci", "joined_words")
    loci, lines, count = D.voynich_lines(path, "toy", "B")
    got = [count[k] for k in keys]
    expect = [9, 4, 2, 1, 2, 1, 1, 1, 2, 5]
    emit("control", control="positive: toy consensus", loci=loci == ["p.1", "p.3"], words_equal=lines == want, counts=got,
         passed=loci == ["p.1", "p.3"] and lines == want and got == expect)
    loose = D.voynich_lines(path, "toy", "B", cut=("all", "some", "doubtful"))[1]
    emit("control", control="negative: toy cut at some and doubtful too", words_equal=loose == want, passed=loose != want)
    truth = [[[["ok", "a"]], [["ch", "b"], ["y", "c"]]], [[["d", "d"], ["aiin", "e"]]]]
    data = WORK / "toydata"
    (data / "sealed").mkdir(parents=True, exist_ok=True)
    (data / "sealed/toy.units.jsonl").write_text("".join(json.dumps([[["W", g, y] for g, y in w] for w in ln]) + "\n" for ln in truth))
    D.write_guess(WORK / "toy.guess.jsonl", truth)
    acc, split = score(data, "toy", WORK / "toy.guess.jsonl")
    emit("control", control="positive: toy truth as guess", acc=acc, split=split, passed=acc == 1.0 and split == 1.0)
    acc, split = score(data, "toy", shifted(truth, WORK / "toy.shift.jsonl"))
    emit("control", control="negative: toy letters rotated", acc=acc, split=split, passed=acc < 1.0)


def check1():
    lines, truth_path = records("t580")
    cipher = WORK / "bench/t1806_bench/cipher"
    cipher.mkdir(parents=True, exist_ok=True)
    (cipher / "t580.txt").write_text("".join(" ".join("".join(u[1] for u in w) for w in ln) + "\n" for ln in lines))
    a = D.parser().parse_args(["bench", "t580", "--repo", str(REPO), "--bibles", str(BIB), "--dl", str(DL),
                               "--solver", str(SOLVER), "--restarts", "4", "--moves", "1000000", "--temper", "none",
                               "--splits", str(truth_path), "--out", str(WORK / "c1")])
    D.mx.setup(str(REPO), str(DL))
    D.configure(SOLVER, a.order, a.restarts, a.moves)
    lm = D.letter_model(a.lm, a.order, BIB, DL)
    clines = D.bench_lines(WORK / "bench", "t580")
    words = [w for ln in clines for w in ln]
    got = D.solve(words, "t580", lm, a, D.split_units(truth_path, words))
    guess = WORK / "c1/t580.guess.jsonl"
    D.write_guess(guess, D.relines(got["reading"], clines))
    tw = [tuple((u[0], u[1]) for u in w) for ln in lines for w in ln]
    letters = [u[2] for ln in lines for w in ln for u in w]
    own = D.P.score(got["end"], tw, letters, got["key"], got["ids"], lm)
    acc, split = score(WORK / "data", "t580", guess)
    diff = abs(acc - own["acc_all"])
    emit("check1", acc_scorer=acc, acc_solver=own["acc_all"], difference=diff, split_scorer=split, split_solver=own["split_all"],
         reported=got["reported"], units=got["units"], unit_types=got["types"], passed=diff <= 1e-9 and split == 1.0)
    acc2, _ = score(WORK / "data", "t580", shifted(D.relines(got["reading"], clines), WORK / "c1/t580.shift.jsonl"))
    emit("check1", control="negative: letters rotated", acc=acc2, difference=abs(acc2 - own["acc_all"]),
         passed=abs(acc2 - own["acc_all"]) > .01)


def check2():
    stored = {r["file"]: r["sha256"] for r in csv.DictReader(open(RES / "t1806/hashes.csv"))}
    for name in ("t535", "pliny"):
        lines, truth_path = records(name)
        same = hashlib.sha256(truth_path.read_bytes()).hexdigest() == stored[f"sealed/{name}.units.jsonl"]
        flat = [u for ln in lines for w in ln for u in w]
        for target in (name, name + "_noisy"):
            cipher = D.bench_lines(DL, target)
            units, ys, at = [], [u[2] for u in flat], 0
            text = ["".join("".join(w) for w in ln) for ln in cipher]
            assert text == ["".join(u[1] for w in ln for u in w) for ln in lines], "cipher and records differ"
            true = [[[[u[1], u[2]] for u in w] for w in ln] for ln in lines]
            guess = WORK / "c2" / f"{target}.guess.jsonl"
            D.write_guess(guess, true)
            acc, split = score(WORK / "data", target, guess)
            rolled = iter(ys[1:] + ys[:1])
            D.write_guess(WORK / "c2" / f"{target}.shift.jsonl", [[[[g, next(rolled)] for g, _ in w] for w in ln] for ln in true])
            bad, _ = score(WORK / "data", target, WORK / "c2" / f"{target}.shift.jsonl")
            emit("check2", target=target, truth_sha_matches_sealed=same, acc=acc, split=split, shifted_acc=bad,
                 passed=same and acc == 1.0 and split == 1.0 and bad < .2)


def check3():
    with open(RES / "t1802/counts.csv", newline="") as f:
        want = next(r for r in csv.DictReader(f) if (r["section"], r["language"]) == ("H", "B"))
    source = DL / "t1802_consensus/consensus.tsv"
    loci, lines, count = D.voynich_lines(source, "H", "B")
    words = [w for ln in lines for w in ln]
    start, ok, seq, tid, of, cands = D.stream(words, "voy-H-B", 0)
    pairs = {k: (count[k], int(want[k])) for k in ("words", "space_all", "space_some", "space_doubtful")}
    pairs["space_end"] = count["space_end"], int(want["space_line end" if "space_line end" in want else "space_end"])
    stream_words = len(of)
    expected_words = int(want["space_all"]) + pairs["space_end"][1] - count["dropped_empty"]
    with open(source, encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        glyphs = "".join(r["consensus"] for r in rows if (r["section"], r["language"]) == ("H", "B"))
    built = "".join(u[1] for w in of for u in cands[w][0][0])
    same = built == glyphs
    for k, (got, exp) in pairs.items():
        emit("check3", count=k, harness=got, t1802=exp, passed=got == exp)
    emit("check3", count="words in the stream", harness=stream_words, t1802=expected_words, passed=stream_words == expected_words)
    emit("check3", count="glyphs in order equal the consensus's", passed=same)
    emit("check3", count="reported, decides nothing", loci=count["loci"], units=len(seq), unit_types=len(tid),
         empty_words=count["empty_words"], dropped_empty=count["dropped_empty"], unreadable_words=count["unreadable"],
         unknown_slots=sum(x == D.UNKNOWN for x in seq), rare_slots=sum(x == -1 for x in seq))


def scratch_consensus():
    """A consensus file made from the first 300 lines of the t535 cipher, our own."""
    rows = ["locus\ttype\tsection\tlanguage\tword\tconsensus\tflag\tZL\tIT\tGC\tmask\tspace\tsupport\tinner"]
    for i, ln in enumerate(D.bench_lines(DL, "t535")[:300]):
        for j, w in enumerate(ln):
            space = "end" if j == len(ln) - 1 else ("all", "all", "some", "all", "doubtful")[j % 5]
            rows.append("\t".join([f"x.{i}", "P0", "toy", "B", str(j + 1), "".join(w)] + [""] * 5 + [space, "", ""]))
    path = WORK / "c4/scratch.tsv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(rows) + "\n")
    return path


def check4():
    scratch = scratch_consensus()
    cases = {"a": ["bench", "t535"],
             "b": ["bench", "pliny_noisy", "--lm", "domain-folded", "--objective", "both"],
             "c": ["voynich", "--section", "toy", "--language", "B", "--consensus", str(scratch)]}
    common = ["--repo", str(REPO), "--bibles", str(BIB), "--dl", str(DL), "--solver", str(SOLVER), "--restarts", "4",
              "--moves", "20000"]

    def run(case, tag, hashseed, seed=0):
        out = WORK / "c4" / f"{case}-{tag}"
        cmd = [sys.executable, "-B", "-s", str(HERE / "t1809_decode.py"), *cases[case], *common, "--seed", str(seed), "--out", str(out)]
        subprocess.run(cmd, check=True, capture_output=True, env={**os.environ, "PYTHONHASHSEED": str(hashseed)})
        files = sorted(out.iterdir())
        assert len(files) == 2, "a run writes a reading and its meta"
        kind = lambda p: "meta" if p.name.endswith(".meta.json") else "output"
        return {kind(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}

    first = {c: run(c, "first", 0) for c in cases}
    again = [("a", k) for k in range(5)] + [("b", 0), ("c", 0)]
    for case, k in again:
        got = run(case, f"again{k}", k)
        emit("check4", case=case, hashseed=k, output=got["output"], meta=got["meta"], passed=got == first[case])
    other = run("a", "seed1", 0, seed=1)
    emit("check4", control="negative: seed 1", case="a", output=other["output"], passed=other["output"] != first["a"]["output"])


def unreadable():
    """Added after the plan: the Voynich path solves a stream holding unreadable words, on our own cipher."""
    lines = D.bench_lines(DL, "t535")[:300]
    rows = ["locus\ttype\tsection\tlanguage\tword\tconsensus\tflag\tZL\tIT\tGC\tmask\tspace\tsupport\tinner"]
    for i, ln in enumerate(lines):
        for j, w in enumerate(ln):
            word = "".join(w) + ("?" if (i + j) % 50 == 0 else "")
            rows.append("\t".join([f"x.{i}", "P0", "toy", "B", str(j + 1), word] + [""] * 5 + ["end" if j == len(ln) - 1 else "all", "", ""]))
    path = WORK / "u/scratch.tsv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(rows) + "\n")
    got = D.main(["voynich", "--section", "toy", "--language", "B", "--consensus", str(path), "--repo", str(REPO), "--bibles", str(BIB),
                  "--dl", str(DL), "--solver", str(SOLVER), "--restarts", "4", "--moves", "20000", "--order", "3",
                  "--objective", "llr", "--out", str(WORK / "u/out")])
    words = [w for ln in D.voynich_lines(path, "toy", "B")[1] for w in ln]
    marked = [r for w, r in zip(words, got["reading"]) if "?" in w]
    blank = all(y == "" for r in marked for _, y in r)
    emit("unreadable", unreadable_words=len(marked), words=len(words), all_blank=blank, passed=bool(marked) and blank)


WORK.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
(OUT / f"{phase}.jsonl").unlink(missing_ok=True)
dict(control=control, check1=check1, check2=check2, check3=check3, check4=check4, unreadable=unreadable)[phase]()
rows = [json.loads(x) for x in (OUT / f"{phase}.jsonl").read_text().splitlines()]
sys.exit(0 if all(r.get("passed", True) for r in rows) else 3)
