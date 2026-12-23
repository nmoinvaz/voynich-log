#!/usr/bin/env python3
"""T1394: run the reviewed T164-T165 code (t162_169.t164_165) for the committed-loader values.

usage: t1394_reviewed.py RESEARCH DL OUT   (RESEARCH = research checkout, DL = dl folder)
Run after the recount's counts are committed.
"""
import contextlib
import io
import os
import sys

research, dl, out = [os.path.abspath(p) for p in sys.argv[1:4]]
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, here)
sys.argv = ["t162_169.py", research, os.path.join(dl, "bible"), out, dl]
import vx  # noqa: E402
import t162_169  # noqa: E402

vx.setup(research, dl)
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    res = t162_169.t164_165(t162_169.Path(research))
os.makedirs(out, exist_ok=True)
text = buf.getvalue().replace(research, "RESEARCH").replace(dl, "DL")
with open(os.path.join(out, "reviewed.txt"), "w", newline="\n") as f:
    f.write(text)
sys.stdout.write(text)
