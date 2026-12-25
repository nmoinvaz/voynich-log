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


def ceiling(words, truth, units):
    """Letters recovered giving each true unit its commonest letter, over the tokens of the given units."""
    count, at = collections.defaultdict(collections.Counter), iter(truth)
    for w in words:
        for u in w:
            count[u][next(at).translate(NORM)] += 1
    return sum(max(count[u].values()) for u in units) / sum(sum(count[u].values()) for u in units)


def table(head, rows):
    return "\n".join(["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]) + "\n"


def pct(x):
    return "-" if x is None else f"{x:.4f}".lstrip("0")


def main_run(ctx, scratch, out, repo):
    cs = B.ciphers(repo)
    probs = B.main_problems(ctx, cs)
    for name, spec in probs.items():
        head, tail = B.files(name, spec, ctx.train)
        assert (scratch / "p" / f"{name}.head").read_text() == head and (scratch / "p" / f"{name}.tail").read_text() == tail, name
    first, second = reports(scratch, "main", 0), reports(scratch, "main", 1)
    jobs = [j[0] for j in B.main_jobs()]
    differ = sorted(j for j in jobs if j in first and j in second and first[j][0] != second[j][0])
    missing = sorted(j for j in jobs if j not in first or j not in second)
    (out / "states").mkdir(exist_ok=True)
    summary, restarts = dict(jobs=len(jobs), identical=len(jobs) - len(differ) - len(missing), differ=differ, missing=missing, ciphers={}), []
    for c in B.CIPHERS:
        words, truth, marked = cs[c]["words"], cs[c]["truth"], cs[c]["marked"]
        units = {u for w in words for u in w}
        letters = collections.Counter(x.translate(NORM) for x in truth)
        entry = dict(chance=letters.most_common(1)[0][1] / len(truth), ceiling=ceiling(words, truth, units),
                     ceiling_marked=ceiling(words, truth, marked) if marked else None, true_units=len(units), marked_units=len(marked),
                     notes=cs[c]["notes"], modes={})
        for mode in B.MODES:
            prob = probs[f"{c}_{mode}"][1]
            ids = [f"{c}-{mode}-r{r:02d}" for r in range(B.RESTARTS[mode])]
            ref, climb = f"{c}-{mode}-ref", f"{c}-{mode}-climb"
            done = not any(j in missing or j in differ for j in ids + [ref, climb])
            rows = [dict(cipher=c, mode=mode, restart=r, cpu=first[j][1], **row(prob, first[j][0], marked)) for r, j in enumerate(ids) if j in first]
            restarts += rows
            m = dict(complete=done, restarts=len(rows), units=len(prob["units"]), word_types=len(prob["types"]))
            if done:
                best = max(rows, key=lambda x: x["joint"])
                m.update(result=best, restarts_reading=sum(x["acc"] >= READ for x in rows), share_reading=sum(x["acc"] >= READ for x in rows) / len(rows),
                         best_acc=max(x["acc"] for x in rows), joint_low=min(x["joint"] for x in rows), joint_high=best["joint"],
                         cpu_total=round(sum(x["cpu"] for x in rows), 1), cpu_low=min(x["cpu"] for x in rows), cpu_high=max(x["cpu"] for x in rows),
                         reference_built=row(prob, first[ref][0], marked), reference_climbed=row(prob, first[climb][0], marked))
                m["result_minus_reference"] = best["joint"] - m["reference_climbed"]["joint"]
                (out / "states" / f"{c}_{mode}.txt").write_text(first[ids[best["restart"]]][0])
            entry["modes"][mode] = m
        summary["ciphers"][c] = entry
    (out / "restarts.jsonl").write_text("".join(json.dumps(r) + "\n" for r in restarts))
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    (out / "tables.md").write_text(tables(summary, restarts))
    print(json.dumps({k: summary[k] for k in ("jobs", "identical", "differ", "missing")}))
    print((out / "tables.md").read_text().split("\n## Per restart")[0])
    return not differ and not missing


def tables(summary, restarts):
    name = dict(a="a plain", b="b k/t merged", c="c four shared")
    text = "## Per cipher\n\n"
    text += table(["cipher", "mode", "result restart", "letters", "marked letters", "split match", "restarts >= .5", "best letters", "joint"],
                  [[name[c], mode, m["result"]["restart"], pct(m["result"]["acc"]), pct(m["result"].get("acc_marked")), pct(m["result"]["split_match"]),
                    f'{m["restarts_reading"]} of {m["restarts"]}', pct(m["best_acc"]), f'{m["result"]["joint"]:,.1f}']
                   for c, e in summary["ciphers"].items() for mode, m in e["modes"].items() if m["complete"]])
    text += "\n" + table(["cipher", "chance", "ceiling", "marked ceiling", "true units", "marked units", "marked tokens"],
                        [[name[c], pct(e["chance"]), pct(e["ceiling"]), pct(e["ceiling_marked"]), e["true_units"], e["marked_units"],
                          e["modes"]["true"].get("result", {}).get("marked_tokens", "-")] for c, e in summary["ciphers"].items()])
    text += "\n" + table(["cipher", "mode", "reference joint as built", "reference joint climbed", "climbed letters", "climbed marked",
                         "result joint - climbed"],
                        [[name[c], mode, f'{m["reference_built"]["joint"]:,.1f}', f'{m["reference_climbed"]["joint"]:,.1f}',
                          pct(m["reference_climbed"]["acc"]), pct(m["reference_climbed"].get("acc_marked")), f'{m["result_minus_reference"]:+,.1f}']
                         for c, e in summary["ciphers"].items() for mode, m in e["modes"].items() if m["complete"]])
    text += "\n" + table(["cipher", "mode", "cpu s per restart", "cpu s total"],
                        [[name[c], mode, f'{m["cpu_low"]:.0f}-{m["cpu_high"]:.0f}', f'{m["cpu_total"]:,.0f}']
                         for c, e in summary["ciphers"].items() for mode, m in e["modes"].items() if m["complete"]])
    text += "\n## Per restart\n\nLetters recovered and, for b and c, merged or shared letters after the slash.\n"
    at = {(r["cipher"], r["mode"], r["restart"]): r for r in restarts}
    for mode in B.MODES:
        def cell(c, r):
            x = at.get((c, mode, r))
            return "failed" if x is None else pct(x["acc"]) + (f' / {pct(x["acc_marked"])}' if "acc_marked" in x else "")
        text += f"\n{mode} splits:\n\n" + table(["restart"] + [name[c] for c in B.CIPHERS],
                                                [[r] + [cell(c, r) for c in B.CIPHERS] for r in range(B.RESTARTS[mode])])
    return text


if __name__ == "__main__":
    repo, bib, dl, scratch, out = (Path(a).resolve() for a in sys.argv[1:6])
    out.mkdir(parents=True, exist_ok=True)
    ctx = G.Ctx(repo, bib, dl, scratch, out, 1)
    ok = control(ctx, scratch, out) if sys.argv[6] == "control" else main_run(ctx, scratch, out, repo)
    sys.exit(0 if ok else 3)
