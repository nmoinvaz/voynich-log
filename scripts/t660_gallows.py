"""T660. T636's role-preserving gallows test on GC2a through T637's adapter. Plan: results/t660/plan.md.

Usage: t660_gallows.py REPO BIBLES SCRIPTS DL OUTDIR repro|gc|report
"""
import contextlib
import io
import json
import re
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ARGS = sys.argv[:]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.argv = ARGS[:5]
import t442_ivtff as iv  # noqa: E402
import t442_load as mapping  # noqa: E402
import t636_roles as roles  # noqa: E402
import t637_openings as t637  # noqa: E402
sys.argv = ARGS

STORED = HERE.parent / "results/t636/tables.md"
READINGS = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
CELLS = [(lg, scope, k) for scope in ("type", "page") for lg in "AB" for k in ("within", "across")]
IDENTITY = {c: c for c in "abcdefghijklmnopqrstuvwxyz"}


def sections(path):
    rows, hdr = roles.lines_from(path), roles.headers(path)
    return {lg: roles.original.D(lg, rows, hdr) for lg in "AB"}


def score(name, d):
    """Calibrate and score each cell. Returns (cells, printed control rows)."""
    out, rows = {}, []
    for lg in "AB":
        for scope in ("type", "page"):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                _, trials = roles.calibrate(name, d[lg], scope)
            rows += buf.getvalue().splitlines()
            for k, pair in roles.edges(d[lg]).items():
                passed, e, null = trials[k]
                o = roles.count(d[lg].gal, pair)
                p, hit = roles.test(o, e, null)
                out[f"{lg}|{scope}|{k}"] = dict(passed=bool(passed), o=o, e=e, p=p, pairs=len(pair[0]))
    shape = {lg: dict(lines=int(d[lg].n), paragraphs=int((d[lg].pos == 0).sum()),
                      gallows=int(d[lg].gal.sum())) for lg in "AB"}
    return dict(cells=out, shape=shape, controls=rows)


def stored_check(name, result):
    text = STORED.read_text().splitlines()
    for line in result["controls"]:
        if line not in text:
            raise ValueError(f"T636 control row differs: {line}")
    for key, c in result["cells"].items():
        lg, scope, k = key.split("|")
        if not c["passed"]:
            continue
        head = f"| {lg} | {scope} | {k} | {name} | {c['o']} | {c['e']:.3f} | {c['o']/c['e']:.3f} | {c['p']:.5f} |"
        if not any(t.startswith(head) for t in text):
            raise ValueError(f"T636 decision row differs: {head}")


def repro(repo, dl, out):
    roles.fixture("")
    if "--mutate=fixture" in ARGS:
        roles.fixture("self")
    result = {}
    for name, file in READINGS.items():
        direct = dl / "ivtff" / file
        if direct.read_bytes() != (repo / "voynich_20261028/data" / file).read_bytes():
            raise ValueError(f"{file} differs from the repo copy")
        with TemporaryDirectory() as tmp:
            via = Path(tmp) / file
            iv.render(direct, IDENTITY, via)
            for label, path in (("direct", direct), ("adapter", via)):
                d = sections(path)
                for lg in "AB":
                    roles.baseline(d[lg], name, "--mutate=flag" in ARGS)
                r = score(name, d)
                stored_check(name, r)
                result[f"{name}|{label}"] = r
                print(name, label, "matches T636 stored rows", flush=True)
    (out / "repro.json").write_text(json.dumps(result, indent=1))


def gc(repo, dl, out):
    t637.shares.old.vx.setup(repo, dl)
    table = mapping.tables()["GC"]
    t637.fixture(table)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        t637.controls(dl, repo, table)
    (out / "adapter_controls.md").write_text(buf.getvalue())
    native = dl / "ivtff/GC2a-n.txt"
    losses, _ = t637.inspect_gc(native, table)
    print("adapter controls pass; T442 token losses match", flush=True)
    with TemporaryDirectory() as tmp:
        path = Path(tmp) / "GC-eva.txt"
        iv.render(native, table, path)
        result = score("GC2a", sections(path))
    (out / "gc.json").write_text(json.dumps(result, indent=1))
    print("GC2a scored", flush=True)


def verdict(a, b):
    if not (a["passed"] and b["passed"]):
        return "control-failed"
    below = lambda c, alpha: c["o"] < c["e"] and c["p"] < alpha
    if a["p"] > .05:
        return "fails"
    if below(a, .01) and not below(b, .05):
        return "replicates"
    return "partial"


def table(head, rows):
    return ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(map(str, r)) + " |" for r in rows]


def report(out):
    rep = json.loads((out / "repro.json").read_text())
    gcr = json.loads((out / "gc.json").read_text())
    readings = {"ZL3b": rep["ZL3b|direct"], "IT2a": rep["IT2a|direct"], "GC2a": gcr}
    md = ["# T660 · Gallows below gallows in GC2a\n"]
    calls = {name: verdict(r["cells"]["A|type|within"], r["cells"]["B|type|within"]) for name, r in readings.items()}
    md.append(f"GC2a: **{calls['GC2a']}**. The same rule gives ZL3b {calls['ZL3b']} and IT2a {calls['IT2a']}.\n")
    md.append("## Gallows-opening line below a gallows-opening line (type pool)\n")
    rows = []
    for k in ("within", "across"):
        for lg in "AB":
            for name, r in readings.items():
                c = r["cells"][f"{lg}|type|{k}"]
                ok = c["passed"]
                rows.append((lg, k, name, c["pairs"], c["o"] if ok else "-", f"{c['e']:.3f}",
                             f"{c['o']/c['e']:.3f}" if ok else "-", f"{c['p']:.5f}" if ok else "-",
                             "pass" if ok else "withheld"))
    md += table("Section Pairs Reading Line-pairs O E O/E p Controls".split(), rows)
    md.append("\n## Page pool (secondary)\n")
    rows = []
    for k in ("within", "across"):
        for lg in "AB":
            for name, r in readings.items():
                c = r["cells"][f"{lg}|page|{k}"]
                ok = c["passed"]
                rows.append((lg, k, name, c["o"] if ok else "-", f"{c['e']:.3f}",
                             f"{c['o']/c['e']:.3f}" if ok else "-", f"{c['p']:.5f}" if ok else "-",
                             "pass" if ok else "withheld"))
    md += table("Section Pairs Reading O E O/E p Controls".split(), rows)
    md.append("\n## Text size\n")
    md += table("Reading Section Lines Paragraphs Gallows-opening".split(),
                [(n, lg, *r["shape"][lg].values()) for n, r in readings.items() for lg in "AB"])
    md.append("\n## Controls out of 20, same format as T636\n")
    md += table("Reading Section Pool Pairs Movable E Completed Detected False Status".split(),
                [[c.strip() for c in line.strip("| ").split("|")]
                 for n, r in readings.items() for line in r["controls"]])
    md.append("\n## Reproduction of T636 through this script\n")
    md += table("Reading Path Result".split(),
                [(k.split("|")[0], k.split("|")[1], "all stored T636 rows identical") for k in rep])
    (out / "t660.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return calls


if __name__ == "__main__":
    repo, dl, out = Path(ARGS[1]).resolve(), Path(ARGS[4]).resolve(), Path(ARGS[5]).resolve()
    out.mkdir(parents=True, exist_ok=True)
    {"repro": lambda: repro(repo, dl, out), "gc": lambda: gc(repo, dl, out), "report": lambda: report(out)}[ARGS[6]]()
