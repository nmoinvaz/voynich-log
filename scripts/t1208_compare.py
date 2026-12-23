"""T1208: judge the recount against T621's published numbers and measure each unstated step.
Usage: python3 -I -B t1208_compare.py DATA_DIR REPO RUN_DIR"""
import collections, csv, json, math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import t1208_recount as rc  # noqa: E402

REPORT = "results/t621/t621.md"


def published(repo):
    """Table rows of t621.md: (table, glyph) -> (line number, inner, line, gap, share, z, gap share, gap z)."""
    out, title, audit, aii = {}, None, [], None
    for no, raw in enumerate(open(os.path.join(repo, REPORT), encoding="utf-8").read().splitlines(), 1):
        if raw.startswith("## "):
            title = raw[3:]
        cells = [c.strip().replace("−", "-") for c in raw.strip("|").split("|")]
        if len(cells) == 9 and cells[1].isdigit():
            nums = [None if c == "—" else float(c) for c in cells[4:8]]
            out[title, cells[0]] = (no, *map(int, cells[1:4]), *nums, cells[8])
        elif len(cells) == 4 and cells[0] == "Count":
            aii = (no, *map(int, cells[1:]))
        elif len(cells) == 4 and re.fullmatch(r"f\d+[rv]\d?", cells[0]):
            audit.append((no, *cells))
    return out, audit, aii


def judge(data, repo, res, pub, audit, aii):
    """Rows of checks.csv: (kind, item, published, mine, tolerance, verdict, case)."""
    rows = []

    def add(kind, item, want, got, ok, no, tol="", path=REPORT):
        rows.append((kind, item, want, got, tol, "pass" if ok else "FAIL", f"{path}:{no}"))

    replay = {(r["table"], r["glyph"]): r for r in res["replay"]}
    reps = {(r["table"], r["glyph"]): r for r in res["replicates"]}
    for key, (no, inner, line, gap, share, z, gshare, gz, verdict) in pub.items():
        item = f"{key[0]} {key[1]}"
        r = replay[key]
        for p, want in zip(rc.POS, (inner, line, gap)):
            add("count", f"{item} {p}", want, r[p], r[p] == want, no)
        for p, want_share, want_z in (("line", share, z), ("gap", gshare, gz)):
            if want_z is None:
                add("absent", f"{item} {p}", "-", "-" if p + "_z" not in r else r[p + "_z"], p + "_z" not in r, no)
                continue
            got = r[p + "_share"]
            add("share replay", f"{item} {p}", f"{want_share:+.5f}", f"{got:+.5f}", f"{got:+.5f}" == f"{want_share:+.5f}", no)
            add("z replay", f"{item} {p}", f"{want_z:+.2f}", f"{r[p + '_z']:+.2f}", f"{r[p + '_z']:+.2f}" == f"{want_z:+.2f}", no)
            mine = reps[key][p + "_z"]
            add("z judged", f"{item} {p}", f"{want_z:+.2f}", f"{mine['mean']:+.3f}",
                abs(want_z - mine["mean"]) <= 3 * mine["sd"], no, f"{3 * mine['sd']:.3f}")
        call = "Absent"
        if "line_z" in r:
            call = "Below"
            if r["line_share"] >= .02 and r["line_z"] >= 5:
                call = "Both" if r["gap_z"] >= 3 else "Line"
        add("screen", item, verdict, call, verdict == call, no)
    ch = replay["Manuscript plumes", "ch"]["line_share"]
    add("exact", "ch line share, points", "+9.55", f"{100 * ch:+.2f}", f"{100 * ch:+.2f}" == "+9.55", pub["Manuscript plumes", "ch"][0])
    for p, want in zip(rc.POS, aii[1:]):
        add("count", f"@175; after aii {p}", want, res["aii"][p], res["aii"][p] == want, aii[0])
    mine = [a for a in res["audit"] if a[4]]
    add("count", "audit rows", len(audit), len(mine), len(audit) == len(mine), audit[0][0])
    for (no, page, word, pos, ok), a in zip(audit, mine):
        add("audit", f"{page} {word}", f"{page} {word} {pos} {ok}", f"{a[0]} {a[1]} {a[2]} {a[3]}", [page, word, pos, ok] == a[:4], no)
    last = {c: [a for a in res["audit"] if a[1].endswith(c)] for c in rc.RARE}
    zl = open(os.path.join(data, "ivtff", "ZL3b-n.txt"), encoding="utf-8").read().splitlines()
    aii_rows = [a for a in last["@175;"] if a[2] == "line" and a[1].endswith("aii@175;")]
    readme = open(os.path.join(repo, "results/t621/README.md"), encoding="utf-8").read().splitlines()

    def at(text):
        return next((n for n, line in enumerate(readme, 1) if text in line), 0)

    five, three = at("Five of the six words ending"), at("@243; occurrences are standalone")
    holds = [("words ending in @175;", 6, len(last["@175;"]), five),
             ("of them line-final", 5, sum(a[2] == "line" for a in last["@175;"]), five),
             ("line-final after a literal aii", 2, len(aii_rows), five),
             ("those on f86v3", 2, sum(a[0] == "f86v3" for a in aii_rows), five),
             ("those with m as the alternate reading", 2, sum("[@175;:m]" in zl[a[5] - 1] for a in aii_rows), five),
             ("@243; occurrences, all standalone", 3, sum(a[1] == "@243;" for a in res["audit"]), three),
             ("words containing @243;", 3, sum("@243;" in a[1] for a in res["audit"]), three),
             ("@243; at line ends", 2, sum(a[2] == "line" for a in last["@243;"]), three)]
    for item, want, got, no in holds:
        add("text", item, want, got, want == got and no > 0, no, path="results/t621/README.md")
    return rows


