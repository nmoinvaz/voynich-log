"""T1832: T1814's three ciphers as JSON files, checked against T1814's committed problem hashes. Plan: results/t1832/plan.md.

Usage: t1832_prep.py REPO BIBLES DL OUT
Runs t1814_prep.py's hash phase, writes OUT/{a,b,c}.json and rebuilds the six cipher problems from those files to the
committed hashes. OUT stays outside the repo. No Voynich text is solved."""
import collections, hashlib, json, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
ROOT = HERE.parent


def load(path):
    d = json.loads(path.read_text())
    d["words"] = [tuple((r, g) for r, g in w) for w in d["words"]]
    d["marked"] = {(r, g) for r, g in d["marked"]}
    return d


def main():
    repo, bib, dl, out = (Path(a).resolve() for a in sys.argv[1:5])
    out.mkdir(parents=True, exist_ok=True)
    cmd = [sys.executable, "-B", "-s", str(HERE / "t1814_prep.py"), str(repo), str(bib), str(dl), str(out), "hash"]
    got = subprocess.run(cmd, capture_output=True, check=True, text=True).stdout
    want_text = (ROOT / "results/t1814/problems.sha256").read_text()
    assert got == want_text, "t1814_prep.py's hash phase differs from results/t1814/problems.sha256"
    want = dict(line.split() for line in want_text.splitlines())

    import t1814_prep as B
    for c, d in B.ciphers(repo).items():
        (out / f"{c}.json").write_text(json.dumps(dict(words=d["words"], truth=list(d["truth"]), marked=sorted(d["marked"]))) + "\n")

    ctx = B.G.Ctx(repo, bib, dl, out, out, 1)
    rows = {}
    for c in B.CIPHERS:
        d = load(out / f"{c}.json")
        for mode in B.MODES:
            name = f"{c}_{mode}"
            head, tail = B.files(name, ("solve", B.problem(ctx, d, mode), None, B.SWEEPS), ctx.train)
            assert hashlib.sha256((head + tail).encode()).hexdigest() == want[name], f"{name} rebuilt from {c}.json differs"
        letters = collections.Counter(y.translate(B.G.O.NORM) for y in d["truth"])
        rows[c] = dict(words=len(d["words"]), letters=len(d["truth"]), units=len({u for w in d["words"] for u in w}),
                       marked_units=len(d["marked"]), chance=max(letters.values()) / len(d["truth"]),
                       sha256=hashlib.sha256((out / f"{c}.json").read_bytes()).hexdigest())
    res = dict(hash_phase_matches=True, problems_rebuilt=len(B.CIPHERS) * len(B.MODES), ciphers=rows)
    (ROOT / "results/t1832/ciphers.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
