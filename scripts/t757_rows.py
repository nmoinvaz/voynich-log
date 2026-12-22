"""Run T734's historical jobs serially on one frozen ZL variant."""
import os
from pathlib import Path
import shutil
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from t757_edits import ROOT, METHODS, runner, digest, generate, verify

INVENTORY = "9a21b6b3183d4b6697f5f48c6138c28b1d3c187ba2e67ec6ffc4b1d0645a4f49"


def check_gate(path, variant, fault=False):
    manifest = ROOT / "inventory.md"
    verify(digest(manifest) == INVENTORY, "inventory changed")
    record = manifest.read_text()
    verify(digest(ROOT / "control.md") in record, "control changed")
    expected = digest(path) if not fault else "changed"
    verify(f"| {variant} | {expected} |" in record, "input mismatch")


def run(args):
    repo, bible, scripts, dl, variant, *jobs = args[1:]
    verify(variant in METHODS, "invalid variant")
    runner.protect([Path(p).resolve() for p in (repo, bible, dl)])
    source = Path(repo) / runner.base.ZL
    check_gate(source, "original", jobs == ["--mutate=input"])
    runner.ROOT = ROOT / variant

    def copy_original(dl, path, inside=False):
        # Native ZL already carries drawing breaks, including those used by T358.
        shutil.copyfile(source, path)

    def substitute(src, target):
        generate(src, target, variant)
        check_gate(target, variant)

    runner.base.gc_file = copy_original
    runner.joined_file = substitute
    jobs = jobs or runner.JOBS
    verify(not set(jobs)-set(runner.JOBS), "unknown job")
    for i, job in enumerate(jobs):
        marker = runner.ROOT / "all" / job / "done"
        if marker.is_file():
            verify(marker.read_text() == "ok\n", "invalid completion marker")
            continue
        if job == "t630":
            cached = ROOT / "t630/repro.json"
            cached.parent.mkdir(exist_ok=True)
            original = ROOT.parent / "t630/repro.json"
            if not cached.is_file():
                tmp = cached.with_suffix("."+variant)
                shutil.copyfile(original, tmp)
                tmp.replace(cached)
            verify(digest(original) == digest(cached), "T630 reference")
        start = time.monotonic()
        print("Starting", variant, job, flush=True)
        runner.run(job, args)
        verify(marker.is_file(), "missing completion marker")
        print("Finished", variant, job, f"{time.monotonic()-start:.1f}s", flush=True)
        if jobs[i+1:]:
            os.execv(sys.executable, [sys.executable, "-I", "-B", *args[:6], *jobs[i+1:]])
        return


if __name__ == "__main__":
    run(sys.argv[:])
