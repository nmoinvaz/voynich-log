"""T1402: rerun the Dioscorides values of the logged tasks with the footnotes kept and removed.
Usage: t1402_wrap.py REPO BIBLES WORK DL OUTDIR

The committed loader and task functions run unchanged; only the XML the loader reads differs.
Writes kept.md and without.md (the recomputed tables), audit.csv and checks.csv to OUTDIR."""
import contextlib, csv, io, random, re, sys, time
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t153_odd as T153  # noqa: E402
import t093_094_145_146_148 as T094  # noqa: E402
import t154_initials  # noqa: E402,F401
import t177_183 as T177  # noqa: E402
import t193_200 as T193  # noqa: E402
import t215_217_218 as T215  # noqa: E402
import t226_langs as T226  # noqa: E402
import t227_228 as T228  # noqa: E402
from t221_solver2 import full_bible  # noqa: E402
from t223_solver3 import KN, pliny, lm_lines  # noqa: E402

COMMITTED = T153.dioscorides
GREEK = "Greek Dioscorides"


def strip_notes(raw):
    """Replace each outermost <note> element and its content with one space."""
    out, depth, last = [], 0, 0
    for m in re.finditer(r"<(/?)note\b[^>]*>", raw):
        if not m[1]:
            if not depth:
                out += [raw[last:m.start()], " "]
            depth += 1
        else:
            depth -= 1
            if not depth:
                last = m.end()
    assert depth == 0
    return "".join(out) + raw[last:]


class Stripped:
    """Stands in for the dl folder so that the committed loader reads the file without notes."""
    def __init__(self, path): self.path = path
    def __truediv__(self, name): return Stripped(self.path / name)
    def read_text(self, **kw): return strip_notes(self.path.read_text(**kw))


def use(keep):
    load = COMMITTED if keep else lambda dl: COMMITTED(Stripped(Path(dl)))
    for m in (T153, T094, t154_initials, T177, T193, T215, T226, T228):
        m.dioscorides = load
    return load


def t094(repo, bib, dl):
    T094.t094(dl)


def t153(repo, bib, dl):
    print("## T153\n\n| Text | Title words | Odd at title | Odd elsewhere | Hapax at title | Hapax elsewhere | p (odd enriched) |\n|---|---:|---:|---:|---:|---:|---:|")
    chs = T153.dioscorides(dl); s = T153.odd_scores([w for c in chs for w in c])
    T153.table("Dioscorides (control)", [(w, i == 0, set(), s(w)) for c in chs for i, w in enumerate(c)])


def t154(repo, bib, dl):
    print("## T154\n\n| Text | Pages | Title word recurs on its page |\n|---|---:|---:|")
    ch = t154_initials.dioscorides(dl)
    print(f"| Dioscorides (control) | {len(ch)} | {sum(c[0] in c[1:] for c in ch) / len(ch):.1%} |")


def t177(repo, bib, dl):
    T177.t177(repo, dl); T177.t179(repo)


def t199(repo, bib, dl):
    T193.t199(dl)


def t215(repo, bib, dl):
    V = {L: SC.structure(L) for L in "AB"}; tv = {L: SC.traits(V[L]) for L in "AB"}
    dw = [w for c in T215.dioscorides(dl) for w in c]; pts = {"A": dw, "B": dw[60000:]}
    pname = "Dioscorides (Greek)"
    print(f"Dioscorides words: {len(dw)}, B stretch: {len(pts['B'])}\n")
    print("## T215: model 4 tuning (edge and near repeats only)\n\n| Plaintext | k | Layout | beta | gamma | Edge | Near repeats |\n|---|---:|---|---:|---:|---:|---:|")
    final = {}
    for k in (1, 3):
        for L in "AB":
            M = T215.Model4(V[L], pts[L], k); best = None
            for beta in (1, 1.5, 2, 2.5, 3, 4):
                for gamma in (0, 3, 9, 27):
                    e, nr, d = T215.quick(M.generate(beta, gamma), tv[L])
                    if best is None or d < best[0]: best = (d, beta, gamma, e, nr)
            d, beta, gamma, e, nr = best; print(f"| {pname} | {k} | {L} | {beta} | {gamma} | {e:+.3f} | {nr:+.1%} |")
            final[(k, L)] = SC.traits(M.generate(beta, gamma))
    TEST = [c for c in SC.CORE if c not in ("edge", "near")]
    for L in "AB":
        cols = [(f"Voynich {L}", tv[L])] + [(f"Dioscorides k={k}", final[(k, L)]) for k in (1, 3)]
        print(f"\n## T215: model 4, layout {L}\n\n" + SC.table(cols, tv[L]))
    print("\n## T215: untuned core traits missed (of 7)\n\n| Plaintext | k | A | B | Matches all 7 in both |\n|---|---:|---:|---:|---|")
    for k in (1, 3):
        mA = [t for t in TEST if not SC.match(t, final[(k, "A")][t], tv["A"][t])]; mB = [t for t in TEST if not SC.match(t, final[(k, "B")][t], tv["B"][t])]
        print(f"| {pname} | {k} | {len(mA)} ({', '.join(mA) or '-'}) | {len(mB)} ({', '.join(mB) or '-'}) | {'yes' if not mA and not mB else 'no'} |")


