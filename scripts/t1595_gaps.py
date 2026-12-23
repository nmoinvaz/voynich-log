"""T1595: run only the producers' IT2a readers and compare each line's first gap with T793's alignment.

Usage: t1595_gaps.py DL SUMMARY.csv CASES.csv
Reader definitions are pulled from each source by syntax tree, so no module body, gate or score runs.
"""
import ast
import csv
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace

SCRIPTS = Path(__file__).resolve().parent
ALIGNMENT = SCRIPTS.parent / "results/t793/alignment.csv"
LOCUS = re.compile(r"<(f\w+)\.(\d+),[^>]*>\s*(.*)")
PAGE = re.compile(r"<(f\w+)>\s")


def pull(script, names, **given):
    tree = ast.parse((SCRIPTS / script).read_text(encoding="utf-8"))
    keep = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            found = [node.name]
        elif isinstance(node, ast.Assign):
            found = [t.id for t in node.targets if isinstance(t, ast.Name)]
        else:
            continue
        if set(found) & set(names):
            keep.append(node)
    space = dict(re=re, Path=Path, dataclass=dataclass, __name__="t1595_pulled", **given)
    exec(compile(ast.Module(body=keep, type_ignores=[]), script, "exec"), space)
    missing = set(names) - set(space)
    if missing:
        raise ValueError(f"{script} lacks {missing}")
    return space


def readers(dl):
    """{name: function(file lines) -> [(page, word count, gap flags)]}"""
    vx = SimpleNamespace(glyphs=pull("vx.py", ["glyphs"], sc=SimpleNamespace(TOK=pull("song_check.py", ["TOK"])["TOK"]))["glyphs"])
    feed = []
    fake = lambda *a, **k: iter(feed[0])

    def serve(rows):
        feed[:] = [rows]

    t328 = pull("t328_gap_junction.py", ["lines"], vx=vx, open=fake)
    t434 = pull("t434_load.py", ["vlines", "FILES", "LOCUS", "HEAD"], open=fake)
    t738 = pull("t738_gaps.py", ["read", "segments", "flags", "GAP"], vx=vx, open=fake)
    t763 = pull("t763_units.py", ["Line", "parse", "selected", "standard", "check"], legacy=SimpleNamespace(vx=vx))
    t779 = pull("t779_lead.py", ["read_none", "HEADER"], vx=vx, open=fake)

    def r328(rows):
        serve(rows)
        return [(x[1], len(x[2]), x[3]) for x in t328["lines"]("IT2a")]

    def r434(rows):
        serve(rows)
        return [(x["page"], len(x["toks"]), x["gapb"]) for x in t434["vlines"](".", "IT2a")]

    def r738(rows):
        serve(rows)
        out = []
        for _, page, segs in t738["read"]("IT2a"):
            words, gaps = t738["flags"](segs)
            out.append((page, len(words), gaps))
        return out

    def r763(rare):
        def run(rows):
            return [(x[1], len(x[2]), x[3]) for x in t763["standard"](t763["parse"](rows), rare)]
        return run

    def r779(rows):
        serve(rows)
        return [(x[1], len(x[2]), x[3]) for x in t779["read_none"](dl, "IT2a")]

    return {"t328.lines": r328, "t434.vlines": r434, "t738.read+flags": r738, "t763.parse+standard": r763(False),
            "t763.parse+standard rare": r763(True), "t779.read_none": r779}


def raw_tokens(text):
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", text).replace("<->", ".GAP.")
    t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
    return [x for x in t.split(".") if x]


def readable(name, word):
    if name == "t434.vlines":
        return True
    pattern = r"(?:[a-z]|@[0-9]{3};)+" if name == "t763.parse+standard rare" else r"[a-z]+"
    return bool(re.fullmatch(pattern, word))


def tokens_before_gap(name, text, index):
    """All non-gap tokens left of the gap mark that the reader attached to its word number index."""
    seen = words = mark = 0
    for x in raw_tokens(text):
        if x == "GAP":
            mark = seen
            continue
        if readable(name, x):
            if words == index:
                return mark
            words += 1
        seen += 1
    raise ValueError(f"word {index} not in {text}")


def alignment():
    out = {}
    with ALIGNMENT.open(newline="", encoding="utf-8") as handle:
        for r in csv.DictReader(handle):
            if r["edition"] == "IT2a-n" and r["scope"] == "literal" and r["word"]:
                out[r["locus"]] = min(int(r["word"]), out.get(r["locus"], 10**6))
    return out


def main(dl, summary_path, cases_path):
    lines = (Path(dl) / "ivtff/IT2a-n.txt").read_text(encoding="utf-8").splitlines(keepends=True)
    ref = alignment()
    summary, cases = [], []
    for name, read in readers(Path(dl)).items():
        header, single, count = {}, [], dict.fromkeys(
            ("lines", "reader_gap", "t793_gap", "equal", "dropped_tokens", "other", "reader_only", "t793_only"), 0)
        for raw in lines:
            page = PAGE.match(raw)
            if page:
                header[page[1]] = raw
                continue
            locus = LOCUS.match(raw)
            if not locus:
                continue
            rows = read([header.get(locus[1], ""), raw])
            if not rows:
                continue
            (got,) = rows
            single.append(got)
            key = f"{locus[1]}.{locus[2]}"
            mine = got[2].index(True) if True in got[2] else None
            theirs = ref.get(key)
            count["lines"] += 1
            count["reader_gap"] += mine is not None
            count["t793_gap"] += theirs is not None
            if mine is None and theirs is None:
                continue
            if mine == theirs:
                count["equal"] += 1
                continue
            if mine is None:
                kind = "t793_only"
            elif theirs is None:
                kind = "reader_only"
            else:
                kind = "dropped_tokens" if tokens_before_gap(name, locus[3], mine) == theirs else "other"
            count[kind] += 1
            cases.append([name, key, "" if mine is None else mine, "" if theirs is None else theirs, kind, locus[3].strip()])
        if read(lines) != single:
            raise ValueError(f"{name}: line-by-line reading differs from the whole file")
        check = "agree" if not (count["other"] or count["reader_only"] or count["t793_only"]) else "differ"
        summary.append([name, *count.values(), check])
    head = ["reader", *count, "check"]
    for path, first, rows in ((summary_path, head, summary),
                              (cases_path, ["reader", "locus", "reader_offset", "t793_offset", "kind", "IT2a_text"], cases)):
        with open(path, "w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(first)
            writer.writerows(rows)
    for row in [head, *summary]:
        print(*row, sep=" | ")


if __name__ == "__main__":
    main(*sys.argv[1:])
