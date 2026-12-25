"""T1814: scores the pulled sprite reports. Plan: results/t1814/plan.md.

Usage: t1814_score.py REPO BIBLES DL SCRATCH OUT PHASE
PHASE: control (the positive control, to OUT/control.json) | main (restarts.jsonl, summary.json, tables.md, states/)."""
import collections, gzip, hashlib, json, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1814_prep as B  # noqa: E402

G = B.G
NORM = G.O.NORM
READ, CONTROL_BAR, JOINT_BAR = .5, .90, 1e-6


def reports(scratch, phase, k):
    """job id -> (report text, user + system seconds)."""
    root = scratch / phase / f"pass{k}"
    text = {p.name[:-3]: gzip.decompress(p.read_bytes()).decode() for p in root.glob(f"*/out/*.gz")}
    cpu = {}
    for p in root.glob(f"*/log/{phase}-{k}-*.log"):
        for line in p.read_text().splitlines():
            job, code, user, system, _ = line.split()
            assert code == "0"
            cpu[job] = round(float(user) + float(system), 3)
    return {j: (t, cpu[j]) for j, t in text.items()}


def parse(report):
    said = dict(line.split(" ", 1) for line in report.splitlines())
    return dict(joint=float(said["joint"]), choice=[int(x) for x in said["choice"].split()],
                key=[int(x) for x in said["key"].split()], letters=said["letters"])


def marked_hits(prob, got, marked):
    """T587's count over the tokens of the marked true units: (right, all)."""
    labels, truth = prob["labels"], iter(prob["truth"])
    hit = n = 0
    for t, true in zip(prob["words"], prob["tw"]):
        word = prob["types"][t][got["choice"][t]]
        same = [labels[u][1] for u in word] == [u[1] for u in true]
        for i, unit in enumerate(true):
            letter = next(truth).translate(NORM)
            if unit in marked:
                n += 1
                if same:
                    c = got["key"][word[i]]
                    hit += c >= 0 and prob["alphabet"][c].translate(NORM) == letter
    return hit, n


def row(prob, report, marked):
    got = parse(report)
    out = dict(G.scored(prob, got), joint=got["joint"], units_in_use=sum(c >= 0 for c in got["key"]))
    every = {u for w in prob["tw"] for u in w}
    hit, n = marked_hits(prob, got, every)
    assert n == len(prob["truth"]) and abs(hit / n - out["acc"]) < 1e-12, "the token count differs from T587's"
    if marked:
        hit, n = marked_hits(prob, got, marked)
        out.update(acc_marked=hit / n, marked_tokens=n)
    return out


def control(ctx, scratch, out):
    probs = B.control_problems(ctx)
    got = reports(scratch, "control", 0)
    theirs = {(r["seed"], r["restart"]): r for r in map(json.loads, (B.ROUND2 / "check3.jsonl").read_text().splitlines())}
    rows = []
    for job, mode, name, _ in B.control_jobs():
        if job.startswith("ctl-true"):
            report, cpu = got[job]
            seed, restart = int(job.split("-s")[1].split("r")[0]), int(job.rsplit("r", 1)[1])
            r = row(probs[name][1], report, None)
            rows.append(dict(job=job, seed=seed, restart=restart, cpu=cpu, joint_equals_t1801=r["joint"] == theirs[seed, restart]["joint"], **r))
    kept = max(rows, key=lambda r: r["joint"])
    stored = (B.ROUND2 / "states" / "blind_seed5.txt").read_text()
    said, scored = parse(stored)["joint"], parse(got["ctl-score"][0])["joint"]
    replay = got["ctl-blind-s5r0"][0]
    res = dict(true_bar=CONTROL_BAR, true_kept=kept, true_passed=kept["acc"] >= CONTROL_BAR,
               true_restarts_reading=sum(r["acc"] >= READ for r in rows), true_joints_equal_t1801=sum(r["joint_equals_t1801"] for r in rows),
               score_bar=JOINT_BAR, score_stored=said, score_sprite=scored, score_relative=abs(scored - said) / abs(said),
               blind_replay=dict(byte_identical=replay == stored, cpu=got["ctl-blind-s5r0"][1], **row(probs["ctl_blind"][1], replay, None)),
               true_rows=rows)
    res["score_passed"] = res["score_relative"] <= JOINT_BAR
    res["passed"] = res["true_passed"] and res["score_passed"]
    (out / "control.json").write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps({k: v for k, v in res.items() if k != "true_rows"}, indent=1))
    print("cpu seconds per true restart:", min(r["cpu"] for r in rows), "to", max(r["cpu"] for r in rows))
    return res["passed"]


if __name__ == "__main__":
    repo, bib, dl, scratch, out = (Path(a).resolve() for a in sys.argv[1:6])
    out.mkdir(parents=True, exist_ok=True)
    ctx = G.Ctx(repo, bib, dl, scratch, out, 1)
    sys.exit(0 if control(ctx, scratch, out) else 3)