def t226(repo, bib, dl):
    V = {L: SC.structure(L) for L in "AB"}
    n = sum(len(ln) for pg in V["B"] for para in pg for ln in para)
    ita = T226.norm(full_bible(bib, "Italian")); pl_test = pliny(dl, set(range(20, 28)))[:n]
    lm = KN(lm_lines([w for c in T226.dioscorides(dl) for w in c]))
    stem = lambda w: w[1:] if len(w) > 1 else w; core = lambda w: (w[1:-1] if len(w) > 2 else ("-",))
    M = T226.Model4(V["B"], pl_test, 1); r = random.Random(11); c = Counter(M.pt); ks = list(c); P = T226.page_lines
    ciphers = {"Control: model 4 coding Pliny 20-27": P(M.generate(3, 27), stem),
               "Control: model 4 coding Italian Bible": P(T226.Model4(V["B"], ita[200000:200000 + n], 1).generate(3, 27), stem),
               "Control: no-plaintext twin": P(M.generate(3, 27, seq=r.choices(ks, [c[k] for k in ks], k=M.n)), stem),
               "Voynich B stems": P(V["B"], stem), "Voynich B cores": P(V["B"], core), "Voynich A stems": P(V["A"], stem)}
    print(f"## T226\n\n| Cipher | {GREEK} | Its own null spread |\n|---|---:|---:|")
    for name, pages in ciphers.items():
        s = T226.score(T226.flat(pages), lm); nulls = [T226.score(T226.shuffled(pages, k), lm) for k in (1, 2)]
        print(f"| {name} | {s - sum(nulls) / 2:+.3f} | {abs(nulls[0] - nulls[1]):.3f} |")


def t228(repo, bib, dl):
    V = {L: SC.structure(L) for L in "AB"}; n = sum(len(ln) for pg in V["B"] for para in pg for ln in para)
    stem = lambda w: w[1:] if len(w) > 1 else w; core = lambda w: (w[1:-1] if len(w) > 2 else ("-",))
    ger = T228.bible_u(bib, "German"); ita = T228.bible_u(bib, "Italian"); pl = pliny(dl, set(range(20, 28)))
    dio = [w for c in T228.dioscorides(dl) for w in c]; a, b = 60000, 100000
    lm = KN(lm_lines(T228.cut(dio, [(a, a + n), (b, b + n)])))
    norm_g = T228.gain(T228.coded(V["B"], dio[a:a + n]), lm)[0]
    print(f"Cipher words: {n}. Dioscorides words: {len(dio)}; N stretch {len(dio[a:a + n])}.\n")
    print(f"Normalizers (gain on own coded stretch): {GREEK} {norm_g:+.3f}\n")
    ciphers = {"Control: coded Pliny (want Latin)": T228.coded(V["B"], pl[n:2 * n]),
               "Control: coded Italian (want Italian)": T228.coded(V["B"], ita[300000:300000 + n]),
               "Control: coded German (want German)": T228.coded(V["B"], ger[300000:300000 + n]),
               "Voynich B stems": T228.page_lines(V["B"], stem), "Voynich B cores": T228.page_lines(V["B"], core), "Voynich A stems": T228.page_lines(V["A"], stem)}
    print(f"## T228\n\n| Cipher | {GREEK} |\n|---|---:|")
    for name, pages in ciphers.items():
        print(f"| {name} | {T228.gain(pages, lm)[0] / norm_g:.2f} |")


