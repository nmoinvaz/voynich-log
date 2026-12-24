"""T1770 score: each finding's call and deciding values, committed against the old and fixed readers.
Usage: t1770_score.py WORK OUTDIR"""
import hashlib, json, re, shutil, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEEDS = [f"fixed_s{k}" for k in range(5)]
SOLVER_JOBS = ("t351", "t359")
FILES = {"t402": ["t402.md"], "t441a": ["t441a_controls.md", "t441a.md"], "t392": ["t392.md"], "t394": ["t394.md"],
         "t398": ["t398.md"], "t411": ["t411.md"], "t443": ["t443.md"], "t360": ["t360.md"], "t351": ["t351/t351.md"],
         "t359": ["t359.md"]}
COMMITTED = {"t402": "t402", "t441a": "t441", "t392": "t392", "t394": "t394", "t398": "t398", "t411": "t411", "t443": "t443",
             "t360": "", "t351": "t351", "t359": ""}
ORDER = [("F426", "t402"), ("F525", "t441a"), ("F408", "t392"), ("F412", "t394"), ("F413", "t394"), ("F421", "t398"),
         ("F435", "t411"), ("F519", "t443"), ("F364", "t360"), ("F362", "t351"), ("F363", "t359")]


def one(pattern, text):
    m = re.search(pattern, text, flags=re.M)
    if not m: raise SystemExit(f"no match: {pattern}")
    return m.groups() if len(m.groups()) > 1 else m[1]


def rows(text, first):
    return [[c.strip() for c in l.strip("|").split("|")] for l in text.splitlines() if re.match(rf"\| (?:{first}) \|", l)]


def f426(t):
    calls, vals = {}, {}
    for g, n, k, v in (r for r in rows(t, "Languages without final forms|Gibberish samples[^|]*|Timm & Schinner generator|Naibbe verbose cipher|Latin with dyslexic-style errors") if len(r) == 4):
        calls[g] = v; vals[g] = f"{k} of {n} at or above V"
    calls["positive control"], calls["sanity"] = one(r"above the median\): (\w+)\.", t), one(r"own symbol\): \S+ \((\w+)\)", t)
    vals["V"] = one(r"\(V = ([\d.]+)\)", t); vals["median and top five"] = one(r"^Languages without final forms \(\d+\): (.*)\.$", t)
    vals["Greek"] = one(r"\| Greek \(final sigma\) \| ([\d.]+)", t); vals["Hebrew"] = one(r"\| Hebrew [^|]*\| ([\d.]+)", t)
    vals["sanity"] = one(r"own symbol\): (\S+)", t)
    return calls, vals


def f525(t):
    calls = {f"{k} verdict": v for k, v in re.findall(r"^(ZL|IT2a): .*Reaching: [^.]*(?:\.\d[^.]*)*\. (.*)\.$", t, flags=re.M)}
    calls["overall"] = one(r"^Verdict: (.*)\.$", t); calls["sanity"] = one(r"bar \+\.03 each: (\w+)", t)
    vals = {f"{k} V, T, reaching": v for k, v in re.findall(r"^(ZL|IT2a): (V = .*Reaching: .*?)\. ", t, flags=re.M)}
    vals["Korean blocks positional MF, TPK"] = " / ".join(rows(t, "Korean syllable blocks, positional final jamo")[0][3:5])
    return calls, vals


def f408(t):
    calls, vals = {}, {}
    for mode, f1, f3, _, q, mx, mm, c in (r for r in rows(t, "full|core") if len(r) == 8):
        calls[f"{mode} control"] = c; vals[f"{mode} own first / top 3"] = f"{f1} / {f3}"
    return calls, vals


def f412(t):
    low, lang, high, call = one(r"^Part 1: at k = 15 the lowest language median is ([\d.]+) \(([^)]+)\); highest Voynich cell ([\d.]+)\. Merged consonants (.*) the Voynich's h2\.$", t)
    return {"Part 1": call}, {"lowest median h2": f"{low} ({lang})", "highest Voynich h2": high}


def f413(t):
    calls, vals = {}, {}
    for mod, mode, f1, f3, q, mx, mm, c in rows(t, "H|M"):
        calls[f"{mod} {mode} control"] = c; vals[f"{mod} {mode}"] = f"first {f1}, top 3 {f3}, q95 {q}, max {mx}, margin {mm}"
    for cell in one(r"Part 2: (A midline.*)\.$", t).split("; "):
        k, v = cell.split(": "); calls[k] = v
    for cell, var, a, x, b, y, *_ in (r for r in rows(t, "(?:ZL|IT) [AB]") if len(r) == 8):
        if var in ("midline", "core"): vals[f"{cell} {var}"] = f"{a} {x}, {b} {y}"
    return calls, vals


