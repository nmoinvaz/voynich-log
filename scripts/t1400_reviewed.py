"""T1400: run the reviewed t190() and t195() alone, after the blind counts were pushed."""
import ast
import contextlib
import io
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
data = json.loads((ROOT / "artifact" / "data.json").read_text(encoding="utf-8"))
recount = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))["code_as_run"]
for path, name in (("scripts/t184_192.py", "t190"), ("scripts/t193_200.py", "t195")):
    tree = ast.parse((ROOT / path).read_text(encoding="utf-8"))
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == name]
    env = {"random": random}
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), env)
    with contextlib.redirect_stdout(io.StringIO()):
        got = env[name](data)
    mine = recount[name]
    share, p = got[0], got[-1]
    print(name, "reviewed share", repr(share), "p", repr(p), *(["null", repr(got[1])] if len(got) == 3 else []))
    print(name, "recount  share", repr(mine["share_first"]), "p", repr(mine["p"]), "null",
          repr(mine["null_mean"]))
    assert abs(share - mine["share_first"]) < 1e-12 and abs(p - mine["p"]) < 1e-12
    if len(got) == 3:
        assert abs(got[1] - mine["null_mean"]) < 1e-12
print("code_as_run matches the reviewed functions")
