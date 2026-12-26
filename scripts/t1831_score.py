"""T1831: score the decode window's runs under results/t1821_forecast.md. Plan: results/t1831/plan.md.

Usage (python3.14 -B -s):  t1831_score.py PHASE --dl DL --out DIR [--runs DIR]
PHASE is controls, manuscript or confirm. A later phase reads the earlier ones from results/t1831 and refuses to run unless
they are committed. Prints numbers and run ids only. Exit 3: a check failed. Exit 4: every planted control failed."""
import argparse, collections, csv, hashlib, json, random, subprocess, sys, tempfile
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
KEPT = HERE.parent / "results/t1831"
T1820 = HERE.parent / "results/t1820"
sys.path.insert(0, str(HERE))

POWER, SHARE_MARGIN, CONTROL_PART, JOINT_MARGIN, TOP = .80, .15, .5, -.191, 5
HELD_RATIO, HELD_MARGIN, CELLS_PART, ROTATED_BAR, SHUFFLED_DROP = .8, .15, .75, .2, .05
DECOYS = ("shuffle", "timm")
READINGS = ("main", "R1", "R2", "R3")
FILES = dict(controls=("controls.csv", "decoys.csv", "power.csv", "checks_controls.json"),
             manuscript=("manuscript.csv", "screen.json", "checks_manuscript.json"))


def modules(scratch):
    """T1820's scorer from its pinned commit, the window's runner and T1821's reader."""
    global S, X, T, W, A
    scratch.mkdir(parents=True, exist_ok=True)
    tempfile.tempdir = str(scratch)
    import t1821_score
    S, X = t1821_score.t1820()
    argv, sys.argv = sys.argv, sys.argv[:1] + ["."] * 8  # some imports read paths from argv
    import t1821_apply as T
    import t1820_window as W
    import t1806_score as A
    sys.argv = argv


