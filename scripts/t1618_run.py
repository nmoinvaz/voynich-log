"""T1618: reproduce the logged values with the code as it is, then rescore with the binding fixed.
Usage: t1618_run.py REPO DL SCRATCH OUTDIR"""
import ast, contextlib, csv, io, json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1618_bind as bind  # noqa: E402
with bind.argv("", "", "", ""):
    import t184_192, t193_200  # noqa: E402

repo, dl, scratch, out = (Path(a).resolve() for a in sys.argv[1:5])
scratch.mkdir(parents=True, exist_ok=True)
log = io.StringIO()


def say(*a):
    print(*a, flush=True); print(*a, file=log)


def quiet(fn, *a):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        value = fn(*a)
    return value, buf.getvalue()


# the maps: 2 loaders x (as is, fixed)
maps = {}
for braces in (True, False):
    for fixed in (False, True):
        folios, edges, place = bind.build(repo, dl, fixed, braces)
        path = scratch / f"data_{'kept' if braces else 'deleted'}_{'fixed' if fixed else 'asis'}.json"
        json.dump({"folios": folios, "edges": edges, "place": place}, open(path, "w"), separators=(",", ":"))
        maps[braces, fixed] = (path, json.load(open(path)))
committed = (HERE.parent / "artifact/data.json").read_bytes()
say("map as the code is equals artifact/data.json byte for byte:", maps[True, False][0].read_bytes() == committed)
for braces in (True, False):
    say(f"braces {'kept' if braces else 'deleted'}: words", sum(f["n"] for f in maps[braces, False][1]["folios"]))


def words(d, lang):
    return [t for f in d["folios"] if f["lang"] == lang for ln in f["lines"] for t in ln]


# what moves in the map
old, new = maps[True, False][1], maps[True, True][1]
with open(out / "map_changes.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["field", "A_changed", "A_total", "B_changed", "B_total"])
    for name, i in (("word pos (t[2])", 2), ("word junc (t[3])", 3), ("word odd (t[5])", 5)):
        row = [name]
        for L in "AB":
            a, b = words(old, L), words(new, L); row += [sum(x[i] != y[i] for x, y in zip(a, b)), len(a)]
        w.writerow(row)
    for name in ("pos", "junc", "rep", "odd", "repobs", "repexp", "lines"):
        row = ["page " + name]
        for L in "AB":
            p = [(x, y) for x, y in zip(old["folios"], new["folios"]) if x["lang"] == L]
            row += [sum(x[name] != y[name] for x, y in p), len(p)]
        w.writerow(row)
    for name in ("edges", "place"):
        w.writerow([name, int(old[name]["A"] != new[name]["A"]), 1, int(old[name]["B"] != new[name]["B"]), 1])
say((out / "map_changes.csv").read_text().strip())
for tag, d in (("as is", old), ("fixed", new)):
    for L in ("A", "B", None):
        t = [x for l in ([L] if L else "AB") for x in words(d, l)]
        k = sum(x[5] >= 1.5 for x in t); cut = sorted(x[5] for x in t)
        say(f"page figure, {tag}, {L or 'all'}: {k} of {len(t)} words at +1.5 or more ({100 * k / len(t):.1f}%)")
    every = sorted(x[5] for L in "AB" for x in words(d, L))
    cut = every[int(.95 * len(every))]
    say(f"top 5% cut, {tag}: {cut:+.2f};", ", ".join(f"{L} {sum(x[5] >= cut for x in words(d, L))}" for L in "AB"), "words")


# T153
def strip_notes_fn():
    tree = ast.parse((HERE / "t1402_wrap.py").read_text(encoding="utf-8"))
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "strip_notes")
    env = {}
    exec("import re\n" + ast.unparse(fn), env)
    return env["strip_notes"]


def t153(braces, fixed, notes):
    src = (HERE / "t153_odd.py").read_text(encoding="utf-8")
    env = {"__name__": "__main__", "__file__": str(HERE / "t153_odd.py")}
    if not braces:
        assert src.count(bind.KEEP) == 1; src = src.replace(bind.KEEP, bind.DELETE)
    if not notes:
        read = '(dl / "dioscorides/dioscorides.xml").read_text(encoding="utf-8")'
        assert src.count(read) == 1; src = src.replace(read, f"strip_notes({read})")
        env["strip_notes"] = strip_notes_fn()
    old_argv = sys.argv
    sys.argv = ["t153_odd.py", str(repo), str(dl / "bible"), str(HERE), str(dl), str(maps[braces, fixed][0])]
    try:
        _, text = quiet(exec, compile(src, str(HERE / "t153_odd.py"), "exec"), env)
    finally:
        sys.argv = old_argv
    name = f"t153_{'kept' if braces else 'deleted'}_{'fixed' if fixed else 'asis'}{'' if notes else '_nonotes'}.md"
    (out / name).write_text(text, encoding="utf-8")
    table = {}
    for line in text.splitlines():
        c = [x.strip().strip("*") for x in line.strip("|").split("|")]
        if line.startswith("|") and len(c) in (3, 7): table[c[0]] = c[1:]
    return table, text


