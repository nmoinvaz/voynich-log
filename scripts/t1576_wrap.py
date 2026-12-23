"""Build a V0 or V1 tree and run the five producers in it.

Usage: t1576_wrap.py WORK SEED VARIANT STEP[,STEP...]
VARIANT is V0 or V1. STEP is build, t294, t365, t679, t782, t789, x679, x782, x789 or probe679.
probe679 runs T679 with the T658 column put back as archived.
Producer outputs go to WORK/VARIANT/out, timings and exit codes to WORK/VARIANT/exits.csv.
"""
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
sys.path.insert(0, str(HERE))
import t1576_v1 as v1  # noqa: E402

HOME = Path.home()
DL = HOME / "Source/voynich-log/dl"
RESEARCH = HOME / "Source/voynich-research"
COPIED = ("t658", "t679", "t782", "t789")
PY = str(HOME / ".local/bin/python3.14")


def overlay(source, target, real):
    """Link every entry of source into target, except along the path to the one real file."""
    target.mkdir()
    for entry in source.iterdir():
        if entry.name != real[0]:
            (target / entry.name).symlink_to(entry)
    if len(real) > 1:
        overlay(source / real[0], target / real[0], real[1:])


def t658_counts(tree):
    args = [".", str(tree / "dl/bible"), str(tree / "scripts"), str(tree / "dl")]
    run(tree, "V1", 0, "t658-counts", "main", "t1576_t658.py", args, "t658_loader.txt")
    text = (tree / "out/t658_loader.txt").read_text(encoding="utf-8")
    return {line.split()[0]: line.split()[1:] for line in text.splitlines()}


def set_t658_column(tree, counts):
    path = tree / "results/t658/tables.md"
    head, sep, tail = path.read_text(encoding="utf-8").partition("## Replications")
    names = {(v[1], v[2]): k for k, v in counts.items()}
    lines, changed = tail.split("\n"), []
    for i, line in enumerate(lines):
        if "| excess |" not in line:
            continue
        cells = line.split("|")
        key = names[(cells[1].strip(), cells[2].strip())]
        old, new = cells[4].strip(), counts[key][0]
        cells[4] = f" {new} "
        lines[i] = "|".join(cells)
        changed.append((key, old, new))
    if len(changed) != 7:
        raise SystemExit("T658 table layout differs")
    path.write_text(head + sep + "\n".join(lines), encoding="utf-8")
    (tree / "out/t658_counts.csv").write_text(
        "pair,archived,variant\n" + "".join(f"{k},{a},{b}\n" for k, a, b in changed))


