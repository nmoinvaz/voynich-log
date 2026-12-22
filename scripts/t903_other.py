"""Other manuscript producers with local score phases and archived controls."""
import sys
from pathlib import Path
import inspect
import json

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t903_driver as d
from t903_driver import R, REPO, DL, read, require, import_module, re, redirect_stdout, io, shutil

STEMS = {842:"clumps",843:"menzerath",848:"brevity",854:"carry",865:"alternation",
         875:"head",889:"order",890:"run",896:"restart"}


def summary(n, root):
    if n in (843,848,865):
        rows = read(root/"scores.csv")
        if n == 865:
            verdict = rows.pop()["call"].split()[0]
        else:
            verdict = read(root/"verdicts.csv")[0]["verdict"]
        return " / ".join(" ".join(r.values()) for r in rows), verdict
    if n in (889,890,896):
        rows = read(root/("results.csv" if n == 890 else "result.csv"))
        verdict = ((root/"verdict.txt").read_text().strip() if n == 890 else
                   read(root/"verdict.csv")[0]["verdict"])
        return " / ".join(" ".join(r.values()) for r in rows if r.get("arm","primary") == "primary"), verdict
    data = json.loads((root/"score.json").read_text())
    rows = []
    for source in ("ZL","IT"):
        if n == 875:
            values = [data[source][arm][key] for arm in ("head","next head")
                      for key in ("paragraphs","T","p")]
        else:
            cols = "X E R p" if n == 842 else "pairs r p placebo"
            x = data["main"][source]
            values = [x["placebo r" if key=="placebo" else key] for key in cols.split()]
        rows.append(source+" "+" ".join(f"{v:.12g}" for v in values))
    return " / ".join(rows), data["verdict"]


def phase(n,mode,tmp,bind):
    m = import_module(f"t{n}_"+STEMS[n])
    root = R/f"t{n}"
    for name in ("gate.json","placebo.json","plan.md","plan.sha256","gate.csv","gates.csv",
                 "controls.csv","determinism.csv"):
        if (root/name).is_file():
            shutil.copyfile(root/name, tmp/name)
    if n in (889,896):
        bind(m,"OUT",tmp)
        if mode == "glyph":
            bind(m,"UNIT",re.compile(r"@\d+;|."))
    if mode in ("comma","brace") and n in (842,854):
        original = m.read
        bind(m,"read",lambda lines: original(d.gate.recode("\n".join(lines),mode).splitlines()))
    with redirect_stdout(io.StringIO()):
        if n in (843,848,865):
            text = inspect.getsource(m.cmd_score)
            # The comparison excludes side tables for non-manuscript texts.
            if n == 848:
                text = text[:text.index('    for size in ("A", "B"):')]+text[text.index('    v = ('):]
            if n == 865:
                text = text[:text.index('    be = [[')]
            ns = vars(m).copy()
            exec(text, ns)
            ns["cmd_score"](m.load(REPO), tmp, REPO, *([] if n == 865 else [DL]))
        elif n == 890:
            m.run_score(DL/"ivtff",tmp)
        elif n in (889,896):
            try:
                m.run(REPO)
            except AssertionError as e:
                if n != 896 or "ZL3b" not in str(e):
                    raise
                raise ValueError("inventory "+str(e)) from e
        elif n in (842,854):
            # The secondary analyses use separate seeds and do not enter the verdict.
            text = inspect.getsource(m.score)
            left, right = (("        rows = {kind: text.test", '    rows = [result["main"]')
                           if n == 842 else ("        more = text.sets(", '    result["verdict"] ='))
            ns = vars(m).copy()
            exec(text[:text.index(left)]+text[text.index(right):], ns)
            ns["score"](DL/"ivtff",tmp)
        else:
            m.score(DL/"ivtff",tmp)
    got = summary(n,tmp)
    if mode == "native":
        require(got == summary(n,root), (got,summary(n,root)))
    return got


if __name__ == "__main__":
    d.frozen = phase
    d.main()