PARTS = (t094, t153, t154, t177, t199, t215, t226, t228)


def tables(text):
    """(heading, row cells, header cells, line number) for every table row."""
    head, cols = "", None
    for no, line in enumerate(text.split("\n"), 1):
        if line.startswith("## "):
            head = line[3:]
        if not line.startswith("|"):
            cols = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if cols is None:
            cols = cells
        elif not set(line) <= set("|-: "):
            yield head, cells, cols, no


def cells(text, section, key, columns):
    """{column: (value, line)} of the first row under a heading containing section whose first cells are key."""
    for head, row, cols, no in tables(text):
        if section in head and row[:len(key)] == list(key) and all(c in cols for c in columns):
            return {c: (row[cols.index(c)], no) for c in columns}
    raise KeyError((section, key))


def sentence(text, pattern):
    for no, line in enumerate(text.split("\n"), 1):
        m = re.search(pattern, line)
        if m: return m[1], no
    raise KeyError(pattern)


def specs():
    """(task, report, value name, getter); a getter returns (value, line) from a report or a rerun."""
    out = []

    def row(task, report, section, key, columns, label):
        for c in columns:
            out.append((task, report, f"{label}: {c}", lambda t, s=section, k=key, c=c: cells(t, s, k, [c])[c]))

    r = "t093_094_145_146_148.md"
    for band in ("1", "2-3", "4-9", "10+"):
        key = ("Dioscorides, chapter titles as labels (control)", band)
        for i, name in ((2, "label types"), (3, "label share"), (4, "other types"), (5, "other share")):
            def get(t, k=key, i=i):
                for head, cs, _, no in tables(t):
                    if "T094" in head and tuple(cs[:2]) == k: return cs[i], no
                raise KeyError(k)
            out.append(("T094", r, f"band {band}: {name}", get))
    out.append(("T094", r, "bands >= 10 points lower", lambda t: sentence(t, r"Bands where labels are >= 10 points lower: control (\d+)")))
    row("T153", "t153.md", "", ("Dioscorides (control)",), ["Title words", "Odd at title", "Odd elsewhere", "Hapax at title", "Hapax elsewhere", "p (odd enriched)"], "Dioscorides")
    row("T154", "t154.md", "", ("Dioscorides (control)",), ["Pages", "Title word recurs on its page"], "Dioscorides")
    row("T177", "t177_183.md", "T177", ("Dioscorides",), ["Pages", "Types >= 20 tokens", "Median pages found / expected"], "Dioscorides")
    row("T179", "t177_183.md", "T179", ("Dioscorides (Greek)",), ["Types (>= 2 tokens)", "With a neighbor"], "Dioscorides")
    r = "t193_200.md"
    # the report heads this table with two columns of the same name, so pick by position
    for i, name in ((1, "second words"), (2, "second one-off share"), (3, "other words"), (4, "other one-off share")):
        def get(t, i=i):
            for head, cs, _, no in tables(t):
                if "T199" in head and cs[0] == "Dioscorides (control)": return cs[i], no
            raise KeyError("T199")
        out.append(("T200", r, name, get))
    r = "t215.md"
    for k in "13":
        for L in "AB":
            row("T215", r, "tuning", ("Dioscorides (Greek)", k, L), ["beta", "gamma", "Edge", "Near repeats"], f"tuning k={k} {L}")
    for L in "AB":
        for k in "13":
            for trait in [SC.LABEL[c] + (" (layout)" if c in SC.LAYOUT else "") for c in SC.CORE + SC.LAYOUT] + ["Core traits missed"]:
                row("T215", r, f"model 4, layout {L}", (trait,), [f"Dioscorides k={k}"], f"layout {L}, {trait}")
    for k in "13":
        row("T215", r, "untuned", ("Dioscorides (Greek)", k), ["A", "B", "Matches all 7 in both"], f"untuned misses k={k}")
    ciphers = ["Control: model 4 coding Pliny 20-27", "Control: model 4 coding Italian Bible", "Control: no-plaintext twin",
               "Voynich B stems", "Voynich B cores", "Voynich A stems"]
    for c in ciphers:
        row("T226", "t226.md", "T226", (c,), [GREEK], c)
    out.append(("T228", "t228.md", "normalizer", lambda t: sentence(t, rf"Normalizers.*{GREEK} ([+-][\d.]+)")))
    for c in ["Control: coded Pliny (want Latin)", "Control: coded Italian (want Italian)", "Control: coded German (want German)",
              "Voynich B stems", "Voynich B cores", "Voynich A stems"]:
        row("T228", "t228.md", "T228", (c,), [GREEK], c)
    return out


