"""T1841 development runs: gibbs_t1818 and gibbs_t1841 on clean and noisy copies of a development cipher.
Plan: results/t1841/plan.md. The window's controls are not used.

Usage (from the repo root; DL is ~/Source/voynich-log/dl, REPO the voynich-research checkout):
  t1841_dev.py DL OUT OLD_BIN NEW_BIN RESTARTS WORKERS SOURCE [REPO]
SOURCE: tune, the T580 tune cipher; or window, a cipher made as the window makes its controls (T1806's generator)
from the Latin Bible's opening passage, which the training text and every control leave out, with seed 1841.
OUT gets the problems, one report per run, runs.csv and summary.json. A report already there is not solved again.
T1841_KEY=two runs key two (T1820's stage 2) instead of key one; T1841_SOLVERS=new skips gibbs_t1818.
Nothing printed holds cipher text."""
import csv, json, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
argv, sys.argv = sys.argv, sys.argv[:1]
import t1820_window as W  # noqa: E402
sys.argv = argv
import t1841_space as S  # noqa: E402

import os  # noqa: E402

KEY = os.environ.get("T1841_KEY", "one")
SOLVERS = os.environ.get("T1841_SOLVERS", "old new").split()
WORDS = 8414  # Currier A's fit part, the smaller of the window's two
NOISE = "t1841-dev"  # T1806's noisy copy under its own name, so its moves differ from every window control's


def noise_rates():
    with open(S.COUNTS, newline="") as f:
        row = next(r for r in csv.DictReader(f) if (r["section"], r["language"]) == ("all", "B"))
    w = int(row["words"])
    return dict(p_some=int(row["space_some"]) / w, p_doubtful=int(row["space_doubtful"]) / w,
                p_inner=(int(row["inner_some"]) + int(row["inner_doubtful"])) / w)


def window_cipher(repo, dl, out):
    bibles = dl / "bible"
    T = W.N.generator(repo, bibles, dl, out / "work")
    words, _ = W.X.bible(str(bibles), "latin")
    end = W.X.span(words, 0)
    assert end <= W.X.SKIP, "the development passage reaches the training text"
    _, _, rec = W.N.make(T, "".join(words[:end]), 1841)
    rec = W.X.cut(rec, WORDS)
    assert sum(map(len, rec)) == WORDS, "the development cipher is too short"
    return W.glyph_lines(rec), rec


def problems(dl, out, source, repo):
    """The source cipher's first WORDS words, clean and noisy, as window problems and as T1841 problems."""
    lines, rec = W.stand_in(WORDS) if source == "tune" else window_cipher(repo, dl, out)
    truth = [[[[u[1], u[2]] for u in w] for w in ln] for ln in rec]
    train = (dl / "t1820_window/problems/latin-control-A.txt").read_text(encoding="utf-8").split("\n")[3]
    old, new = out / "problems_old", out / "problems_new"
    W.write(old, "clean", lines, train, truth)
    W.write(old, "noisy", W.noisy(rec, NOISE, noise_rates()), train, truth)
    return {(kind, arm): (d, arm) for arm in ("clean", "noisy") for kind, d in (("old", old), ("new", new))} | {
        "rebuilt": [S.rebuild(old, new, arm) for arm in ("clean", "noisy")]}


def run(job):
    kind, arm, d, r, binary, out = job
    tag = f"{kind}-{arm}-{r}" + ("" if KEY == "one" else f"-{KEY}")
    report = out / "reports" / f"{tag}.report"
    if not report.exists():
        body = (d / f"{arm}.txt").read_text(encoding="utf-8")
        head, tail = body.split("\nS\n")
        sweeps, t0, hold, greedy, _, rest = tail.split("\n", 5)
        seeded = "\n".join((head, "S", sweeps, t0, hold, greedy, str(W.G.restart_seed(f"t1841-{arm}", W.SEED, r)), rest))
        t = time.time()
        mode = ["solve"] if KEY == "one" else ["two", *map(str, W.STAGE2)]
        got = subprocess.run(["nice", "-n", "10", str(binary), *mode], input=seeded.encode(), capture_output=True)
        if got.returncode:
            raise SystemExit(f"{tag}: exit {got.returncode} {got.stderr.decode()[-300:]}")
        report.write_text(got.stdout.decode(), encoding="utf-8")
        (out / "reports" / f"{tag}.seconds").write_text(f"{time.time() - t:.1f}\n")
    body = (d / f"{arm}.txt").read_text(encoding="utf-8")
    lines = json.loads((d / f"{arm}.lines.json").read_text())
    letters, spans, joint = W.reading(body, lines, report.read_text(encoding="utf-8"))
    truth = [json.loads(x) for x in (d / f"{arm}.truth.jsonl").read_text(encoding="utf-8").splitlines()]
    acc = W.A.score(truth, spans)
    seconds = float((out / "reports" / f"{tag}.seconds").read_text())
    return dict(solver=kind, arm=arm, restart=r, joint=joint, accuracy=round(acc["acc"], 6), split=round(acc["split"], 6),
                seconds=seconds)


def main(a):
    dl, out, old_bin, new_bin = Path(a[0]), Path(a[1]), Path(a[2]).resolve(), Path(a[3]).resolve()
    restarts, workers, source = int(a[4]), int(a[5]), a[6]
    repo = Path(a[7]) if len(a) > 7 else None
    assert source in ("tune", "window") and (source == "tune" or repo), __doc__
    (out / "reports").mkdir(parents=True, exist_ok=True)
    built = problems(dl, out, source, repo)
    print(json.dumps(built.pop("rebuilt")), flush=True)
    jobs = [(kind, arm, d, r, old_bin if kind == "old" else new_bin, out)
            for (kind, arm), (d, _) in built.items() if kind in SOLVERS for r in range(restarts)]
    with ThreadPoolExecutor(workers) as ex:
        rows = list(ex.map(run, jobs))
    suffix = "" if KEY == "one" else f"_{KEY}"
    with open(out / f"runs{suffix}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    summary = {}
    for (kind, arm) in built:
        if kind not in SOLVERS:
            continue
        mine = [r for r in rows if (r["solver"], r["arm"]) == (kind, arm)]
        best = max(mine, key=lambda r: r["joint"])
        summary[f"{kind}-{arm}"] = dict(best_joint_accuracy=best["accuracy"], best_joint_split=best["split"],
                                        highest_accuracy=max(r["accuracy"] for r in mine),
                                        at_80=sum(r["accuracy"] >= .8 for r in mine), restarts=len(mine),
                                        seconds_per_restart=round(sum(r["seconds"] for r in mine) / len(mine), 1))
    (out / f"summary{suffix}.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:])
