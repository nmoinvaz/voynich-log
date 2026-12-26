"""T1821 lexicon share: T1820's scorer for the `latin` model, read from its pinned commit on runs/i1428-t1820.

Usage: t1821_score.py BIBLES DL FILE...   (FILE: a solver state report with a `letters` line, or plain letters)
"""
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMIT = "75eb01f8"
FILES = ("t1820_score.py", "t1820_text.py")


def t1820():
    """T1820's scorer and text modules; its repo imports resolve to this folder."""
    sys.dont_write_bytecode = True
    out = Path(tempfile.mkdtemp(prefix="t1820-"))
    for name in FILES:
        got = subprocess.run(["git", "-C", str(HERE), "show", f"{COMMIT}:scripts/{name}"], capture_output=True, check=True)
        (out / name).write_bytes(got.stdout)
    sys.path[:0] = [str(out), str(HERE)]
    import t1820_score
    import t1820_text
    return t1820_score, t1820_text


class Scorer:
    def __init__(self, bibles, dl):
        score, text = t1820()
        self.inner = score.scorer_for("latin", str(bibles), Path(dl))
        self.control = "".join(text.passage(str(bibles), "latin"))

    def share(self, letters):
        got = self.inner.share(letters)
        return dict(share=got["share"], tokens=got["tokens"], found=got["hits"], letters=len(letters))


def letters_of(path):
    text = Path(path).read_text()
    for line in text.splitlines():
        if line.startswith("letters "):
            return line.split(" ", 1)[1]
    return "".join(text.split())


if __name__ == "__main__":
    scorer = Scorer(sys.argv[1], sys.argv[2])
    for name in sys.argv[3:]:
        print(name, scorer.share(letters_of(name)))
