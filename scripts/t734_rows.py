"""Run one historical panel job at a time. Restart at the first unfinished job."""
from contextlib import redirect_stdout, redirect_stderr
import os
from pathlib import Path
import re
import shutil
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t646_run as base

ROOT = Path(__file__).resolve().parents[1] / "results/t734"
JOBS = [key for key in (*base.SCRIPTS, *base.CALLS) if key not in ("t643", "t636")]


def join_line(line):
    locus = re.match(r"^<[^>]+\.\d+,[^>]+>", line)
    if not locus:
        return line
    start = locus.end()
    return line[:start] + re.sub(r"<[^>]*>|,", lambda m: "" if m[0] == "," else m[0], line[start:])


def joined_file(source, target):
    target.write_text("".join(map(join_line, source.read_text().splitlines(keepends=True))))


def protect(roots):
    def audit(event, args):
        if event == "exec":
            filename = args[0].co_filename
            if filename.startswith("<"):
                return
            path = Path(filename).resolve()
            if any(root in path.parents for root in roots):
                raise ValueError("input data cannot be run as code")
    sys.addaudithook(audit)


def normalize(out):
    for path in out.iterdir():
        if path.suffix in (".md", ".out") and path.stat().st_size:
            original = path.read_text()
            rendered = "\n".join(s.rstrip() for s in original.rstrip().splitlines())+"\n"
            if original != rendered:
                path.write_text(rendered)


def run(job, original):
    out = ROOT / "all" / job
    out.mkdir(parents=True, exist_ok=True)
    if job == "t630":
        folder = out.parent / "zl"
        folder.mkdir(exist_ok=True)
        shutil.copyfile(ROOT.parent / "t630/repro.json", folder / "repro.json")
    with TemporaryDirectory(dir=out) as folder:
        source = Path(folder) / "source.txt"
        target = Path(folder) / "GC-joined.txt"
        base.gc_file(original[4], source, inside=job == "t358")
        joined_file(source, target)
        sys.argv = original[:5]
        with (out / f"{job}.out").open("w") as stdout, (out / "stderr.log").open("w") as stderr:
            with redirect_stdout(stdout), redirect_stderr(stderr):
                base.child(job, "GC", target, out)
    normalize(out)
    (out / "done").write_text("ok\n")


def main():
    original = sys.argv[:]
    for required in ("control.md", "archive.md"):
        if not (ROOT / required).is_file():
            raise ValueError("original control absent")
    if original[5] != "all":
        raise ValueError("expected all and optional list of job names")
    jobs = original[6:] or JOBS
    if set(jobs)-set(JOBS):
        raise ValueError("unknown job")
    protect([Path(p).resolve() for p in [original[1], original[2], original[4]]])
    for i, job in enumerate(jobs):
        if not (ROOT / "all" / job / "done").exists():
            print("Starting", job, flush=True)
            run(job, original)
            print("Finished", job, flush=True)
            if jobs[i+1:]:
                os.execv(sys.executable, [sys.executable, "-I", "-B", *original[:6], *jobs[i+1:]])
            break


if __name__ == "__main__":
    main()