def f421(t):
    kept, total, c = one(r"within \.05 of plain in (\d+)/(\d+) \((\w+)\)", t)
    return ({"control": c, "verdict": one(r"^Verdict: (.*)\.$", t)},
            {"kept": f"{kept} of {total}", "fit forward": one(r"^Fit forward \(\d+\): (.*)\.$", t),
             "fit backwards": one(r"^Fit backwards \(\d+\): (.*)\.$", t)})


def f435(t):
    n, of, c = one(r"True language first in (\d+) of (\d+) \((\w+)\)", t)
    calls, vals = {"control": c}, {"control": f"{n} of {of}", "bar": one(r"median true-language D = ([\d.]+)\.", t)}
    for k, v, d in re.findall(r"^- (\w+ key, [AB]): (.*) \((ZL .*)\)\.$", t, flags=re.M):
        calls[k] = v; vals[k] = d
    return calls, vals


def f519(t):
    low, plant, c = one(r"^Lowest natural R ([\d.]+); strong plant ([\d.]+): controls (\w+)", t)
    calls = {"controls": c, "verdict": one(r"^Verdict: (.*)\.$", t)}
    vals = {"lowest natural R": low, "strong plant R": plant}
    for r in rows(t, "ZL|IT2a"):
        calls[f"{r[0]} reading"] = r[-1]; vals[f"{r[0]} R"] = r[4]
    return calls, vals


def f364(t):
    mean = one(r"pairs, mean ([\d.]+)", t)
    c = float(rows(t, "Arabic control[^|]*")[0][3]); v = float(rows(t, "Voynich B, 200 merges")[0][3])
    calls = {"starts agree (>= .8)": "yes" if float(mean) >= .8 else "no", "starts agree under .5": "yes" if float(mean) < .5 else "no",
             "ratio test": "pass" if v >= c / 2 else "fail", "verdict": one(r"^- Verdict: (.*)$", t)}
    return calls, {"mean agreement": mean, "Voynich ratio": f"{v:.2f}", "control ratio": f"{c:.2f}"}


def f362(t):
    layout, m, lang, share, rival = one(r"Best: (\w) (\d+) merges (\w+), share ([\d.]+); next language in that layout and setting (-?[\d.]+)\.", t)
    n, of = one(r"Solvable controls: (\d+) of (\d+)\.", t)
    vals = {"best": f"{layout} {m} {lang} {share}, next {rival}", "solvable controls": f"{n} of {of}"}
    for r in rows(t, "A|B"):
        if r[2] == "Arabic": vals[f"Arabic {r[0]} {r[1]} gain, control, share"] = ", ".join(r[3:6])
    vals["Arabic control recovered, 100 / 200 merges (solvable >= 60%)"] = " / ".join(next(r for r in rows(t, "Arabic") if len(r) == 3)[1:])
    vals["Turkish control recovered, 100 / 200 merges"] = " / ".join(next(r for r in rows(t, "Turkish") if len(r) == 3)[1:])
    return {"verdict": one(r"Verdict: (.*)$", t)}, vals


def f363(t):
    mean, gen = one(r"Voynich B mean gain (\S+); generated texts (.*)\. Verdict", t)
    return {"verdict": one(r"Voynich B mean gain .*Verdict: (.*)$", t)}, {"Voynich B mean gain": mean, "generated gains": gen}


PARSE = dict(F426=f426, F525=f525, F408=f408, F412=f412, F413=f413, F421=f421, F435=f435, F519=f519, F364=f364, F362=f362, F363=f363)


