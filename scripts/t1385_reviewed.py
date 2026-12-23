"""Replay of the reviewed t189() at full precision, run only after the recount was committed.

usage: t1385_reviewed.py RESEARCH DL OUT
"""
import contextlib
import io
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.dont_write_bytecode = True
import t1385_recount as r  # noqa: E402


def main(research, dl, out):
    r.low_priority()
    bibles = os.path.join(dl, "bible")
    sys.argv = ["t184_192.py", research, bibles, out, dl]  # read at import by the reviewed helpers
    import vx
    import t184_192
    vx.setup(research, dl)
    text = io.StringIO()
    with contextlib.redirect_stdout(text):
        res = t184_192.t189()
    # the reviewed js() sums in hash order, so digits past the 12th change from run to run
    res = {k: [round(x, 12) for x in v] for k, v in res.items()}
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "reviewed.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump({"table": text.getvalue().splitlines(), "values": res}, f, indent=1, sort_keys=True)
        f.write("\n")
    print(text.getvalue())
    print(res)


if __name__ == "__main__":
    main(*sys.argv[1:])