T = {(b, f, n): t153(b, f, n) for b in (True, False) for f in (False, True) for n in (True, False)}
logged_report = {True: "t153.md", False: "t153_before_ligature_fix.md"}
for braces, name in logged_report.items():
    a = T[braces, False, True][1].splitlines(); b = (HERE.parent / "results" / name).read_text(encoding="utf-8").splitlines()
    cut = lambda x: x[:x.index(next(l for l in x if l.startswith("## 4.")))]
    say(f"braces {'kept' if braces else 'deleted'}: sections 1-3 as the code is equal results/{name}: {cut(a) == cut(b)};",
        "lines of the whole report that differ:", sorted(set(a) ^ set(b)))

# T190 and T195
P = {}
for braces in (True, False):
    for fixed in (False, True):
        d = maps[braces, fixed][1]
        r0, t0 = quiet(t184_192.t190, d); r5, t5 = quiet(t193_200.t195, d)
        P[braces, fixed] = (r0, r5, t0.splitlines()[-2], t5.splitlines()[-2])
        say(f"braces {'kept' if braces else 'deleted'}, {'fixed' if fixed else 'as is'}: T190 {P[braces, fixed][2]} T195 {P[braces, fixed][3]}")

# rows
rows = []
HEAD = ["finding", "script", "quantity", "logged", "reproduced", "corrected", "bar", "call_as_logged", "call_corrected", "crosses"]


def row(finding, script, quantity, logged, rep, cor, bar, was, now):
    crosses = "-" if now == "-" else ("yes" if now != was else "no")
    rows.append([finding, script, quantity, logged, rep, cor, bar, was, now, crosses])


cell = lambda key, flag, i: T[key][0][flag][i]
FLAGS = [("any flag", "58.5%/44.0%"), ("IT reads it differently", "13.4%/4.7%"), ("alternative reading", "7.2%/1.4%"),
         ("ligature", "5.5%/0.8%"), ("rare glyph code", "1.3%/0.3%"), ("uncertain space next to it", "19.1%/13.1%")]
CARRY = ("any flag", "IT reads it differently", "alternative reading", "ligature")
pc = lambda s: float(s.rstrip("%"))
f148 = lambda k: "supported" if all(pc(cell(k, n, 0)) > pc(cell(k, n, 1)) for n in CARRY) else "refuted"
asis, fix = (False, False, True), (False, True, True)
assert f148(asis) == "supported"
for n, logged in FLAGS:
    row("F148", "t153_odd.py", f"{n}, odd/other", logged, "/".join(T[asis][0][n]), "/".join(T[fix][0][n]),
        "odd words carry it more often" if n in CARRY else "not in the finding's claim", "supported", f148(fix))

ROWS = [("Voynich Herbal A, clean words", "A"), ("Voynich Herbal B, clean words", "B"), ("Voynich Herbal, clean words", "herbal")]


def f149(k):
    if float(T[k][0]["Dioscorides (control)"][5]) >= .01: return "control-failed"
    return "supported" if float(T[k][0]["Voynich Herbal, clean words"][5]) < .01 else "refuted"


def summary(k, name):
    n, ot, oo, ht, ho, p = T[k][0][name]
    return f"n {n}; odd {ot} vs {oo}; hapax {ht} vs {ho}; p {p}"


assert f149(asis) == "control-failed"
row("F149", "t153_odd.py", "Dioscorides control (decides the call)", "n 834; odd 6.0% vs 5.0%; hapax 8.4% vs 10.5%; p 0.11",
    summary(asis, "Dioscorides (control)"), summary(fix, "Dioscorides (control)"), "p < .01", "control-failed", f149(fix))
