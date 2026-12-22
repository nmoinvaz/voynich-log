"""T821: run one producer unedited with the reader answering opens of named files with other files.

Usage: t821_wrap.py MAP DL OUTDIR PRODUCER.py [producer args ...]
MAP: id (ZL3b-n.txt answered by itself), it2a (ZL3b-n.txt answered by IT2a-n.txt), exchange (ZL3b and IT2a answer each other).
Counts the opens served per name in OUTDIR/served_MAP_PRODUCER.json and exits 1 if a mapped name was never opened, unless T821_IDLE_OK is set (phases that read no input).
"""
import atexit
import builtins
import io
import json
import os
import runpy
import sys
from pathlib import Path

MAPS = {"id": {"ZL3b-n.txt": "ZL3b-n.txt"}, "it2a": {"ZL3b-n.txt": "IT2a-n.txt"},
        "exchange": {"ZL3b-n.txt": "IT2a-n.txt", "IT2a-n.txt": "ZL3b-n.txt"}}


def install(mapping, dl):
    real, served = builtins.open, {k: 0 for k in mapping}

    def opener(file, *a, **k):
        mode = a[0] if a else k.get("mode", "r")
        if isinstance(file, (str, os.PathLike)) and "r" in mode and "+" not in mode:
            name = os.path.basename(os.fspath(file))
            if name in mapping:
                served[name] += 1
                file = Path(dl) / "ivtff" / mapping[name]
        return real(file, *a, **k)
    builtins.open = io.open = opener
    return served


def main():
    kind, dl, out, script, *args = sys.argv[1:]
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    served = install(MAPS[kind], Path(dl).resolve())
    tag = out / f"served_{kind}_{Path(script).stem}_{Path(args[-1]).name}.json"

    def done():
        tag.write_text(json.dumps(served) + "\n")
        if not all(served.values()) and not os.environ.get("T821_IDLE_OK"):
            print(f"t821_wrap: never opened {[k for k, v in served.items() if not v]}", file=sys.stderr)
            os._exit(1)
    atexit.register(done)
    sys.argv = [script, *args]
    sys.path.insert(0, str(Path(script).resolve().parent))
    runpy.run_path(script, run_name="__main__")


main()
