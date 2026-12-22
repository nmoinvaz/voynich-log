"""T822: run five producers unedited on ZL3b with the first (V0) or second (V1) bracket branches.

Usage:
  t822_wrap.py tree  V0|V1 WORK              build the overlay tree
  t822_wrap.py step  V0|V1 WORK STEP [READING]  run one producer step, output to WORK/V/out/STEP
Steps: f296 f373 f763 f874-fixture f874-gate f874-score f874-fa f874-report f880
"""
import hashlib
import os
import re
import runpy
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE.parent
RESEARCH = Path.home() / "Source/voynich-research"
DL = LOG.parent.parent / "voynich-log/dl"
if not DL.exists():
    DL = Path.home() / "Source/voynich-log/dl"
PY = [str(Path.home() / ".local/bin/python3.14")]
ZL = "ZL3b-n.txt"
V0_SHA = "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"
V1_SHA = "3258d9176bf04dc1b1d8b3f7d25df39bba3f128e95336c0830ac0e03ba71e3e8"
ENV = dict(os.environ, PYTHONHASHSEED="0", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
           VECLIB_MAXIMUM_THREADS="1")
OWN = {"t679", "t658", "t782", "t789", "t294.md", "t365.md"}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def zl_bytes(variant):
    src = (RESEARCH / "voynich_20261028/data" / ZL).read_bytes()
    assert sha(src) == V0_SHA, "source ZL3b changed"
    if variant == "V0":
        return src
    sys.path.insert(0, str(HERE))
    import t813_variants as V
    data, edits = V.transform(src, second=True, barrier=None)
    assert edits == 817 and sha(data) == V1_SHA, "V1 builder drifted"
    return data


def overlay(src, dst, path, blob):
    """Mirror src into dst with symlinks, except one file at the relative path, written as a real file."""
    dst.mkdir(parents=True, exist_ok=True)
    first, *rest = path
    for child in sorted(src.iterdir()):
        if child.name == first:
            continue
        (dst / child.name).symlink_to(child)
    if rest:
        overlay(src / first, dst / first, rest, blob)
    else:
        (dst / first).write_bytes(blob)


