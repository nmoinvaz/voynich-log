"""T1770 reruns: each committed script through the reader wrapper, old reader and fixed reader.
Usage: t1770_run.py REPO BIBLES WORK DL OUTDIR {plain|solver}
Every run writes under WORK/runs/LABEL; a finished job is not run again. Stops at the first nonzero exit."""
import hashlib, json, os, subprocess, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PLAIN = (("t402", "t402_end_lock", (("t402.md", ()),)),
         ("t441a", "t441a_designed_scripts", (("t441a_controls.md", ("controls",)), ("t441a.md", ("score",)))),
         ("t392", "t392_cv_language", (("t392.md", ()),)),
         ("t394", "t394_vowels_fixed", (("t394.md", ()),)),
         ("t398", "t398_backwards_vowels", (("t398.md", ()),)),
         ("t411", "t411_phonetic", (("t411.md", ()),)),
         ("t443", "t443_duration_budget", (("t443.md", ()),)),
         ("t360", "t360_arabic_read", (("t360.md", ()),)))
RERUN_LANGS = {"Arabic", "Turkish"}
LABELS = (("old", "old", 0),) + tuple((f"fixed_s{k}", "fixed", k) for k in range(5)) + (("fixed_s0b", "fixed", 0),)
SOLVER_LABELS = (("old", "old", 0), ("fixed_s0", "fixed", 0), ("fixed_s0b", "fixed", 0))
STOP = threading.Event()


def shown(text, work):
    return text.replace(str(work), "<scratch>").replace(str(Path.home()), "~")


def seed_t351(od):
    od.mkdir(parents=True, exist_ok=True)
    for name in ("control.jsonl", "voynich.jsonl"):
        if not (od / name).exists():
            rows = (ROOT / "results/t351" / name).read_text(encoding="utf-8").splitlines()
            (od / name).write_text("".join(r + "\n" for r in rows if json.loads(r)["lang"] not in RERUN_LANGS), encoding="utf-8")


def run(job, label, mode, seed, script, out_name, extra, work):
    d = work / "runs" / label; d.mkdir(parents=True, exist_ok=True)
    mark = d / f"{job}.{out_name.replace('/', '_')}.{'-'.join(extra) or 'run'}.json"
    if mark.exists() or STOP.is_set(): return
    out = d / out_name
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VOYNICH_", "T351_", "PYTHON"))}
    env["PYTHONHASHSEED"] = str(seed)
    if job in ("t351", "t359"): env["VOYNICH_ANNEAL"] = str(ROOT / "solver/target/release/anneal")
    if job == "t351": seed_t351(out); args = [str(out), "2", *extra]
    elif job == "t359": args = [str(out), "2"]
    else: args = [str(out), *extra]
    cmd = ["nice", "-n", "10", sys.executable, "-B", "-s", "scripts/t1770_reader.py", mode, f"scripts/{script}.py", *ARGS, *args]
    start = time.time()
    with open(d / f"{job}{'-' + extra[0] if extra else ''}.log", "w", encoding="utf-8") as log:
        code = subprocess.run(cmd, cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT).returncode
    secs = time.time() - start
    result = out / "t351.md" if job == "t351" else out
    sha = hashlib.sha256(result.read_bytes()).hexdigest() if code == 0 else ""
    words = ["PYTHONHASHSEED=" + str(seed)] + (["VOYNICH_ANNEAL=solver/target/release/anneal"] if "VOYNICH_ANNEAL" in env else [])
    words += ["python3.14" if c == sys.executable else c for c in cmd]
    rec = dict(job=job, label=label, phase="-".join(extra), command=shown(" ".join(words), work), exit=code, seconds=round(secs), sha256=sha)
    print(f"{job} {label} {'-'.join(extra)}: exit {code}, {secs:.0f} s", flush=True)
    if code: STOP.set(); return
    mark.write_text(json.dumps(rec), encoding="utf-8")


if __name__ == "__main__":
    repo, bib, work, dl, outdir, phase = sys.argv[1:7]
    work, outdir = Path(work).resolve(), Path(outdir).resolve()
    ARGS = [repo, bib, str(work), dl]
    if phase == "plain":
        jobs = [(j, label, mode, seed, script, name, extra, work)
                for label, mode, seed in LABELS for j, script, outs in PLAIN for name, extra in outs]
        with ThreadPoolExecutor(2) as ex:
            for f in [ex.submit(run, *j) for j in jobs]: f.result()
    else:
        for label, mode, seed in SOLVER_LABELS:
            for extra in (("control",), ("voynich",)): run("t351", label, mode, seed, "t351_chunk_solve", "t351", extra, work)
            run("t359", label, mode, seed, "t359_arabic_check", "t359.md", (), work)
    sys.exit(1 if STOP.is_set() else 0)
