"""Byte-compare every committed T757 output with its replayed copy.

Usage, from anywhere: t1224_compare.py. Writes replay/compare.tsv and replay/texts.sha256."""
from difflib import unified_diff
from hashlib import sha256
from pathlib import Path
import subprocess

REPO = Path(__file__).resolve().parents[1]
OLD = REPO / "results/t757"
NEW = REPO / "results/t1224/replay"
DOCS = {".gitignore", "README.md", "plan.md"}
LIMIT = 100_000


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    listed = subprocess.run(["git", "-C", str(REPO), "ls-files", "results/t757"],
                            capture_output=True, text=True, check=True).stdout.split()
    names = [n.removeprefix("results/t757/") for n in listed]
    rows, large, diffs = [], [], []
    for name in sorted(set(names) - DOCS):
        old, new = OLD / name, NEW / name
        if not new.is_file():
            rows.append((name, "missing"))
            continue
        same = old.read_bytes() == new.read_bytes()
        rows.append((name, "identical" if same else "differs"))
        if new.stat().st_size > LIMIT:
            large.append(f"{digest(new)}  {name}\n")
        if not same:
            diffs += unified_diff(old.read_text().splitlines(True), new.read_text().splitlines(True),
                                  f"t757/{name}", f"replay/{name}", n=0)
    (NEW / "compare.tsv").write_text("".join(f"{n}\t{s}\n" for n, s in rows))
    (NEW / "texts.sha256").write_text("".join(large))
    print("".join(diffs), end="")
    for state in ("identical", "differs", "missing"):
        print(state, sum(s == state for _, s in rows))
    extra = [str(p.relative_to(NEW)) for p in NEW.rglob("*") if p.is_file() and p.parts[-2] != "logs"
             and str(p.relative_to(NEW)) not in names and p.name not in (".gitignore", "compare.tsv", "texts.sha256")]
    ignored = set(subprocess.run(["git", "-C", str(NEW), "check-ignore", "--stdin"], input="\n".join(extra),
                                 capture_output=True, text=True).stdout.split())
    print("files only in the replay, not ignored:", *sorted(set(extra) - ignored))


if __name__ == "__main__":
    main()