def build(variant, work):
    top = Path(work) / variant
    if top.exists():
        raise SystemExit(f"{top} exists; move it to the Trash first")
    blob = zl_bytes(variant)
    overlay(RESEARCH, top / "repo", ["voynich_20261028", "data", ZL], blob)
    overlay(DL, top / "dl", ["ivtff", ZL], blob)
    tree = top / "tree"
    shutil.copytree(HERE, tree / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
    res = tree / "results"
    res.mkdir(parents=True)
    for child in sorted((LOG / "results").iterdir()):
        if child.name in OWN:
            continue
        (res / child.name).symlink_to(child)
    for name in ("t679", "t658", "t782", "t789"):
        (res / name).mkdir()
    for name in ("plan.md", "tables.md", "controls.md", "amendment.md", "README.md"):
        shutil.copy2(LOG / "results/t658" / name, res / "t658" / name)
    if variant == "V1":
        t658_counts(top)
    (top / "out").mkdir()
    extras(top)
    return top


SUBS = {
    "t679_pairs.py": ("t679_pairs_x1000.py", [
        ("for i in range(1, 21):", "for i in range(1, 1001):"),
        ("{flags['single']}/20", "{flags['single']}/1000"),
        ("clean {flags['clean']}/20, planted {flags['plant']}/20", "clean {flags['clean']}/1000, planted {flags['plant']}/1000"),
        ('flags["clean"] > 1 or flags["plant"] < 18', 'flags["clean"] > 50 or flags["plant"] < 900')]),
    "t789_pairs.py": ("t789_pairs_x1000.py", [
        ("import t782_plant as old", "import t782_plant_x1000 as old"),
        ('out = root/"t789"', 'out = root/"t789x"'),
        ('if key == "a":\n                reproduce(name, gate, scores, fault)', 'if False:\n                reproduce(name, gate, scores, fault)')]),
    "t782_plant.py": ("t782_plant_x1000.py", [("TRIALS = 20\n", "TRIALS = 1000\n")]),
}


def extras(top):
    for src, (dst, subs) in SUBS.items():
        text = (top / "tree/scripts" / src).read_text()
        for old, new in subs:
            assert text.count(old) == 1, (src, old)
            text = text.replace(old, new)
        (top / "tree/scripts" / dst).write_text(text)
    for name in ("t782x", "t789x"):
        (top / "tree/results" / name).mkdir(exist_ok=True)


def t658_counts(top):
    sys.path.insert(0, str(top / "tree/scripts"))
    sys.argv = ["t822", ".", str(top / "dl/bible"), str(top / "tree/scripts"), str(top / "dl")]
    os.chdir(top / "repo")
    import t658_screen as S
    paras = S.load(top / "repo/voynich_20261028/data" / ZL, False)
    total = {}
    for p in paras:
        for pair in zip(p, p[1:]):
            total["".join(pair)] = total.get("".join(pair), 0) + 1
    table = top / "tree/results/t658/tables.md"
    head, tail = table.read_text().split("## Replications")
    lines, changes = [], []
    for line in tail.split("\n"):
        if "| excess |" in line:
            cells = line.split("|")
            key = S.CODE[cells[1].strip()] + S.CODE[cells[2].strip()]
            old = cells[4].strip()
            cells[4] = cells[4].replace(old, str(total[key]))
            changes.append(f"{key},{old},{total[key]}")
            line = "|".join(cells)
        lines.append(line)
    table.write_text(head + "## Replications" + "\n".join(lines))
    (top / "t658_zl3b_counts.csv").write_text("pair,v0,v1\n" + "\n".join(changes) + "\n")
    assert len(changes) == 7


def cmd_for(finding, tree, repo, dl, reading):
    s = str(tree / "scripts")
    sc = lambda n: str(tree / "scripts" / n)
    out = tree / "results/t782"
    return {
        "f296": ([sc("t294_catchwords.py"), "."], "stdout"),
        "f373": ([sc("t365_paragraph_formulas.py"), ".", str(dl / "bible"), s, str(dl)], "stdout"),
        "f763": ([sc("t679_pairs.py"), ".", str(dl / "bible"), s, str(dl)], "stdout"),
        "f874-fixture": ([sc("t782_plant.py"), ".", str(dl / "bible"), s, str(dl), str(out), "fixture"], "stdout"),
        "f874-gate": ([sc("t782_plant.py"), ".", str(dl / "bible"), s, str(dl), str(out), "gate", reading], "stdout"),
        "f874-score": ([sc("t782_plant.py"), ".", str(dl / "bible"), s, str(dl), str(out), "score", reading], "stdout"),
        "f874-fa": ([sc("t782_plant.py"), ".", str(dl / "bible"), s, str(dl), str(out), "fa", reading], "stdout"),
        "f874-report": ([sc("t782_plant.py"), ".", str(dl / "bible"), s, str(dl), str(out), "report"], "stdout"),
        "f763x": ([sc("t679_pairs_x1000.py"), ".", str(dl / "bible"), s, str(dl)], "stdout"),
        "f874x-gate": ([sc("t782_plant_x1000.py"), ".", str(dl / "bible"), s, str(dl), str(tree / "results/t782x"), "gate", reading], "stdout"),
        "f880x": ([sc("t789_pairs_x1000.py"), ".", str(dl / "bible"), s, str(dl)], "stdout"),
        "f880": ([sc("t789_pairs.py"), ".", str(dl / "bible"), s, str(dl)], "stdout"),
    }[finding]


def step(variant, work, finding, reading):
    top = Path(work) / variant
    tree, repo, dl = top / "tree", top / "repo", top / "dl"
    argv, _ = cmd_for(finding, tree, repo, dl, reading)
    tag = finding + (f"_{reading}" if reading else "")
    log = top / "out" / f"{tag}.log"
    reads = top / "out" / f"{tag}.reads"
    cmd = ["nice", "-n", "10", "uv", "run", "-q", "--no-project", "--python", PY[0], "--with", "numpy",
           "python", "-P", "-s", "-B", str(Path(__file__).resolve()), "shim", str(reads)] + argv
    with log.open("wb") as f:
        r = subprocess.run(cmd, cwd=repo, env=ENV, stdout=f, stderr=subprocess.STDOUT)
    paths = reads.read_text().split("\n") if reads.exists() else []
    stale = [p for p in paths if p and Path(p).is_file() and Path(p).stat().st_size == 411671
             and sha(Path(p).read_bytes()) == V0_SHA and variant == "V1"]
    (top / "out" / f"{tag}.exit").write_text(f"{r.returncode}\n")
    if stale:
        print("V0 bytes read under V1:", stale)
        return 3
    return r.returncode


def shim(reads, argv):
    seen = set()

    def hook(event, args):
        if event == "open" and isinstance(args[0], str) and args[1] in (None, "r", "rb", "rt", "r+"):
            seen.add(os.path.realpath(args[0]))

    sys.addaudithook(hook)
    sys.argv = argv
    code = 0
    try:
        runpy.run_path(argv[0], run_name="__main__")
    except SystemExit as e:
        code = e.code if isinstance(e.code, int) else 1
        if not isinstance(e.code, int) and e.code is not None:
            print(e.code, file=sys.stderr)
    finally:
        Path(reads).write_text("\n".join(sorted(seen)))
    sys.exit(code)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "shim":
        shim(a[1], a[2:])
    elif a[0] == "tree":
        print(build(a[1], a[2]))
    elif a[0] == "extras":
        extras(Path(a[2]) / a[1])
    elif a[0] == "step":
        sys.exit(step(a[1], a[2], a[3], a[4] if len(a) > 4 else ""))
