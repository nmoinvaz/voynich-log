"""T1770 second run of the control, descriptive, post hoc and score scripts, compared byte for byte.
Usage: t1770_again.py REPO BIBLES WORK DL OUTDIR"""
import hashlib, os, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if __name__ == "__main__":
    repo, bib, work, dl, out = sys.argv[1:6]
    work, out = Path(work).resolve(), Path(out).resolve()
    again = work / "again"; (again / "score").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(out / "control.md", again / "score/control.md")
    env = {k: v for k, v in os.environ.items() if not k.startswith(("VOYNICH_", "T351_", "PYTHON"))}
    env["PYTHONHASHSEED"] = "0"
    solver = dict(env, VOYNICH_ANNEAL=str(ROOT / "solver/target/release/anneal"))
    jobs = [("t1770_control.py", [repo, bib, str(again / "control"), dl, str(again / "control.md")], env),
            ("t1770_describe.py", [repo, bib, str(work), dl, str(again / "describe.md")], env),
            ("t1770_posthoc.py", [repo, bib, str(work), dl, str(again / "posthoc.md")], solver),
            ("t1770_score.py", [str(work), str(again / "score")], env)]
    md = ["## T1770 second run\n", "| Script | Exit |", "|---|---:|"]
    for name, args, e in jobs:
        with open(again / f"{name}.log", "w") as log:
            code = subprocess.run(["nice", "-n", "10", sys.executable, "-B", "-s", str(ROOT / "scripts" / name), *args],
                                  cwd=ROOT, env=e, stdout=log, stderr=subprocess.STDOUT).returncode
        md.append(f"| {name} | {code} |"); print(name, code, flush=True)
    pairs = [(n, again / n) for n in ("control.md", "describe.md", "posthoc.md")]
    pairs += [(str(p.relative_to(again / "score")), p) for p in sorted((again / "score").rglob("*")) if p.is_file() and p.name != "control.md"]
    md += ["\n| File | Byte-identical |", "|---|---|"]
    md += [f"| {n} | {'yes' if (out / n).exists() and sha(out / n) == sha(p) else 'NO'} |" for n, p in pairs]
    (out / "again.md").write_text("\n".join(md) + "\n", encoding="utf-8"); print("\n".join(md))