def finding(repo, res):
    """F691's numbers, located in findings.csv."""
    for no, raw in enumerate(open(os.path.join(repo, "findings.csv"), encoding="utf-8").read().splitlines(), 1):
        if raw.startswith("F691,"):
            break
    replay = {(r["table"], r["glyph"]): r for r in res["replay"]}
    m, ch = replay["Manuscript finals", "m"], replay["Manuscript plumes", "ch"]
    planted = [replay["Finals planted", g]["line_z"] for g in rc.RARE]
    wanted = [("@175; line-final words", "5", str(replay["Manuscript finals", "@175;"]["line"])),
              ("@175; line z", "2.68", f"{replay['Manuscript finals', '@175;']['line_z']:.2f}"),
              ("ch points", "+9.55", f"{100 * ch['line_share']:+.2f}"), ("ch z", "4.56", f"{ch['line_z']:.2f}"),
              ("m z", "34.85", f"{m['line_z']:.2f}"), ("m line", "545", str(m["line"])), ("m inner", "247", str(m["inner"])),
              ("ch line", "674", str(ch["line"])), ("ch inner", "8838", str(ch["inner"])),
              ("planted finals z low", "28.8", f"{min(planted):.1f}"), ("planted finals z high", "32.3", f"{max(planted):.1f}"),
              ("planted plume z", "14.2", f"{replay['Plumes planted', 'ch']['line_z']:.1f}")]
    return [("F691", a, w, g, "", "pass" if w == g else "FAIL", f"findings.csv:{no}") for a, w, g in wanted]


VARIANTS = (("line_word", "Which word is line-final", "T328 reader keeps a-z and code words first: the last kept word"),
            ("gap_word", "Which word is before a gap", "kept word with <-> before the next kept word"),
            ("tilde", "`<~>`", "deleted with the other tags, so the words join"),
            ("excess", "Excess and its smoothing", "share of inner words with the head, (c+.5)/(n+.5 G); heads with no inner word left out"),
            ("heads", "Heads with no inner word", "left out of the position's count"),
            ("plant", "How 10% is planted", "one uniform draw per line word: <.1 @175;, <.2 @243;"))