def leaders(report, section, values):
    """Per cipher: the logged row with the Dioscorides cell replaced, and which model leads it."""
    out = {}
    for head, row, cols, no in tables(report):
        if section in head:
            names = [c for c in cols[1:] if c not in ("Best", "Top", "Null spread (max)")]
            g = {c: float(row[cols.index(c)]) for c in names}
            g[GREEK] = float(values[f"{row[0]}: {GREEK}"])
            out[row[0]] = (g, max(g, key=g.get), row[-1] if section == "T228" else row[cols.index("Best")], no)
    return out


def pct(s): return float(s.rstrip("%"))


def judge(task, v, logged):
    """Finding status under the task's rule, with v the Dioscorides values and all else as logged."""
    R = lambda name: (ROOT / "results" / name).read_text(encoding="utf-8")
    if task == "T094":
        k = sum(pct(v[f"band {b}: other share"]) - pct(v[f"band {b}: label share"]) >= 10 for b in ("1", "2-3", "4-9", "10+"))
        voy = int(sentence(R("t093_094_145_146_148.md"), r"Voynich (\d+)\. Control")[0])
        return "control-failed" if k < 3 else "supported" if voy >= 3 else "refuted"
    if task == "T153":
        if float(v["Dioscorides: p (odd enriched)"]) >= .01: return "control-failed"
        p = cells(R("t153.md"), "", ("Voynich Herbal, clean words",), ["p (odd enriched)"])["p (odd enriched)"][0]
        return "supported" if float(p) < .01 else "refuted"
    if task == "T154":
        return "refuted" if pct(v["Dioscorides: Title word recurs on its page"]) > 14.7 else "name check no longer separates"
    if task in ("T177", "T179"):
        t = R("t177_183.md")
        col = "Median pages found / expected" if task == "T177" else "With a neighbor"
        get = lambda name: pct(cells(t, task, (name,), [col])[col][0])
        gens = [get("Timm generator"), get("Naibbe cipher")]; dio = pct(v[f"Dioscorides: {col}"])
        if task == "T177":
            hit = any(get(f"Voynich {L}") <= max(get("Latin Bible"), dio) and all(g - get(f"Voynich {L}") >= .05 - 1e-9 for g in gens) for L in "AB")
            return "supported" if hit else "undecided"
        ok = all(any(abs(g - get(f"Voynich {L}")) <= 5 for g in gens) and all(get(f"Voynich {L}") - x >= 10 for x in (get("Latin"), get("Italian"), dio)) for L in "AB")
        return "supported" if ok else "refuted"
    if task == "T200":
        if pct(v["second one-off share"]) - pct(v["other one-off share"]) < 10: return "control-failed"
        t = R("t193_200.md"); rows = {cs[0]: cs for h, cs, _, _ in tables(t) if "T199" in h}
        return "supported" if all(pct(rows[f"Voynich {L}"][2]) - pct(rows[f"Voynich {L}"][4]) >= 10 for L in "AB") else "refuted"
    if task == "T215":
        dio = any(v[f"untuned misses k={k}: Matches all 7 in both"] == "yes" for k in "13")
        other = any(cs[-1] == "yes" for h, cs, _, _ in tables(R("t215.md")) if "untuned" in h and not cs[0].startswith("Dio"))
        return "supported" if dio or other else "refuted"
    g = leaders(R("t226.md" if task == "T226" else "t228.md"), task, v)
    if task == "T226":
        a = g["Control: model 4 coding Pliny 20-27"][0]; twin = g["Control: no-plaintext twin"][0]
        ok = (all(n.startswith("Latin") for n in sorted(a, key=a.get)[-2:])
              and g["Control: model 4 coding Italian Bible"][1] == "Italian Bible" and max(twin.values()) <= .25 * max(a.values()))
    else:
        ok = (g["Control: coded Pliny (want Latin)"][1].startswith("Latin") and g["Control: coded Italian (want Italian)"][1] == "Italian Bible"
              and g["Control: coded German (want German)"][1] == "German Bible")
    return "controls pass" if ok else "control-failed"


