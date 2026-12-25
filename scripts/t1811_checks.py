"""T1811 controls and checks. Plan: results/t1811/plan.md. Prints numbers only, no cipher or manuscript text.

Usage: t1811_checks.py control|check1|check2|check3|check4 REPO DL GIBBS SCRATCH OUTDIR"""
import csv, hashlib, json, os, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1811_gibbs as J  # noqa: E402
import t1806_bench as B  # noqa: E402

D, G = J.D, J.G
RES = HERE.parent / "results"
TUNE = RES / "t587/t580_B_units.jsonl"
ROUND2 = RES / "t1801/round2"
phase, REPO, DL, GIBBS, WORK, OUT = sys.argv[1], *(Path(x).resolve() for x in sys.argv[2:7])
BIB = DL / "bible"
COMMON = ["--repo", str(REPO), "--bibles", str(BIB), "--dl", str(DL), "--gibbs", str(GIBBS)]


def emit(name, **row):
    with open(OUT / f"{name}.jsonl", "a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)


def scratch_target(name, lines):
    """A cipher and its truth under the scratch folder, laid out as t1806_score.py and the loader read them."""
    data = WORK / "data/t1806_bench"
    B.write_cipher(data, name, lines)
    return data, data / "sealed" / f"{name}.units.jsonl"


def tune_lines():
    return B.cut([json.loads(x) for x in TUNE.read_text().splitlines()])


def score(data, target, guess):
    got = subprocess.run([sys.executable, "-B", "-s", str(HERE / "t1806_score.py"), str(data), target, str(guess)],
                         capture_output=True, text=True, check=True)
    got = json.loads(got.stdout)
    return got["acc"], got["split"]


def rotated(guess, path):
    """The guess with its letters rotated by one unit."""
    lines = [json.loads(x) for x in guess.read_text().splitlines()]
    letters = [y for ln in lines for _, y in ln]
    it = iter(letters[1:] + letters[:1])
    path.write_text("".join(json.dumps([[g, next(it)] for g, _ in ln], separators=(",", ":")) + "\n" for ln in lines))
    return path


def pinned(name, lines, extra):
    """One pinned-splits run; returns the backend's result, its own accuracy and the scorer's on the written guess."""
    data, truth_path = scratch_target(name, lines)
    out = WORK / "out"
    a = J.parser().parse_args(["bench", name, *COMMON, "--splits", str(truth_path), "--out", str(out), *extra])
    D.mx.setup(str(REPO), str(DL))
    clines = D.bench_lines(WORK / "data", name)
    words = [w for ln in clines for w in ln]
    splits = D.split_units(truth_path, words)
    got = J.solve(words, J.train_text(a.lm, BIB, DL), a, splits)
    guess = out / f"{name}.guess.jsonl"
    D.write_guess(guess, D.relines(got["reading"], clines))
    truth = [u[2] for ln in lines for w in ln for u in w]
    own = G.scored(dict(got["prob"], tw=splits, truth=truth), got["got"])
    acc, split = score(data, name, guess)
    bad, _ = score(data, name, rotated(guess, out / f"{name}.rotated.jsonl"))
    return got, own, acc, split, bad


def control():
    """The tune plaintext's words under a one-to-one substitution of single glyphs."""
    plain = [[[u[2] for u in w] for w in ln] for ln in tune_lines()]
    letters = sorted({c for ln in plain for w in ln for y in w for c in y})
    glyphs = [g for g in "abdefgijklmnopqrstuvwxyz"]  # without c and h, so no two glyphs join into one
    assert len(letters) <= len(glyphs) and all(len(y) == 1 for ln in plain for w in ln for y in w)
    code = dict(zip(letters, glyphs))
    lines = [[[["W", code[c], c] for c in w] for w in ln] for ln in plain]
    got, own, acc, split, bad = pinned("sub", lines, [])
    emit("control", control="positive: one-to-one substitution", glyphs=len(letters), restarts=len(got["rows"]), kept=got["kept"],
         acc=acc, split=split, own_acc=own["acc"], restarts_at_kept_joint=sum(r["joint"] > got["kept"]["joint"] - 1 for r in got["rows"]),
         passed=acc >= .95 and split == 1.0)
    emit("control", control="negative: letters rotated", acc=bad, passed=bad < .2)


def check1():
    got, own, acc, split, bad = pinned("t580", tune_lines(), ["--seeds", "3"])
    diff = abs(acc - own["acc"])
    emit("check1", acc_scorer=acc, acc_own=own["acc"], difference=diff, split_scorer=split, split_own=own["split_match"],
         kept=got["kept"], joints=[r["joint"] for r in got["rows"]], passed=diff <= 1e-9 and split == 1.0 and own["split_match"] == 1.0)
    emit("check1", control="negative: letters rotated", acc=bad, difference=abs(bad - own["acc"]), passed=abs(bad - own["acc"]) > .01)


def check2():
    data, _ = scratch_target("t580", tune_lines())
    out = WORK / "out"
    args = ["bench", "t580", *COMMON, "--seeds", "5", "--restarts", "1", "--out", str(out)]
    a = J.parser().parse_args(args)
    D.mx.setup(str(REPO), str(DL))
    clines = D.bench_lines(WORK / "data", "t580")
    got = J.solve([w for ln in clines for w in ln], J.train_text(a.lm, BIB, DL), a)
    D.write_guess(out / "t580.guess.jsonl", D.relines(got["reading"], clines))
    (out / "t580.state.txt").write_text(got["got"]["report"])
    mine = (out / "t580.state.txt").read_bytes()
    stored = (ROUND2 / "states/blind_seed5.txt").read_bytes()
    acc, split = score(data, "t580", out / "t580.guess.jsonl")
    kept = json.loads((ROUND2 / "blind.json").read_text())["kept"]
    emit("check2", state_sha256=hashlib.sha256(mine).hexdigest(), stored_sha256=hashlib.sha256(stored).hexdigest(), bytes_equal=mine == stored,
         joint=got["got"]["joint"], acc_scorer=acc, acc_round2=kept["acc"], split_scorer=split, split_round2=kept["split_match"],
         passed=mine == stored and abs(acc - kept["acc"]) <= 1e-9)
    emit("check2", control="negative: stored seed 3 state", bytes_equal=mine == (ROUND2 / "states/blind_seed3.txt").read_bytes(),
         passed=mine != (ROUND2 / "states/blind_seed3.txt").read_bytes())


def check3():
    want = {r["count"]: r["t1802"] for r in map(json.loads, (RES / "t1809/check3.jsonl").read_text().splitlines()) if "t1802" in r}
    source = DL / "t1802_consensus/consensus.tsv"
    train = J.train_text("bible", BIB, DL)

    def built(cut):
        loci, lines, count = D.voynich_lines(source, "H", "B", cut=cut)
        words = [w for ln in lines for w in ln]
        prob, ok = J.build(words, train)
        return count, words, prob, ok

    count, words, prob, ok = built(("all", "end"))
    aside = sum(not o for o in ok)
    for k in ("words", "space_all", "space_some", "space_doubtful", "space_end"):
        emit("check3", count=k, backend=count[k], expected=want[k], passed=count[k] == want[k])
    total = len(prob["words"]) + aside
    emit("check3", count="words in the stream", backend=total, expected=want["words in the stream"], passed=total == want["words in the stream"])
    whole = iter(prob["types"][t][0] for t in prob["words"])
    stream = "".join("".join(prob["labels"][u][1] for u in next(whole)) if o else "".join(w) for w, o in zip(words, ok))
    with open(source, encoding="utf-8", newline="") as f:
        rows = csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        glyphs = "".join(r["consensus"] for r in rows if (r["section"], r["language"]) == ("H", "B"))
    emit("check3", count="glyphs in order equal the consensus's", passed=stream == glyphs)
    emit("check3", count="reported, decides nothing", loci=count["loci"], words_to_binary=len(prob["words"]), unreadable_words=aside,
         empty_words=count["empty_words"], dropped_empty=count["dropped_empty"], word_types=len(prob["types"]),
         unit_types_offered=len(prob["units"]), glyph_types=prob["glyphs"])
    _, _, loose, ok2 = built(("all", "some", "doubtful", "end"))
    n = len(loose["words"]) + sum(not o for o in ok2)
    emit("check3", control="negative: cut at some and doubtful too", words_in_stream=n, passed=n != want["words in the stream"])


def scratch_consensus():
    """A consensus file made from the first 300 lines of the t535 cipher, our own, some words marked unreadable."""
    rows = ["locus\ttype\tsection\tlanguage\tword\tconsensus\tflag\tZL\tIT\tGC\tmask\tspace\tsupport\tinner"]
    for i, ln in enumerate(D.bench_lines(DL, "t535")[:300]):
        for j, w in enumerate(ln):
            space = "end" if j == len(ln) - 1 else ("all", "all", "some", "all", "doubtful")[j % 5]
            word = "".join(w) + ("?" if (i + j) % 50 == 0 else "")
            rows.append("\t".join([f"x.{i}", "P0", "toy", "B", str(j + 1), word] + [""] * 5 + [space, "", ""]))
    path = WORK / "c4/scratch.tsv"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(rows) + "\n")
    return path


