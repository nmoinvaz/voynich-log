"""T646: run each structure item's own script with only the transcription file swapped.
Plan: results/t646/plan.md.

A job is one historical script with its own arguments. Every open of ZL3b-n.txt is answered with the file of the
chosen reading, so loaders with the ZL path built in need no change. ZL gives the published run back. GC gives
GC2a in EVA letters through T442's table. IT2a is never swapped.

GC marks no drawing gaps. Loci with a gap in ZL or IT2a get a bare gap mark after their last word, which flags the
line and splits nothing (T442f's rule). T358 only asks whether a line has a gap, but reads it from the word flags,
so its file carries the mark before the last word.

Usage: t646_run.py REPO BIBLES WORK DL OUTDIR ZL|GC JOB [JOB ...]
"""
import builtins, contextlib, io, json, os, runpy, subprocess, sys, tempfile, time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
ZL = "voynich_20261028/data/ZL3b-n.txt"

# job: (script, arguments after DL). {o} is the job's output folder.
SCRIPTS = {
    "t219": ("t219_core.py", []), "t225": ("t225_grid.py", []), "t395": ("t395_slot_columns.py", ["{o}/t395.md"]),
    "t412b": ("t412b_run_lengths.py", ["{o}/t412b.md"]), "t412c": ("t412c_bench_gallows.py", ["{o}/t412c.md"]),
    "t412d": ("t412d_switch_map.py", ["{o}/t412d.md"]), "t419b": ("t419b_paradigms.py", ["{o}/t419b.md"]),
    "t419d": ("t419d_length_budget.py", ["{o}/t419d.md"]),
    "t327": ("t327_oddity_screen2.py", ["voynich"]),
    "t327c": ("t327_oddity_screen2.py", ["planted", "neg1", "neg2", "neg3", "linestyle"]),
    "t384b": ("t384_memorized.py", [ZL, "{o}/t384b.md"]), "t380": ("t380_reset_without_forms.py", [ZL, "{o}/t380.md"]),
    "t332": ("t332_strip_margin_pooled.py", []), "t330": ("t330_margin_word.py", ["{o}/t330.md"]),
    "t404": ("t404_split_words.py", ["{o}/t404.md"]), "t407": ("t407_line_unit.py", ["{o}/t407.md"]),
    "t358": ("t358_vertical_echo.py", [ZL, "{o}/t358.md"]), "t386": ("t386_copy_runs.py", ["ZL3b-n.txt", "{o}/t386.md"]),
    "t367": ("t367_word_profile.py", []), "t369": ("t368_agreement.py", ["--page"]),
    "t391": ("t391_vowel_placement.py", ["{o}/t391.md"]), "t375": ("t375_final_forms.py", [ZL, "{o}/t375.md"]),
    "t377": ("t377_paragraph_end_forms.py", [ZL, "{o}/t377.md"]),
    "t383a": ("t383_context.py", [ZL, "{o}/t383a.md", "{o}/t383a.json"]),
    "t402": ("t402_end_lock.py", ["{o}/t402.md"]), "t403": ("t403_dyslexic.py", ["{o}/t403.md"]),
    "t409": ("t409_label_closers.py", ["{o}/t409.md"]),
    "t434a": ("t434a_lookahead.py", ["{o}"]), "t434b": ("t434b_last_word_fill.py", ["{o}"]),
    "t434g": ("t434g_split_words.py", ["{o}"]), "t434i": ("t434i_page_end.py", ["{o}"]),
    "t434k": ("t434k_narrow_lines.py", ["{o}"]), "t434l": ("t434l_widows.py", ["{o}"]),
    "t643": ("t643_order.py", []),
}


def item3():
    """T389's item 3: T335's direction z in A and B with T389's threshold."""
    import t389_panel as P
    import t325_oddity_screen as T
    P.setup(sys.argv[1], sys.argv[2], sys.argv[4])
    rows, hdr = T.zl_lines(P.CTX["repo"]), T.headers(P.CTX["repo"])
    print(json.dumps(P.item3(dict(P={l: T.build(rows, l, hdr) for l in "AB"})), indent=1))


def t326():
    """T326 through T414's replay of it, which leaves out only the context rows that need the archive's generator."""
    import mx
    import t325_oddity_screen as T
    import t414_p1b as R
    mx.setup(sys.argv[1], sys.argv[4])
    repo = Path(sys.argv[1]).resolve(); rows, hdr = T.zl_lines(repo), T.headers(repo)
    out, rule = R.item5({l: T.build(rows, l, hdr) for l in "AB"}, R.pliny(Path(sys.argv[4]), range(20, 28)))
    print(json.dumps(dict(rule=rule, rows=out), indent=1))


def t194():
    import t193_200 as M
    M.vx.setup(sys.argv[1], sys.argv[4]); M.t194()


def t611(reading):
    """T611's main block. Its F679 check compares the text with ZL's own counts, so it runs on ZL only."""
    import t611_openings as M
    repo = Path(sys.argv[1]); M.vx.setup(repo, sys.argv[4]); src = repo / ZL
    data = list(M.sample(repo, src))
    if reading == "ZL": M.reproduce(data, False)
    M.report(data); M.remainders(src)


