"""T1820: runs the shipped Timm generator jar in a fresh directory, with no network and no writes outside it.

Usage: t1820_timm.py DL JAVA OUT [LINES]   OUT must not exist; LINES replaces text.lines_to_create"""
import re, subprocess, sys
from pathlib import Path


def run(dl, java, out, lines=None):
    """The generated text's path."""
    repo = Path(dl).resolve() / "timm_gen/repo/executable"
    out = Path(out).resolve()
    out.mkdir(parents=True)
    (out / "generate").mkdir()
    conf = (repo / "conf.properties").read_text(encoding="latin-1")
    if lines:
        conf, n = re.subn(r"(?m)^text\.lines_to_create=\d+", f"text.lines_to_create={lines}", conf)
        assert n == 1
    (out / "conf.properties").write_text(conf, encoding="latin-1")
    profile = f'(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "{out}") (subpath "/dev"))'
    r = subprocess.run(["sandbox-exec", "-p", profile, java, "-XX:-UsePerfData", "-jar", str(repo / "text-generator.jar")],
                       cwd=out, capture_output=True)
    path = out / "generate/generated_text.txt"
    if r.returncode or not path.exists():
        raise SystemExit(f"generator exit {r.returncode}: {r.stderr.decode(errors='replace')[-600:]}")
    return path


if __name__ == "__main__":
    print(run(*sys.argv[1:4], lines=sys.argv[4] if len(sys.argv) > 4 else None))
