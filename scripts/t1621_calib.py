"""T1621, after the control: how often each reading of the null calls p < .01 when the title label
really is random. Dioscorides control pages only; exact p by convolution.
Usage: t1621_calib.py REPO DL SCRATCH OUT.txt"""
import contextlib, io, random, runpy, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
repo, dl, scratch, out = sys.argv[1:5]
old, sys.argv = sys.argv, ["t1621_control.py", repo, dl, scratch, str(Path(scratch) / "control_again.txt")]
with contextlib.redirect_stdout(io.StringIO()):
    pages = runpy.run_path(str(HERE / "t1621_control.py"), run_name="__main__")["pages"]
sys.argv = old


def exact_p(pages, keep_title):
    dist = [1.0]
    for p in pages:
        pool = p if keep_title else p[1:]
        q = sum(pool) / len(pool); new = [0.0] * (len(dist) + 1)
        for k, v in enumerate(dist):
            new[k] += v * (1 - q); new[k + 1] += v * q
        dist = new
    return sum(dist[sum(p[0] for p in pages):])


one = sum(len(p) == 2 for p in pages)
text = [f"pages {len(pages)}; with exactly one later opener {one}", "",
        "| Reading | Exact p, control pages | Random labels with p < .01, of 2,000 |", "|---|---:|---:|"]
for name, keep in (("title may keep its label (deciding)", True), ("literal: label always moves", False)):
    r = random.Random(1621); false = 0
    for _ in range(2000):
        false += exact_p([r.sample(p, len(p)) for p in pages], keep) < .01
    text.append(f"| {name} | {exact_p(pages, keep):.2g} | {false} ({false / 2000:.1%}) |")
Path(out).write_text("\n".join(text) + "\n", encoding="utf-8"); print("\n".join(text))