def build(tree, variant):
    if tree.exists():
        raise SystemExit(f"{tree} exists")
    tree.mkdir(parents=True)
    (tree / "out").mkdir()
    (tree / "logs").mkdir()
    shutil.copytree(REPO / "scripts", tree / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    (tree / "results").mkdir()
    for entry in (REPO / "results").iterdir():
        if entry.name in COPIED:
            shutil.copytree(entry, tree / "results" / entry.name)
        else:
            (tree / "results" / entry.name).symlink_to(entry)
    for pattern in ("t679/tables.md", "t782/*.json", "t782/*.log", "t782/done.*", "t782/tables.md",
                    "t789/*.json", "t789/tables.md"):
        for path in (tree / "results").glob(pattern):
            path.unlink()
    overlay(RESEARCH, tree / "research", ("voynich_20261028", "data", "ZL3b-n.txt"))
    overlay(DL, tree / "dl", ("ivtff", "ZL3b-n.txt"))
    source = DL / "ivtff/ZL3b-n.txt"
    for name, digest in (("IT2a", v1.IT2A_SHA), ("GC2a", v1.GC2A_SHA)):
        if v1.sha((DL / f"ivtff/{name}-n.txt").read_bytes()) != digest:
            raise SystemExit(f"{name} digest differs")
    data = v1.build(source)[0] if variant == "V1" else source.read_bytes()
    if variant == "V0" and v1.sha(data) != v1.V0_SHA:
        raise SystemExit("V0 digest differs")
    for target in ("research/voynich_20261028/data/ZL3b-n.txt", "dl/ivtff/ZL3b-n.txt"):
        (tree / target).write_bytes(data)
    (tree / "out/input.csv").write_text(f"variant,sha256\n{variant},{v1.sha(data)}\n")
    if variant == "V1":
        set_t658_column(tree, t658_counts(tree))


def child_python(args, seed, tree, **kw):
    env = {"HOME": str(HOME), "PATH": "/opt/homebrew/bin:/usr/bin:/bin", "LANG": "en_US.UTF-8",
           "PYTHONHASHSEED": str(seed), "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1",
           "VECLIB_MAXIMUM_THREADS": "1"}
    cmd = ["nice", "-n", "10", "uv", "run", "-q", "--no-project", "--python", PY, "--with", "numpy",
           "python", "-P", "-s", "-B", *args]
    if not kw:
        kw = {"capture_output": True}
    done = subprocess.run(cmd, env=env, cwd=tree / "research", **kw)
    if done.returncode and kw.get("capture_output"):
        raise SystemExit(done.stderr.decode())
    return done


def run(tree, variant, seed, label, mode, script, args, stdout_name=None):
    forbidden = v1.V0_SHA if variant == "V1" else "-"
    out = tree / ("out/" + stdout_name if stdout_name else f"logs/{label}.out")
    out.parent.mkdir(parents=True, exist_ok=True)
    start = time.time()
    with open(out, "wb") as o, open(tree / f"logs/{label}.err", "wb") as e:
        done = child_python([str(tree / "scripts/t1576_child.py"), str(tree / f"logs/{label}.open"), forbidden,
                             mode, str(tree / "scripts" / script), *args], seed, tree, stdout=o, stderr=e)
    line = f"{variant},{seed},{label},{done.returncode},{time.time() - start:.1f}\n"
    with open(tree / "exits.csv", "a") as f:
        f.write(line)
    print(line, end="", flush=True)
    if done.returncode:
        sys.stderr.write((tree / f"logs/{label}.err").read_text(errors="replace")[-3000:])
        raise SystemExit(f"{label} failed")


def step(tree, variant, seed, name):
    base = [".", str(tree / "dl/bible")]
    dl = str(tree / "dl")
    scripts = str(tree / "scripts")
    if name == "build":
        build(tree, variant)
    elif name == "t294":
        run(tree, variant, seed, name, "main", "t294_catchwords.py", ["."], "t294.md")
    elif name == "t365":
        work = tree / "work365"
        work.mkdir(exist_ok=True)
        run(tree, variant, seed, name, "main", "t365_paragraph_formulas.py", [*base, str(work), dl], "t365.md")
    elif name == "t679":
        run(tree, variant, seed, name, "main", "t679_pairs.py", [*base, scripts, dl], "t679.md")
    elif name == "t782":
        out = tree / "results/t782"
        phases = ["fixture"] + [f"{p} {r}" for p in ("gate", "score", "fa") for r in ("ZL3b", "IT2a")] + ["report"]
        for phase in phases:
            tag = phase.replace(" ", "_")
            run(tree, variant, seed, f"f874-{tag}", "main", "t782_plant.py",
                [*base, scripts, dl, str(out), *phase.split()], f"f874-{tag}.log")
        (tree / "out/t782").mkdir()
        for path in [*out.glob("*.json"), out / "tables.md"]:
            shutil.copyfile(path, tree / "out/t782" / path.name)
    elif name == "t789":
        run(tree, variant, seed, name, "main", "t789_pairs.py", [*base, scripts, dl])
        shutil.copytree(tree / "results/t789", tree / "out/t789", ignore=shutil.ignore_patterns("*.md.orig", "plan.md", "README.md"))
    elif name == "x679":
        path = tree / "scripts/t679_pairs.py"
        text = path.read_text(encoding="utf-8")
        edits = (("range(1, 21)", "range(1, 1001)"), ('flags["clean"] > 1 or flags["plant"] < 18',
                 'flags["clean"] > 50 or flags["plant"] < 900'), ("/20, planted", "/1000, planted"),
                 ("{flags['plant']}/20", "{flags['plant']}/1000"), ("flags['single']}/20", "flags['single']}/1000"))
        for old, new in edits:
            if text.count(old) != 1:
                raise SystemExit(f"edit does not apply once: {old}")
            text = text.replace(old, new)
        (tree / "scripts/t1576_t679_x1000.py").write_text(text, encoding="utf-8")
        run(tree, variant, seed, name, "main", "t1576_t679_x1000.py", [*base, scripts, dl], "x679.md")
    elif name == "x782":
        for reading in ("ZL3b", "IT2a"):
            run(tree, variant, seed, f"x782-{reading}", "gate1000", "t782_plant.py",
                [*base, scripts, dl, str(tree / "out/x782"), reading])
    elif name == "x789":
        run(tree, variant, seed, name, "pairs1000", "t789_pairs.py", [*base, scripts, dl])
        (tree / "out/x789").mkdir()
        for path in (tree / "results/t789").glob("[abc]-*.json"):
            shutil.copyfile(path, tree / "out/x789" / path.name)
    elif name == "probe679":
        shutil.copyfile(REPO / "results/t658/tables.md", tree / "results/t658/tables.md")
        run(tree, variant, seed, name, "main", "t679_pairs.py", [*base, scripts, dl], "probe679.md")
    else:
        raise SystemExit(f"unknown step {name}")


if __name__ == "__main__":
    work, seed, variant, steps = Path(sys.argv[1]).resolve(), int(sys.argv[2]), sys.argv[3], sys.argv[4].split(",")
    for name in steps:
        step(work / variant, variant, seed, name)