def table(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write_csv(path, fields, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fields, lineterminator="\n", extrasaction="ignore")
        out.writeheader()
        out.writerows(rows)


def write_json(path, value):
    path.write_text(json.dumps(value, indent=1) + "\n", encoding="utf-8")


class Checks:
    def __init__(self, *names):
        self.got = {n: dict(ok=0, of=0, failed=[]) for n in names}

    def add(self, name, what, ok):
        c = self.got[name]
        c["of"] += 1
        c["ok"] += bool(ok)
        if not ok:
            c["failed"].append(what)

    def passed(self):
        return all(c["ok"] == c["of"] and c["of"] for c in self.got.values())


class Window:
    def __init__(self, dl, runs):
        self.dl, self.runs, self.probs = dl, runs, dl / "t1820_window/problems"
        self.jobs = {r["run_id"]: r for r in table(T1820 / "jobs.csv")}
        self.scorers = {}

    def of(self, *kinds):
        return [r for r in self.jobs.values() if r["kind"] in kinds]

    def need(self, jobs):
        missing = [r["run_id"] for r in jobs for x in ("json", "report") if not (self.runs / f"{r['run_id']}.{x}").is_file()]
        if missing:
            sys.exit(f"{len(missing)} run files missing, first {missing[:5]}")

    def scorer(self, model):
        if model not in self.scorers:
            self.scorers[model] = S.scorer_for(model, str(self.dl / "bible"), self.dl)
        return self.scorers[model]

    def problem(self, name):
        body = (self.probs / f"{name}.txt").read_text(encoding="utf-8")
        lines = json.loads((self.probs / f"{name}.lines.json").read_text())
        return body, lines

    def reader(self, run_id):
        """The run's units and key, rebuilt from its fit words."""
        job = self.jobs[run_id]
        body, lines = self.problem(job["problem"])
        rows = body.split("\n")
        words = [tuple(w) for ln in lines for w in ln]
        state = T.load_state(self.runs / f"{run_id}.report")
        return words, state, T.Run(words, rows[rows.index("A") + 1], state)

    def check_hashes(self, checks):
        for line in (T1820 / "problems.sha256").read_text().splitlines():
            digest, name = line.split("  ", 1)
            checks.add("P1", name, hashlib.sha256((self.probs / name).read_bytes()).hexdigest() == digest)

    def score(self, run_id, checks):
        """One run's row, with checks P2 to P4. Opens the run's report and json."""
        job = self.jobs[run_id]
        report = (self.runs / f"{run_id}.report").read_text(encoding="utf-8")
        sprite = json.loads((self.runs / f"{run_id}.json").read_text())
        got = W.scored(self.scorer(job["model"]), self.probs, job["problem"], report)
        keys = ["joint_per_unit", "share"] + (["accuracy"] if job["kind"] == "control" else [])
        checks.add("P2", run_id, all(got[k] == sprite[k] for k in keys))

        words, state, run = self.reader(run_id)
        rows = self.problem(job["problem"])[0].split("\n")
        units = [tuple(map(int, r.split())) for r in W.section(rows, "U")]
        types = []
        for row in W.section(rows, "Y"):
            v, at, splits = [int(x) for x in row.split()], 1, []
            for _ in range(v[0]):
                splits.append(v[at + 1:at + 1 + v[at]])
                at += 1 + v[at]
            types.append(splits)
        order = [int(x) for x in rows[rows.index("W") + 2].split()]
        checks.add("P3", run_id, run.prob["units"] == units and run.prob["types"] == types and run.prob["words"] == order
                   and run.alphabet == rows[rows.index("A") + 1])

        said = dict(ln.split(" ", 1) for ln in report.splitlines())
        mine, letters = T.letters_of(run.read(words)[1]), said["letters"]
        two = 0
        if job["key"] == "one":
            checks.add("P4", run_id, mine == letters)
        else:
            key2 = [int(x) for x in said["key2"].split()]
            two = sum(c >= 0 for c in key2)
            ids = [u for t in run.prob["words"] for u in run.prob["types"][t][state["choice"][t]]]
            al = run.alphabet
            checks.add("P4", run_id, len(ids) == len(letters) == len(mine) and all(
                m == al[state["key"][u]] and c in ((m,) if key2[u] < 0 else (m, al[key2[u]]))
                for u, m, c in zip(ids, mine, letters)))
        return dict(job, **got, two_letter_units=two)


ROW = ["run_id", "kind", "model", "text", "key", "part", "noisy", "words", "units", "joint_per_unit", "share", "hits", "tokens",
       "two_letter_units"]


def controls(win, out):
    checks = Checks("P1", "P2", "P3", "P4", "N1", "N2", "N3")
    jobs = sorted(win.of("control", *DECOYS), key=lambda r: (r["model"], r["run_id"]))
    win.need(jobs)
    win.check_hashes(checks)
    planted, decoys, seen = [], [], set()
    for job in jobs:
        run_id = job["run_id"]
        row = win.score(run_id, checks)
        if job["kind"] != "control":
            decoys.append(row)
            continue
        report = (win.runs / f"{run_id}.report").read_text(encoding="utf-8")
        body, lines = win.problem(job["problem"])
        letters, spans, _ = W.reading(body, lines, report)
        rows = body.split("\n")
        al = rows[rows.index("A") + 1]
        truth = [json.loads(x) for x in (win.probs / f"{job['problem']}.truth.jsonl").read_text(encoding="utf-8").splitlines()]
        turned = [[[g, al[(al.index(c) + 1) % len(al)]] for g, c in ln] for ln in spans]
        row["rotated_accuracy"] = A.score(truth, turned)["acc"]
        checks.add("N1", run_id, row["rotated_accuracy"] < ROTATED_BAR)
        row["passes"] = row["accuracy"] >= POWER
        mixed = list(letters)
        random.Random(f"1831-n3-{run_id}").shuffle(mixed)
        row["shuffled_share"] = win.scorer(job["model"]).share("".join(mixed))["share"]
        if row["passes"]:
            checks.add("N3", run_id, row["share"] - row["shuffled_share"] > SHUFFLED_DROP)
        if job["model"] not in seen:
            seen.add(job["model"])
            _, state, _ = win.reader(run_id)
            words = [tuple(w) for ln in lines for w in ln]
            try:
                T.Run(words, al, dict(state, key=state["key"][:-1]))
                checks.add("N2", run_id, False)
            except ValueError:
                checks.add("N2", run_id, True)
        planted.append(row)
        print(f"{run_id}: accuracy {row['accuracy']:.4f} share {row['share']:.4f}", flush=True)

    power = []
    for model in X.MODELS:
        for key in W.KEYS:
            four = {f"{p}{n}": next(r for r in planted if r["run_id"] == f"control-{model}-{key}-{p}{n}")
                    for p in X.PARTS for n in ("", "-noisy")}
            power.append(dict(model=model, key=key, **{k.replace("-", "_"): r["accuracy"] for k, r in four.items()},
                              lowest=min(r["accuracy"] for r in four.values()),
                              power=all(r["passes"] for r in four.values()),
                              power_clean=all(four[p]["passes"] for p in X.PARTS), cells=len(X.TEXTS) * len(X.PARTS)))
    alone = sum(d["share"] - max(o["share"] for o in decoys if o["model"] == d["model"] and o is not d) >= SHARE_MARGIN
                for d in decoys)
    out.mkdir(parents=True, exist_ok=True)
    order = lambda rows: sorted(rows, key=lambda r: r["run_id"])
    write_csv(out / "controls.csv", [*ROW, "accuracy", "passes", "rotated_accuracy", "shuffled_share"], order(planted))
    write_csv(out / "decoys.csv", ROW, order(decoys))
    write_csv(out / "power.csv", list(power[0]), power)
    failed_all = not any(r["passes"] for r in planted)
    if not checks.got["N3"]["of"]:
        del checks.got["N3"]  # no passing control to shuffle
    res = dict(passed=checks.passed(), every_control_failed=failed_all, checks=checks.got,
               controls_passing=sum(r["passes"] for r in planted), controls=len(planted),
               pairs_with_power=sum(p["power"] for p in power), cells_with_power=sum(p["cells"] for p in power if p["power"]),
               pairs_with_power_R1=sum(p["power_clean"] for p in power),
               cells_with_power_R1=sum(p["cells"] for p in power if p["power_clean"]),
               decoys_passing_share_leave_one_out=alone, decoys=len(decoys))
    write_json(out / "checks_controls.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "checks"}))
    print(json.dumps({k: f"{v['ok']}/{v['of']}" for k, v in checks.got.items()}))
    return 3 if not res["passed"] else 4 if failed_all else 0


def committed(phase):
    """The earlier phase's files, which must be committed and unchanged."""
    for name in FILES[phase]:
        path = KEPT / name
        for cmd in (["ls-files", "--error-unmatch"], ["diff", "--quiet", "HEAD", "--"]):
            if subprocess.run(["git", "-C", str(KEPT), *cmd, name], capture_output=True).returncode:
                sys.exit(f"{path.relative_to(HERE.parent)} is not committed: the {phase} phase comes first")


def screen(reading, cells, planted, decoys, power):
    """Rule 2 under one reading: a row per cell and the run ids that go on."""
    rows = []
    for c in cells:
        same = [d for d in decoys if d["model"] == c["model"]]
        own = [d for d in same if all(d[k] == c[k] for k in ("text", "key", "part"))]
        assert len(same) == 24 and len(own) == 2, c["run_id"]
        control = planted[f"control-{c['model']}-{c['key']}-{c['part']}" + ("-noisy" if reading == "R3" else "")]
        share, jpu, ctl = float(c["share"]), float(c["joint_per_unit"]), float(control["share"])
        best = max(float(d["share"]) for d in (own if reading == "R2" else same))
        best_jpu = max(float(d["joint_per_unit"]) for d in own)
        row = dict(run_id=c["run_id"], power=power[c["model"], c["key"]]["power_clean" if reading == "R1" else "power"] == "True",
                   decoy_share=best, share_margin=share - best, control_share=ctl, control_part=share / ctl if ctl else "",
                   decoy_joint=best_jpu, joint_margin=jpu - best_jpu)
        row.update(S1=row["share_margin"] >= SHARE_MARGIN, S2=share >= CONTROL_PART * ctl, S3=row["joint_margin"] >= JOINT_MARGIN)
        row["passes"] = row["power"] and row["S1"] and row["S2"] and row["S3"]
        rows.append(row)
    passing = sorted((r for r in rows if r["passes"]), key=lambda r: (-r["share_margin"], -r["joint_margin"], r["run_id"]))
    return rows, [r["run_id"] for r in passing]


def kept_inputs():
    planted = {r["run_id"]: r for r in table(KEPT / "controls.csv")}
    decoys = table(KEPT / "decoys.csv")
    power = {(r["model"], r["key"]): r for r in table(KEPT / "power.csv")}
    return planted, decoys, power


def manuscript(win, out):
    committed("controls")
    before = json.loads((KEPT / "checks_controls.json").read_text())
    if not before["passed"] or before["every_control_failed"]:
        sys.exit("the controls phase failed: the manuscript is not scored")
    checks = Checks("P1", "P2", "P3", "P4")
    jobs = sorted(win.of("manuscript"), key=lambda r: (r["model"], r["run_id"]))
    win.need(jobs)
    win.check_hashes(checks)
    cells = []
    for job in jobs:
        cells.append(win.score(job["run_id"], checks))
        print(f"{job['run_id']}: share {cells[-1]['share']:.4f}", flush=True)
    cells.sort(key=lambda r: r["run_id"])
    planted, decoys, power = kept_inputs()
    screens, rows = {}, {}
    for reading in READINGS:
        rows[reading], passing = screen(reading, cells, planted, decoys, power)
        screens[reading] = dict(cells_with_power=sum(r["power"] for r in rows[reading]),
                                powered_S1=sum(r["power"] and r["S1"] for r in rows[reading]),
                                powered_S2=sum(r["power"] and r["S2"] for r in rows[reading]),
                                powered_S3=sum(r["power"] and r["S3"] for r in rows[reading]),
                                passing=passing, going_on=passing[:TOP])
    out.mkdir(parents=True, exist_ok=True)
    table_rows = []
    for i, cell in enumerate(cells):
        row = dict(cell, **rows["main"][i])
        row.update({f"passes_{r}": rows[r][i]["passes"] for r in READINGS[1:]}, goes_on=cell["run_id"] in screens["main"]["going_on"])
        table_rows.append(row)
    write_csv(out / "manuscript.csv", [*ROW, "power", "decoy_share", "share_margin", "control_share", "control_part",
                                       "decoy_joint", "joint_margin", "S1", "S2", "S3", "passes", "goes_on",
                                       *[f"passes_{r}" for r in READINGS[1:]]], table_rows)
    write_json(out / "screen.json", screens)
    res = dict(passed=checks.passed(), checks=checks.got)
    write_json(out / "checks_manuscript.json", res)
    for reading, s in screens.items():
        print(reading, json.dumps(dict(s, passing=len(s["passing"]))))
    print(json.dumps({k: f"{v['ok']}/{v['of']}" for k, v in checks.got.items()}))
    return 0 if res["passed"] else 3


def reserved_check(win, checks):
    """P5, and the reserved text of each (part, text)."""
    listed = table(T1820 / "reserved.csv")
    held = {int(r["folio"][1:]) for r in listed}
    others = {X.folio(r["locus"]) for r in X.consensus(win.dl)} - held
    text = {}
    for part in X.PARTS:
        fit_lines, fit_firsts, left = X.manuscript(win.dl, part, held)
        lines, firsts, _ = X.manuscript(win.dl, part, others)
        for r in listed:
            checks.add("P5", f"{r['folio']} {part}", left[int(r["folio"][1:])] == int(r[f"words_{part}"]))
        checks.add("P5", f"reserved total {part}", sum(map(len, lines)) == sum(int(r[f"words_{part}"]) for r in listed))
        for name in X.TEXTS:
            want = [[list(w) for w in ln] for ln in X.transform(fit_lines, fit_firsts, name)]
            for model in X.MODELS:
                checks.add("P5", f"{model}-{name}-{part}", win.problem(f"{model}-{name}-{part}")[1] == want)
            text[part, name] = [tuple(w) for ln in X.transform(lines, firsts, name) for w in ln]
    return text


def confirm(win, out):
    committed("controls")
    committed("manuscript")
    if not json.loads((KEPT / "checks_manuscript.json").read_text())["passed"]:
        sys.exit("a check failed in the manuscript phase")
    checks = Checks("P5")
    text = reserved_check(win, checks)
    screens = json.loads((KEPT / "screen.json").read_text())
    cells = {r["run_id"]: r for r in table(KEPT / "manuscript.csv")}
    _, decoys, _ = kept_inputs()
    win.need([win.jobs[i] for s in screens.values() for i in s["going_on"]])

    def held(run_id, words, model):
        _, state, run = win.reader(run_id)
        _, readings, seen = run.read(words)
        blank = sum(all(c == "" for _, c in r) for r in readings)
        return dict(win.scorer(model).share(T.letters_of(readings)), words=len(words), blank=blank, seen=sum(seen))

    done, decoy_held = {}, {}
    for run_id in sorted({i for s in screens.values() for i in s["going_on"]}):
        c = cells[run_id]
        words = text[c["part"], c["text"]]
        mine = held(run_id, words, c["model"])
        fit_words, _, run = win.reader(run_id)
        first = win.scorer(c["model"]).share(T.letters_of(run.read(fit_words)[1]))["share"]
        others = {}
        for d in decoys:
            if d["model"] != c["model"]:
                continue
            at = (d["run_id"], c["part"], c["text"])
            if at not in decoy_held:
                decoy_held[at] = held(d["run_id"], words, c["model"])
            others[d["run_id"]] = decoy_held[at]["share"]
        done[run_id] = dict(cell=c, mine=mine, first=first, decoys=others)
        print(f"{run_id}: held share {mine['share']:.4f}", flush=True)

    rows, verdicts = [], {}
    for reading in READINGS:
        confirmed = []
        for run_id in screens[reading]["going_on"]:
            got, c = done[run_id], done[run_id]["cell"]
            pool = got["decoys"]
            if reading == "R2":
                pool = {i: v for i, v in pool.items() if all(win.jobs[i][k] == c[k] for k in ("text", "key", "part"))}
            top = max(sorted(pool), key=pool.get)
            fit, share = float(c["share"]), got["mine"]["share"]
            row = dict(reading=reading, run_id=run_id, held_words=got["mine"]["words"], blank_words=got["mine"]["blank"],
                       seen_words=got["mine"]["seen"], fit_share=fit, held_share=share, ratio=share / fit if fit else "",
                       top_decoy=top, decoy_held_share=pool[top], margin=share - pool[top],
                       C1=share >= HELD_RATIO * fit, C2=share - pool[top] >= HELD_MARGIN,
                       two_letter_units=c["two_letter_units"], first_letter_fit_share=got["first"])
            row["confirmed"] = row["C1"] and row["C2"]
            rows.append(row)
            if row["confirmed"]:
                confirmed.append(run_id)
        powered = screens[reading]["cells_with_power"]
        verdict = "supported" if confirmed else "refuted" if powered >= CELLS_PART * len(cells) else "undecided"
        if not checks.passed():
            verdict = "control-failed"
        verdicts[reading] = dict(verdict=verdict, cells=len(cells), cells_with_power=powered,
                                 passing=len(screens[reading]["passing"]), going_on=screens[reading]["going_on"],
                                 confirmed=confirmed)
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "confirm.csv", ["reading", "run_id", "held_words", "blank_words", "seen_words", "fit_share", "held_share",
                                    "ratio", "top_decoy", "decoy_held_share", "margin", "C1", "C2", "confirmed",
                                    "two_letter_units", "first_letter_fit_share"], rows)
    write_json(out / "verdict.json", dict(verdict=verdicts["main"]["verdict"], readings=verdicts,
                                          decoy_held_shares={i: v["decoys"] for i, v in done.items()}))
    write_json(out / "checks_confirm.json", dict(passed=checks.passed(), checks=checks.got))
    for reading, v in verdicts.items():
        print(reading, json.dumps(dict(v, going_on=len(v["going_on"]))))
    print(json.dumps({k: f"{v['ok']}/{v['of']}" for k, v in checks.got.items()}))
    return 0 if checks.passed() else 3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("phase", choices=("controls", "manuscript", "confirm"))
    ap.add_argument("--dl", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--runs", type=Path, help="default DL/t1828_runs")
    a = ap.parse_args()
    dl = a.dl.resolve()
    modules(dl / "t1831_runs/tmp")
    win = Window(dl, (a.runs or dl / "t1828_runs").resolve())
    return dict(controls=controls, manuscript=manuscript, confirm=confirm)[a.phase](win, a.out.resolve())


if __name__ == "__main__":
    sys.exit(main())
