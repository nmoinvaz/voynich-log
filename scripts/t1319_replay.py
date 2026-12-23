"""Run T089's script unchanged, with vx.lines as committed and as it was before T155.
Usage: t1319_replay.py RESEARCH_REPO DL OUT"""
import contextlib
import io
import os
import runpy
import sys
import types

HERE = os.path.dirname(os.path.abspath(__file__))
# T155 changed this one statement; results/t792 records the earlier pattern.
NOW = r'''t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")'''
BEFORE = r'''t = re.sub(r"<[^>]*>|\{[^}]*\}", "", t).replace(",", ".")'''


def run(source, repo, dl):
    script = os.path.join(HERE, "t089_end_forms.py")
    # vx's imports read the command line as they load.
    sys.argv = [script, repo, "unused", "unused", dl]
    vx = types.ModuleType("vx")
    vx.__file__ = os.path.join(HERE, "vx.py")
    exec(compile(source, vx.__file__, "exec"), vx.__dict__)
    sys.modules["vx"] = vx
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        runpy.run_path(script, run_name="__main__")
    return buffer.getvalue()


def main():
    repo, dl, out = sys.argv[1:4]
    sys.path.insert(0, HERE)
    import t1319_recount as rc
    rc.below_normal()
    with open(os.path.join(HERE, "vx.py"), encoding="utf-8") as f:
        source = f.read()
    if source.count(NOW) != 1:
        raise ValueError("vx.py no longer holds the expected statement")
    with open(os.path.join(HERE, "..", "results", "t089.md"), encoding="utf-8") as f:
        report = f.read()
    os.makedirs(out, exist_ok=True)
    for name, text in [("committed", source), ("before_t155", source.replace(NOW, BEFORE))]:
        printed = run(text, repo, dl)
        with open(os.path.join(out, f"replay_{name}.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write(printed)
        print(f"{name}: {'same as' if printed == report else 'differs from'} results/t089.md")


if __name__ == "__main__":
    main()
