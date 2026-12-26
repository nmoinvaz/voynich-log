"""Exercise the ledger summary in a temporary copy with a local issue response."""

import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


SCRIPTS = Path(__file__).resolve().parent
CHECKS = ("ledger", "structure", "issues", "push")


def git(root, *args, data=b""):
    return subprocess.run(["git", *args], cwd=root, input=data,
                          capture_output=True, check=True).stdout.strip()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def snapshot(root):
    files = {path: path.read_bytes() for path in root.rglob("*")
             if ".git" not in path.parts and path.is_file()}
    return files, git(root, "show-ref"), git(root, "ls-files", "--stage", "-z")


def expect(root, label, counts, codes, state="open", offline=False):
    before = snapshot(root)
    requests = root.parent / "requests"
    previous = requests.stat().st_size if requests.exists() else 0
    env = dict(os.environ, PATH=str(root.parent) + os.pathsep + os.environ["PATH"],
               STATE=state, REQUESTS=str(requests))
    cmd = [root / "scripts/ledger_checks.sh"]
    if offline:
        cmd.append("--offline")
    result = subprocess.run(cmd, cwd=root.parent, env=env, capture_output=True, text=True)
    expected = []
    for name, hits, code in zip(CHECKS, counts, codes):
        if code is None:
            expected.append(f"check_{name} hits=- exit=- skipped (offline)")
        else:
            expected.append(f"check_{name} hits={hits} exit={code}")
    require(result.stdout.splitlines() == expected, f"{label} unexpected summary\n{result.stdout}")
    require(result.returncode == max(c for c in codes if c is not None), label + " wrong exit")
    require(requests.stat().st_size - previous == int(not offline), label + " wrong request count")
    require(snapshot(root) == before, label + " changed files, refs or index")
    print(label, "exit", result.returncode)
    print(result.stdout, end="", flush=True)


def controls(scratch):
    root = scratch / "test ledger"
    scripts = root / "scripts"
    scripts.mkdir(parents=True)
    for name in ["ledger_checks.sh"] + [f"check_{key}.py" for key in CHECKS]:
        shutil.copy2(SCRIPTS / name, scripts / name)

    # Substitute only the issue request. Leave the checker and its parsing intact.
    response = scratch / "gh"
    response.write_text("""#!/bin/sh
printf x >> "$REQUESTS"
[ "$STATE" != failed ] || exit 1
printf '{"number":1,"title":"T001","state":"%s","labels":[]}\\n' "$STATE"
""", encoding="utf-8")
    response.chmod(0o755)
    git(root, "init", "-b", "main")
    tasks = root / "tasks.csv"
    findings = root / "findings.csv"
    structure = root / "STRUCTURE.md"
    tasks.write_text("id,status,finding_ids\nT001,done,F001\n", encoding="utf-8")
    findings.write_text("id,task_id,result_file\nF001,T001,\n", encoding="utf-8")
    structure.write_text("(T001, F001)\n", encoding="utf-8")
    git(root, "add", "tasks.csv", "findings.csv", "STRUCTURE.md")
    git(root, "commit", "-m", "Create a clean ledger")
    clean = git(root, "rev-parse", "HEAD")
    ref = "refs/remotes/origin/main"

    # Put a blocked file just outside the window and another in its first commit.
    identity = git(root, "var", "GIT_COMMITTER_IDENT")
    history = bytearray()
    for index in range(51):
        history.extend(b"commit " + ref.encode() + b"\ncommitter " + identity + b"\n")
        history.extend(b"data 15\nAdvance history\n")
        if index == 0:
            history.extend(b"from " + clean + b"\n")
        if index < 2:
            history.extend(f"M 100644 inline target/item{index}\ndata 1\nx\n".encode())
        history.extend(b"\n")
    git(root, "fast-import", "--quiet", data=history)
    require(git(root, "rev-list", "--count", ref) == b"52", "wrong history length")

    findings.write_text("id,task_id,result_file\nF001,T001,missing.txt\n", encoding="utf-8")
    structure.write_text("F999\n", encoding="utf-8")
    expect(root, "Planted errors", (1, 1, 1, 1), (1, 1, 1, 0))
    print("PASS positive control", flush=True)
    expect(root, "Offline", (1, 1, None, 1), (1, 1, None, 0), offline=True)
    expect(root, "Failed request", (1, 1, "?", 1), (1, 1, 2, 0), state="failed")
    git(root, "restore", "findings.csv", "STRUCTURE.md")
    expect(root, "Report only", (0, 0, 0, 1), (0, 0, 0, 0), state="closed")
    git(root, "update-ref", ref, clean.decode())
    expect(root, "Short clean history", (0, 0, 0, 0), (0, 0, 0, 0), state="closed")
    print("PASS unchanged inputs and request counts")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        controls(Path(directory).resolve())
