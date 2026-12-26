"""T1820: the plan's positive and negative controls. Plan: results/t1820/plan.md.

Usage (python3.14 -B -s, PYTHONHASHSEED=0 for positive):
  t1820_checks.py positive REPO DL JAVA OUT    P1 to P3, results/t1820/positive.json (OUT is a new scratch directory)
  t1820_checks.py negative DL                  N1, N2 from results/t1820/dry.csv, results/t1820/negative.json"""
import csv, json, random, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1820_text as X  # noqa: E402
import t1820_score as S  # noqa: E402
import t1820_timm as V  # noqa: E402
import t1806_bench as N  # noqa: E402

RESULTS = HERE.parent / "results/t1820"
TUNE = HERE.parent / "results/t587/t580_B_units.jsonl"
BAR = .05


def tune():
    """The tune cipher's true letters as one stream."""
    return "".join(u[2] for x in TUNE.read_text().splitlines() for w in json.loads(x) for u in w)


def save(name, out):
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / f"{name}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))
    return all(c["passed"] for c in out["checks"].values())


def plain(dl):
    """The latin scorer and the tune plaintext's score."""
    scorer = S.scorer_for("latin", str(dl / "bible"), dl)
    return scorer, scorer.share(tune())


def positive(repo, dl, java, out):
    T = N.generator(repo, dl / "bible", dl, out / "work")
    p1 = N.control(T, "latin900")
    stock = dl / "timm_gen/repo/executable/generate/generated_text.txt"
    body = lambda path: [ln for ln in Path(path).read_bytes().splitlines() if not ln.startswith(b"#")]
    p2 = body(V.run(dl, java, out / "timm")) == body(stock)
    scorer, true = plain(dl)
    letters = "".join(X.passage(str(dl / "bible"), "latin"))
    total = len(tune())
    assert len(letters) >= total
    bible = scorer.share(letters[:total])
    checks = dict(P1=dict(bar="byte-identical", passed=p1),
                  P2=dict(bar="identical", passed=p2),
                  P3=dict(bar=BAR, tune=true, passage=bible, difference=abs(true["share"] - bible["share"]),
                          passed=abs(true["share"] - bible["share"]) <= BAR))
    return save("positive", dict(checks=checks))


def negative(dl):
    assert all(c["passed"] for c in json.loads((RESULTS / "positive.json").read_text())["checks"].values()), "a positive control failed"
    scorer, true = plain(dl)
    letters = list(tune())
    random.Random("1820-n1").shuffle(letters)
    shuffled = scorer.share("".join(letters))
    with open(RESULTS / "dry.csv", encoding="utf-8", newline="") as f:
        timm = {r["key"]: float(r["share"]) for r in csv.DictReader(f) if r["kind"] == "timm"}
    assert sorted(timm) == ["one", "two"]
    checks = dict(N1=dict(bar=f"lower than the true plaintext's by more than {BAR}", true=true["share"], shuffled=shuffled,
                          passed=true["share"] - shuffled["share"] > BAR),
                  N2=dict(bar="lower than the true plaintext's", true=true["share"], timm=timm,
                          passed=all(v < true["share"] for v in timm.values())))
    return save("negative", dict(checks=checks))


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "positive":
        repo, dl, java, out = sys.argv[2:6]
        ok = positive(Path(repo).resolve(), Path(dl).resolve(), java, Path(out).resolve())
    else:
        ok = negative(Path(sys.argv[2]).resolve())
    sys.exit(0 if ok else 3)