def t636(reading):
    """T636's main block. Its T635 baseline holds ZL's and IT2a's own values; for GC only its enumeration part can run."""
    import t636_roles as M
    if reading == "GC":
        full = M.baseline
        def gc_baseline(d, name, mutate):
            try: return full(d, name, mutate)
            except ValueError as e:
                if name != "ZL3b" or "T635 baseline" not in str(e): raise
                return [M.gallows(d, M.expected(d)), float("nan")]
        M.baseline = gc_baseline
    M.main(Path(sys.argv[1]), "")


def t630(reading, out):
    """T630's stages in order. Stage repro and its limits are ZL's logged values, so GC takes them from the ZL run."""
    sys.argv[5:] = [str(out), "repro"]
    import t630_alternation as W
    T = W.T
    if reading == "ZL": T.O.repro()
    else:
        (out / "repro.json").write_text((out.parent / "zl/repro.json").read_text())
        a = {L: T.Data(T.O.load(L)) for L in "AB"}
        print("GC adjacent same-page pairs", {L: int(len(d.idx_all1)) for L, d in a.items()}, flush=True)
    for L in "AB": T.ctl(L)
    T.ctlreport(); W.relabel("controls.md", "controls.md")
    c = json.loads((out / "controls.json").read_text())
    if reading == "GC":  # control 1 is ZL's logged values and was met by the ZL run
        c["pass"] = c["c2"]; (out / "controls.json").write_text(json.dumps(c) + "\n")
    for L in "AB": T.run(L)
    T.report(); W.relabel("t612.md", "t630.md"); (out / "t612.md").unlink()


CALLS = {"item3": item3, "t326": t326, "t194": t194, "t611": t611, "t636": t636, "t630": t630}


def gc_file(dl, out, inside=False):
    """GC2a in EVA letters, with gap loci of ZL or IT2a flagged."""
    import t442_ivtff as V
    import t442_load as G
    V.render(Path(dl) / "ivtff" / G.NATIVE["GC"], G.tables()["GC"], out)
    gaps = G.gap_loci(dl); lines, n = [], 0
    for raw in Path(out).read_text(encoding="utf-8").splitlines():
        m = V.LOCUS.match(raw)
        if m and m[4].startswith("P") and (m[1], int(m[2])) in gaps:
            head, text = raw[:m.start(5)], m[5]
            k = text.rfind(".")
            text = text[:k] + "<->" + text[k + 1:] if inside and k > 0 else text + "<->"
            raw = head + text; n += 1
        lines.append(raw)
    Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    return n


def swap(target):
    """Answer every open of ZL3b-n.txt with target; return the list of served opens."""
    real, seen = builtins.open, []

    def opener(file, *a, **k):
        if isinstance(file, (str, os.PathLike)) and os.path.basename(os.fspath(file)) == "ZL3b-n.txt":
            seen.append(os.fspath(file)); file = target
        return real(file, *a, **k)
    builtins.open = io.open = opener
    return seen


def child(job, reading, target, out):
    out = Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    keep = sys.argv[1:5]; seen = swap(target)
    if job in SCRIPTS:
        script, args = SCRIPTS[job]
        sys.argv = [str(HERE / script)] + keep + [a.format(o=out) for a in args]
        runpy.run_path(sys.argv[0], run_name="__main__")
    else:
        sys.argv = [str(HERE / "t646_run.py")] + keep
        f = CALLS[job]
        if job == "t630": f(reading, out)
        elif job in ("t611", "t636"): f(reading)
        else: f()
    sys.stdout.flush(); print(f"[{job}] ZL3b-n.txt opened {len(seen)} times, served {Path(target).name}", file=sys.stderr)
    if not seen: raise SystemExit("the script never opened the swapped file")


def main():
    repo, bib, work, dl, outdir, reading, *jobs = sys.argv[1:]
    if jobs[:1] == ["--child"]: return child(jobs[1], reading, jobs[2], outdir)
    outdir = Path(outdir).resolve(); outdir.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        files = {}
        for inside in (False, True):
            f = Path(tmp) / ("GC-eva-inside.txt" if inside else "GC-eva.txt")
            if reading == "GC": gc_file(dl, f, inside)
            files[inside] = f if reading == "GC" else Path(repo).resolve() / ZL
        for job in jobs:
            t = time.time(); log = outdir / f"{job}.log"
            cmd = [sys.executable, "-I", "-B", __file__, repo, bib, work, dl, str(outdir), reading, "--child", job, str(files[job == "t358"])]
            with open(outdir / f"{job}.out", "w") as o, open(log, "w") as e:
                rc = subprocess.run(cmd, stdout=o, stderr=e).returncode
            with open(outdir / "runs.log", "a") as h: print(f"{job} {reading} exit {rc} {time.time() - t:.0f}s", file=h)
            print(f"{job} {reading} exit {rc} {time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    main()