for name, tag in ROWS:
    logged = {"herbal": "n 59; odd 11.9% vs 5.0%; hapax 78.0% vs 21.7%; p 0.028"}.get(tag, "-")
    if tag == "A": logged = "n 44; odd 11.4% vs 5.3%; hapax 81.8% vs 23.1%; p 0.085"
    if tag == "B": logged = "n 15; odd 13.3% vs 5.0%; hapax 93.3% vs 29.1%; p 0.18"
    row("F149", "t153_odd.py", f"Voynich {tag} (not reached: control failed)", logged, summary(asis, name), summary(fix, name),
        "p < .01, only if the control passes", "control-failed", f149(fix))

for braces, tag in ((True, "committed loader, as F1544"), (False, "braces deleted")):
    a, b = (braces, False, False), (braces, True, False)
    row("F1544", "t153_odd.py", f"F149 without footnotes, {tag}: control", "p 1.1e-15; odd 12.0% vs 4.9%" if braces else "-",
        summary(a, "Dioscorides (control)"), summary(b, "Dioscorides (control)"), "p < .01", f149(a), f149(b))
    row("F1544", "t153_odd.py", f"F149 without footnotes, {tag}: Voynich herbal",
        "odd 12.1% vs 5.0%; p .025" if braces else "-", summary(a, "Voynich Herbal, clean words"),
        summary(b, "Voynich Herbal, clean words"), "p < .01", f149(a), f149(b))
changed = "supported" if f149((True, True, False)) != "control-failed" else "refuted unless another call changes"
row("F1544", "t153_odd.py", "T1402 verdict (at least one call changes)", "F149 control-failed to refuted",
    f"F149 control-failed to {f149((True, False, False))}", f"F149 control-failed to {f149((True, True, False))}",
    "at least one logged call changes", "supported", changed)

kept_fix = (True, True, True)
row("F152", "t153_odd.py", "any flag, odd words", "60.2%", T[True, False, True][0]["any flag"][0], T[kept_fix][0]["any flag"][0],
    "no numeric bar", "made", "-")
row("F152", "t153_odd.py", "ligature, odd/other", "7.3%/0.5%", "/".join(T[True, False, True][0]["ligature"]),
    "/".join(T[kept_fix][0]["ligature"]), "ligatures stay a class of odd spelling", "made", "-")
same = (f148(kept_fix), f149(kept_fix)) == (f148(fix), f149(fix)) == ("supported", "control-failed")
row("F152", "t153_odd.py", "T153 conclusions unchanged by the ligature fix", "unchanged", "unchanged",
    "unchanged" if same else "changed", "both loaders give the same T153 calls", "made", "made" if same else "not made")


def f192(p): return "supported" if p < .01 else "refuted"
def f197(p): return "supported" if p < .01 else "refuted" if p >= .05 else "undecided"


shares = lambda r: f"{r[0]:.2%} vs {r[1]:.2%}; p {r[2]:.3f}"
(r0, r5, *_), (n0, n5, *_) = P[True, False], P[True, True]
line = lambda s: [x.strip() for x in s.strip("|").split("|")]
a0, a5 = line(P[True, False][2]), line(P[True, False][3])
assert a0[1:] == ["6.6%", "4.8%", "0.002"] and a5 == ["5.1%", "4.3%", "0.004"], (a0, a5)
row("F192", "t184_192.py", "T190 odd share, first lines vs random line", "6.6% vs 4.8%; p .002", shares(r0), shares(n0),
    "p < .01", f192(r0[2]), f192(n0[2]))
t195 = lambda s: f"{line(s)[0]} vs {line(s)[1]}; p {line(s)[2]}"
row("F197", "t193_200.py", "T195 odd share without p, f words", "5.1% vs 4.3%; p .004", t195(P[True, False][3]), t195(P[True, True][3]),
    "p < .01 beyond p/f; p >= .05 just p/f", f197(r5[1]), f197(n5[1]))
both = lambda a, b: "supported" if f192(a[2]) == "supported" and f197(b[1]) == "supported" else "calls do not follow"
row("F1491", "t1400_reviewed.py", "both calls of F192 and F197 follow", "both supported",
    f"F192 {f192(r0[2])}, F197 {f197(r5[1])}", f"F192 {f192(n0[2])}, F197 {f197(n5[1])}", "both calls follow",
    both(r0, r5), both(n0, n5))

with open(out / "rows.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(HEAD); w.writerows(rows)
say(len(rows), "rows;", sum(r[-1] == "yes" for r in rows), "cross:", sorted({r[0] for r in rows if r[-1] == "yes"}))
(out / "run.txt").write_text(log.getvalue(), encoding="utf-8")