def committed(job, name):
    return ROOT / "results" / COMMITTED[job] / name


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if __name__ == "__main__":
    work, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    recs = sorted((json.loads(p.read_text()) for p in work.glob("runs/*/*.json") if p.name.endswith((".run.json", ".controls.json", ".score.json", ".voynich.json", ".control.json"))),
                  key=lambda r: ([j for _, j in ORDER].index(r["job"]), r["label"], r["phase"]))
    (out / "runs.tsv").write_text("job\tlabel\tphase\texit\tseconds\tsha256 of output\tcommand\n" + "".join(
        f"{r['job']}\t{r['label']}\t{r['phase']}\t{r['exit']}\t{r['seconds']}\t{r['sha256']}\t{r['command']}\n" for r in recs), encoding="utf-8")

    repl = ["## Replay and byte check\n", "| File | Old reader = committed | Fixed seed 0 twice identical | Fixed seeds that differ from seed 0 |", "|---|---|---|---|"]
    for job, names in FILES.items():
        for name in names:
            path = {label: work / "runs" / label / name for label in ["old", "fixed_s0b", *SEEDS]}
            if not path["old"].exists() or not path["fixed_s0"].exists(): continue
            differ = [s[-1] for s in SEEDS[1:] if path[s].exists() and sha(path[s]) != sha(path["fixed_s0"])]
            run_seeds = "one seed" if job in SOLVER_JOBS else (", ".join(differ) or "none")
            repl.append(f"| {name} | {'byte-identical' if sha(path['old']) == sha(committed(job, Path(name).name)) else 'differs'} | "
                        f"{'yes' if sha(path['fixed_s0']) == sha(path['fixed_s0b']) else 'NO'} | {run_seeds} |")
            for label, dest in [("old", "old"), ("fixed_s0", "fixed")] + [(f"fixed_s{k}", f"fixed_s{k}") for k in differ]:
                (out / dest).mkdir(parents=True, exist_ok=True); shutil.copyfile(path[label], out / dest / Path(name).name)
    for label, dest in (("old", "old"), ("fixed_s0", "fixed")):
        od = work / "runs" / label / "t351"
        if od.exists():
            (out / dest / "t351_rows.jsonl").write_text("".join(
                l + "\n" for f in ("control.jsonl", "voynich.jsonl") for l in (od / f).read_text(encoding="utf-8").splitlines()
                if json.loads(l)["lang"] in ("Arabic", "Turkish")), encoding="utf-8")

    calls_md = ["\n## Calls\n", "| Finding | Call | Committed | Old reader | Fixed reader | Changed |", "|---|---|---|---|---|---|"]
    vals_md = ["\n## Deciding values\n", "| Finding | Value | Committed | Old reader | Fixed reader, seed 0 |", "|---|---|---|---|---|"]
    status = {}
    for fid, job in ORDER:
        name = FILES[job][-1]
        labels = ["fixed_s0"] if job in SOLVER_JOBS else SEEDS
        if not all((work / "runs" / l / name).exists() for l in ["old", *labels]):
            status[fid] = "not rerun"; continue
        read = lambda p: PARSE[fid](p.read_text(encoding="utf-8"))
        com, old = read(committed(job, Path(name).name)), read(work / "runs/old" / name)
        fixed = [read(work / "runs" / l / name) for l in labels]
        replay_ok = com == old
        changed_at = []
        for k in dict.fromkeys([*com[0], *fixed[0][0]]):
            seen = [f[0].get(k, "absent") for f in fixed]
            hits = sum(s != com[0].get(k, "absent") for s in seen)
            changed_at.append(hits / len(seen))
            shown = seen[0] if len(set(seen)) == 1 else " / ".join(seen)
            mark = "no" if not hits else "yes" if hits == len(seen) else f"{hits} of {len(seen)} seeds"
            calls_md.append(f"| {fid} | {k} | {com[0].get(k, 'absent')} | {old[0].get(k, 'absent')} | {shown} | {mark} |")
        for k in dict.fromkeys([*com[1], *fixed[0][1]]):
            vals_md.append(f"| {fid} | {k} | {com[1].get(k, 'absent')} | {old[1].get(k, 'absent')} | {fixed[0][1].get(k, 'absent')} |".replace("\n", " "))
        status[fid] = ("abstain: replay differs" if not replay_ok else
                       "changed" if max(changed_at) == 1 else "unstable" if max(changed_at) > 0 else "unchanged")

    control = "Positive control: pass." in (out / "control.md").read_text(encoding="utf-8")
    seen = set(status.values())
    verdict = ("control-failed" if not control else "supported" if "changed" in seen else "mixed" if "unstable" in seen else
               "refuted" if seen == {"unchanged"} else "undecided")
    top = ["\n## Later users of T402's table (descriptive)\n", "| Committed table | V | Fixed-reader top language | Margin |", "|---|---:|---:|---:|"]
    fixed_t402 = work / "runs/fixed_s0/t402.md"
    if fixed_t402.exists():
        best = float(one(r"highest \S+ ([\d.]*\d)", fixed_t402.read_text(encoding="utf-8")))
        for p in sorted((ROOT / "results").rglob("t402.md")):
            if "t1770" in p.relative_to(ROOT).parts: continue
            m = re.search(r"\(V = ([\d.]+)\)", p.read_text(encoding="utf-8"))
            if m: top.append(f"| {p.relative_to(ROOT)} | {m[1]} | {best:.3f} | {float(m[1]) - best:.3f} |")
    head = ["# T1770 score\n", "| Finding | Outcome |", "|---|---|"] + [f"| {k} | {v} |" for k, v in status.items()]
    head.append(f"\nPositive control: {'pass' if control else 'FAIL'}. Verdict under the plan's rule: **{verdict}**.\n")
    (out / "score.md").write_text("\n".join(head + repl + calls_md + vals_md + top) + "\n", encoding="utf-8")
    print("\n".join(head))