LOGGED_CALL = {"T094": "control-failed", "T153": "control-failed", "T154": "refuted", "T177": "undecided", "T179": "supported",
               "T200": "control-failed", "T215": "refuted", "T226": "control-failed", "T228": "control-failed"}


if __name__ == "__main__":
    repo, bib, dl, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[4]), Path(sys.argv[5])
    mx.setup(sys.argv[1], sys.argv[4]); out.mkdir(parents=True, exist_ok=True)
    sys.argv = sys.argv[:5]  # t179 reads argv[4]
    text = {}
    for mode in ("kept", "without"):
        load = use(mode == "kept"); ch = load(dl)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            print(f"# T1402 rerun, footnotes {mode}\n\nChapters {len(ch)}, words {sum(map(len, ch))}.\n")
            for part in PARTS:
                t0 = time.time(); part(repo, bib, dl); print()
                print(f"{mode} {part.__name__}: {time.time() - t0:.0f} s", file=sys.stderr, flush=True)
        text[mode] = buf.getvalue()
        (out / f"{mode}.md").write_text(text[mode], encoding="utf-8")

    rows, checks, values = [], [], {}
    for task, report, name, get in specs():
        src = (ROOT / "results" / report).read_text(encoding="utf-8")
        logged, line = get(src); kept = get(text["kept"])[0]; without = get(text["without"])[0]
        values.setdefault(task, ({}, {}, {}))
        for d, x in zip(values[task], (logged, kept, without)): d[name] = x
        rows.append([task, name, logged, kept, without])
        checks.append([task, name, f"results/{report}:{line}", logged, kept, "pass" if logged == kept else "FAIL"])
    for task, report, label in (("T226", "t226.md", "best model"), ("T228", "t228.md", "top model")):
        src = (ROOT / "results" / report).read_text(encoding="utf-8")
        kept, without = (leaders(src, task, values[task][i]) for i in (1, 2))
        for cipher, (_, _, logged, line) in kept.items():
            name = f"{cipher}: {label}"
            rows.append([task, name, logged, kept[cipher][1], without[cipher][1]])
            checks.append([task, name, f"results/{report}:{line}", logged, kept[cipher][1], "pass" if logged == kept[cipher][1] else "FAIL"])
    bad = {c[0] for c in checks if c[5] == "FAIL"}
    calls = {}
    for task, (logged, kept, without) in values.items():
        assert judge(task, logged, logged) == LOGGED_CALL[task], task
        call = judge(task, without, logged)
        calls[task] = (LOGGED_CALL[task], "undecided" if task in bad else call,
                       "undecided" if task in bad else "yes" if call != LOGGED_CALL[task] else "no", call)
    order = list(LOGGED_CALL)
    with open(out / "audit.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "value", "logged", "with notes kept", "without notes", "call logged", "call without", "changed"])
        for row in sorted(rows, key=lambda r: order.index(r[0])):
            w.writerow(row + list(calls[row[0]][:3]))
    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["task", "value", "file:line", "logged", "with notes kept", "result"])
        w.writerows(sorted(checks, key=lambda r: order.index(r[0])))
    for task in order:
        n = sum(c[0] == task for c in checks); f = sum(c[0] == task and c[5] == "FAIL" for c in checks)
        moved = sum(r[0] == task and r[3] != r[4] for r in rows)
        print(f"{task}: {n - f}/{n} reproduced, {moved} moved, call {calls[task][0]} -> {calls[task][3]}, changed {calls[task][2]}")