def variants(data, res):
    """Change one convention at a time; exact moments only, on the reviewed seed's planted data."""
    path = os.path.join(data, "ivtff", "ZL3b-n.txt")

    def measure(conv):
        finals, plumes = rc.samples(rc.read_lines(path, conv), conv)
        made = rc.reviewed_data(finals, plumes, conv)
        out = {}
        for title, _, _, glyphs, _ in rc.TABLES:
            for g in glyphs:
                t = rc.Test(made[title], g, conv)
                rec = {p: t.count[p] for p in rc.POS}
                if sum(t.count.values()):
                    obs, (mean, var) = t.observed(), t.moments()
                    for p in rc.EDGES:
                        rec[p + "_share"] = (obs[p] - mean[p]) / max(t.k[p], 1)
                        rec[p + "_z"] = (obs[p] - mean[p]) / math.sqrt(var[p]) if var[p] > 1e-18 else 0.
                out[title, g] = rec
        return out, len(finals), len(plumes)

    base = measure(rc.REVIEWED)
    rows = []
    for name, step, taken in VARIANTS:
        got = measure(dict(rc.REVIEWED, **{name: rc.OTHER[name]}))
        moved = sum(got[0][k][p] != base[0][k][p] for k in base[0] for p in rc.POS)
        cells = []
        for table, g, key in (("Manuscript finals", "m", "line_share"), ("Manuscript finals", "m", "line_z"),
                              ("Manuscript finals", "m", "gap_z"), ("Manuscript plumes", "ch", "line_share"),
                              ("Manuscript plumes", "ch", "line_z"), ("Finals planted", "@175;", "line_z")):
            cells.append(f"{got[0][table, g][key]:+.4f}")
        counts = "/".join(str(got[0]["Manuscript plumes", "ch"][p]) for p in rc.POS)
        rows.append((step, taken, str(rc.OTHER[name]), moved, got[1], got[2], counts, *cells))
    cells = [f"{base[0][t, g][k]:+.4f}" for t, g, k in (("Manuscript finals", "m", "line_share"), ("Manuscript finals", "m", "line_z"),
             ("Manuscript finals", "m", "gap_z"), ("Manuscript plumes", "ch", "line_share"), ("Manuscript plumes", "ch", "line_z"),
             ("Finals planted", "@175;", "line_z"))]
    counts = "/".join(str(base[0]["Manuscript plumes", "ch"][p]) for p in rc.POS)
    rows.insert(0, ("(reviewed reading, exact moments)", "", "", 0, base[1], base[2], counts, *cells))
    return rows


def write(path, head, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(head)
        w.writerows(rows)


def main(data, repo, run):
    res = json.load(open(os.path.join(run, "recount.json"), encoding="utf-8"))
    pub, audit, aii = published(repo)
    rows = judge(data, repo, res, pub, audit, aii) + finding(repo, res)
    # Negative control: one altered count and one altered z must both fail.
    bad = dict(pub)
    key = ("Manuscript finals", "m")
    v = list(bad[key])
    v[2] += 1
    v[5] += 10
    bad[key] = tuple(v)
    caught = {(r[0], r[1]) for r in judge(data, repo, res, bad, audit, aii) if r[5] == "FAIL"} - {(r[0], r[1]) for r in rows if r[5] == "FAIL"}
    need = {("count", "Manuscript finals m line"), ("z judged", "Manuscript finals m line")}
    rows.append(("control", "altered m count and z fail", "fail", "fail" if need <= caught else "pass", "",
                 "pass" if need <= caught else "FAIL", "scripts/t1208_compare.py:1"))
    write(os.path.join(run, "checks.csv"), ("kind", "item", "published", "recount", "tolerance", "verdict", "case"), rows)
    write(os.path.join(run, "unstated.csv"), ("step", "reviewed", "other reading", "counts moved", "final words", "plume slots",
          "ch inner/line/gap", "m line share", "m line z", "m gap z", "ch line share", "ch line z", "planted @175 z"), variants(data, res))
    fails = [r for r in rows if r[5] == "FAIL"]
    print(len(rows), "checks,", len(fails), "failed", dict(collections.Counter(r[0] for r in rows)))
    for r in fails:
        print(r)


if __name__ == "__main__":
    rc.low_priority()
    main(*sys.argv[1:])