def check4():
    scratch = scratch_consensus()
    cases = {"a": ["bench", "t535"], "b": ["bench", "pliny_noisy", "--lm", "domain-folded"],
             "c": ["voynich", "--section", "toy", "--language", "B", "--consensus", str(scratch)]}
    short = ["--sweeps", "20", "--hold", "5", "--restarts", "4"]

    def run(case, tag, hashseed, seed=0):
        out = WORK / "c4" / f"{case}-{tag}"
        cmd = [sys.executable, "-B", "-s", str(HERE / "t1811_gibbs.py"), *cases[case], *COMMON, *short, "--seeds", str(seed), "--out", str(out)]
        subprocess.run(cmd, check=True, capture_output=True, env={**os.environ, "PYTHONHASHSEED": str(hashseed)})
        files = sorted(out.iterdir())
        assert len(files) == 3, "a run writes a guess or reading, its meta and its state"
        kind = lambda p: "meta" if p.name.endswith(".meta.json") else "state" if p.name.endswith(".state.txt") else "output"
        return out, {kind(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in files}

    first = {c: run(c, "first", 0) for c in cases}
    again = [("a", k) for k in range(5)] + [("b", 0), ("c", 0)]
    for case, k in again:
        got = run(case, f"again{k}", k)[1]
        emit("check4", case=case, hashseed=k, **got, passed=got == first[case][1])
    other = run("a", "seed1", 0, seed=1)[1]
    emit("check4", control="negative: seed 1", case="a", output=other["output"], passed=other["output"] != first["a"][1]["output"])
    reading = next(p for p in first["c"][0].glob("*.jsonl"))
    got = [w for x in reading.read_text().splitlines() for w in json.loads(x)["words"]]
    words = [w for ln in D.voynich_lines(scratch, "toy", "B")[1] for w in ln]
    marked = [r for w, r in zip(words, got) if "?" in w]
    emit("check4", case="c", unreadable_words=len(marked), words=len(words),
         passed=bool(marked) and all(y == "" for r in marked for _, y in r) and all(y for w, r in zip(words, got) if "?" not in w for _, y in r))


WORK.mkdir(parents=True, exist_ok=True); OUT.mkdir(parents=True, exist_ok=True)
(OUT / f"{phase}.jsonl").unlink(missing_ok=True)
dict(control=control, check1=check1, check2=check2, check3=check3, check4=check4)[phase]()
rows = [json.loads(x) for x in (OUT / f"{phase}.jsonl").read_text().splitlines()]
sys.exit(0 if all(r.get("passed", True) for r in rows) else 3)
