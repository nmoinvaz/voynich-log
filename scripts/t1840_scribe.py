"""T1840: T1839's scribe with T1837's first-word line cycle, scored beside T535. Plan: results/t1840/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1840_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL STAGE
STAGE: control | run | sets | sethash"""
import collections, hashlib, json, math, multiprocessing, os, random, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1837_scribe as Y  # noqa: E402
import t1839_scribe as X  # noqa: E402

Z, T, S, SC, G4 = Y.Z, X.T, X.S, X.SC, Y.G4
M, N, P, F, H, T448 = Z.M, Z.N, Z.P, Z.F, Z.H, Z.T448
RES = HERE.parent / "results"
SEEDS = range(720, 725)
# scribe: T1836 cell (arm, joining strength, tables, chart strictness), words that take the line's group
SCRIBES = {"t535": (X.T535, "none"), "combined": (("join", .1, 4, .9), "first")}
WHO = Y.WHO
FELL, FORCED = [], []
HASH_JOBS = [("t535", "B", 720), ("combined", "B", 720)]
PAIRS = [f"{a}>{b}" for a, b in Z.PAIRS]


def place(units, q, seed, f):
    """T1836's place (joining step) and T1837's (table group by line) in one loop."""
    who = WHO[0]
    groups = [tuple(t for t in g if t in N.TABLES) for g in Z.parse(Y.ORDER)]  # only the tables on the desk
    assert all(groups)
    s = N.stream(units, "tab", q); scale = (SC.mean_len(s[:20000]) + T.added() * (1 - f)) / F.VM_[0] / (1 - f)
    sc, fuses = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
    sc.coin, mark = random.Random(f"near {seed}"), random.Random(f"head {seed}")
    joins, ends = random.Random(f"join {seed}"), random.Random(f"end {seed}")
    tables, cards = N.TABLES, N.cipher.CARD_WEIGHTS[False]
    decks, spare = [[] for _ in groups], []
    T_, truth, i, last, base = [], [], 0, None, None

    def write(u, last, k, grouped):
        nonlocal spare
        if who == "none": return N.glyphs(sc.word(u, last))
        desk = base; desk.use()
        if grouped:
            tabs = groups[k]
            N.TABLES, N.cipher.CARD_WEIGHTS[False] = list(tabs), {t: v for t, v in cards.items() if t in tabs}
            P.CANDS = desk.groups.setdefault(tabs, {})
            if Z.spells(desk, tabs, u):
                sc.deck = decks[k]
                sc.table = lambda c, state, letter: t if (t := N.Scribe.table(sc, c, state, letter)) in tabs else None
                try: x = sc.word(u, last)
                except RuntimeError:  # a small deck deals its cards in turn and may never deal the pair
                    x = sc.rnd.choice(P.candidates(u))[0]; FORCED.append(u)
                decks[k] = sc.deck; del sc.table
                return N.glyphs(x)
            FELL.append(u)
        N.TABLES, N.cipher.CARD_WEIGHTS[False] = tables, cards
        P.CANDS, sc.deck = desk.spell, spare
        x = sc.word(u, last); spare = sc.deck
        return N.glyphs(x)

    try:
        for sk in F.SK_[0]:
            base = Z.CUR[0]
            pg = []
            sc.hist = collections.deque(maxlen=P.W)
            for n, w in sk:
                lines, cur, cl, count, tail = [], [], 0, 0, ()
                while True:
                    fuse = bool(f and cur and fuses.random() < f)
                    if count == n and not fuse: break
                    if i == len(units): raise RuntimeError("plaintext used up")
                    u = units[i]; i += 1
                    first = not cur or (fuse and len(cur) == 1)
                    grouped = who == "all" or (who == "first" and first)
                    if fuse:
                        x = write(u, last, len(lines) % len(groups), grouped)
                        cur[-1] = cur[-1][:len(cur[-1]) - len(tail)] + x + tail; truth[-1] += u
                        cl += len(x); last = x[-1]
                    else:
                        before = cur[-1][-1] if cur else None
                        x = write(u, before, len(lines) % len(groups), grouped)
                        if who != "none" and not lines and not cur: x = (mark.choice(Z.HEADS),) + x
                        join = T.joining() and joins.random() < T.STEP["j"]
                        tail = (ends.choice(T.ENDINGS),) if T.ending() and ends.random() < T.STEP["j"] else ()
                        head = (T.CHART[N.cls(before)],) if join and before is not None else ()
                        if cur and cl + len(head) + len(x) + len(tail) > w * scale:
                            lines.append(cur); cur, cl, head = [], 0, ()
                            x = write(u, None, len(lines) % len(groups), who != "none")
                        cur.append(head + x + tail); truth.append(u); count += 1
                        cl += len(cur[-1]); last = x[-1]
                    sc.hist.append(x)
                lines.append(cur); pg.append(lines)
            T_.append(pg)
    finally:
        N.TABLES, N.cipher.CARD_WEIGHTS[False] = tables, cards
    return T_, truth


def cycle(groups, head, shift, fell, forced):
    """Stands in for Z.cycle, so T1833's generate and run_job call the merged loop."""
    assert groups == Z.parse(Y.ORDER) and head and not shift

    def run(units, q, seed, f):
        FELL.clear(); FORCED.clear()
        out = place(units, q, seed, f)
        fell.extend(FELL); forced.extend(FORCED)
        return out
    return run


def setup():
    T.setup()
    assert P is T.H
    F.place = place
    Z.cycle = cycle
    use = M.Desk.use

    def use_desk(d):
        use(d); Z.CUR[0] = d
        if not hasattr(d, "turns"): d.turns, d.groups, d.can = {}, {}, {}

    M.Desk.use = use_desk
    Z.BASE_PLACE[0] = place
    Z.CHOSEN.append(Y.ORDER)


def plain(x): return json.loads(json.dumps(x))


def load(path): return json.loads(Path(path).read_text())


def dump(name, x): (S.OUT / name).write_text(json.dumps(x, indent=1, sort_keys=True) + "\n")


def sha(text): return hashlib.sha256(text.encode()).hexdigest()


def forked(fn, *a):
    with multiprocessing.get_context("fork").Pool(1, maxtasksperchild=1) as pool: return pool.apply(fn, a)


def prepare(scribe, L, seed):
    """Set the scribe up for one text."""
    cell, who = SCRIBES[scribe]
    n, f, L, seed = T.put((*cell, L, seed))
    S.WORK = T.BASE / scribe
    S.put(n, f)
    WHO[0] = who
    FELL.clear(); FORCED.clear()
    return n


def written(scribe, L, seed):
    """One text, its plaintext units and the desks that read it."""
    n = prepare(scribe, L, seed)
    T_, truth = S.E.generate(("full", L, seed))[0]
    ds, count = M.desks("revise", L, S.E.CELL["r"], seed)
    assert all(set(c.split("_")[1] for c in d.G) == set(S.T.ORDER[:n]) for d in ds)
    return T_, truth, ds, count


def score(job):
    scribe, L, seed = job
    try: T_, truth, ds, count = written(scribe, L, seed)
    except (RuntimeError, ValueError) as e: return job, {"undecodable": str(e)}, None
    habit, fell, forced = H.COUNT["habit"], len(FELL), len(FORCED)
    lines, paras = G4.view(T_, L)
    text, layout = F.dump(T_), Z.S22.layout(T_)
    excess = T.excess(T_)
    x = {**Z.committed(T_, truth, L, ds, count), "habit": habit, "fell": fell, "forced": forced,
         "words": len(SC.words(T_)), "lines": len(N.flat(T_)), "split_full": S.C.joins(SC.words(T_))[1],
         "four": G4.four(lines, paras, L), **Z.ties(Z.pages_of(paras)),
         "excess": excess, "junction_share": excess / T.LATIN, "obeys_join": T.obeys(T_)["join"],
         "lines_sha256": sha(text), "layout_sha256": sha(layout)}
    x["recovered"] = M.recover(Z.stripped(T_), truth, L, ds)
    return job, plain(x), (text, layout)


def key(job): return "|".join(map(str, job))


# ---------------------------------------------------------------- controls

def control_off():
    """1. The cycle off against T1839's committed B seed 700."""
    old = load(RES / "t1839/heldout.json")
    job = (*SCRIBES["combined"][0], "B", 700)
    k = T.key(job)
    WHO[0] = "none"
    _, x, more = T.score_text(job)
    x, more = plain(x), plain(more)
    differ = sorted(f for f in set(x) | set(old["texts"][k]) if x.get(f) != old["texts"][k].get(f))
    return {"record": k, "values": len(old["texts"][k]), "differ": differ, "extra_equal": more == old["extra"][k],
            "lines": x.get("lines_sha256") == old["texts"][k]["lines_sha256"],
            "layout": x.get("layout_sha256") == old["texts"][k]["layout_sha256"]}


def control_cycle():
    """2. Joining off and six tables against T1837's committed B seed 700."""
    old = load(RES / "t1837/t1837.json")["runs"]["first|B|700"]
    prepare("t535", "B", 700)
    WHO[0] = "first"
    Z.OUT = T.BASE / "control2"; Z.OUT.mkdir(parents=True, exist_ok=True)
    x = Z.run_job(("first", "B", 700))[1]
    same = {e: (Z.OUT / f"first_B_seed700.{e}").read_text() == (RES / f"t1837/first_B_seed700.{e}").read_text()
            for e in ("lines.jsonl", "layout.json")}
    return {"values": len(old), "differ": sorted(f for f in set(x) | set(old) if x.get(f) != old.get(f)),
            "lines": same["lines.jsonl"], "layout": same["layout.json"]}


def control_manuscript():
    """3. The measures on the manuscript against their committed values."""
    ms = plain(Z.manuscript())
    old = load(RES / "t1833/t1833.json")["voynich"]
    zl, hdr = G4.voy_lines(M.vx.REPO / "voynich_20261028/data/ZL3b-n.txt"), G4.headers(M.vx.REPO)
    rows, r = G4.zl_lines(M.vx.REPO), random.Random(358)
    G4.echo(zl, r)  # one stream over A+B, A, B, as T358 ran
    four, logged = {}, {}
    for L in "AB":
        four[L] = x = {**G4.echo([l for l in zl if l[0] == L], r), **G4.openings(G4.Q.T.build(rows, L, hdr), L)}
        logged[L] = {k: round(x[k], 3 if k == "peak" else 1 if k == "mi_z" else 2) == v for k, v in G4.LOGGED[L].items()}
    share = {L: T.excess(SC.structure(L)) / T.LATIN for L in "AB"}
    voy = {L: {**plain(S.voynich(L)), "four": four[L], **ms[L], "junction_share": share[L]} for L in "AB"}
    committed = load(RES / "t1839/heldout.json")["voynich"]
    return {"voynich": voy, "pairs_and_mi": {L: all(ms[L][k] == old[L][k] for k in ("pairs", "mi")) for L in "AB"},
            "four": logged, "measures": {L: plain(S.voynich(L)) == committed[L] for L in "AB"},
            "share": [f"{share[L]:.0%}" for L in "AB"]}


def control_negative():
    """4 to 6. The combined scribe's B seed 700 under a wrong key and two shuffles."""
    L = "B"
    T_, truth, ds, _ = written("combined", L, 700)
    rnd, made, wrong = random.Random(1840), {}, []
    for d in ds:
        if id(d) not in made:
            tab = dict(d.G)
            for role in M.ROLES:
                codes = [c for c in tab if M.column(c) == role]
                spellings = [tab[c] for c in codes]
                rnd.shuffle(spellings)
                tab.update(zip(codes, spellings))
            made[id(d)] = M.Desk(tab)
        wrong.append(made[id(d)])
    right, bad = (M.recover(Z.stripped(T_), truth, L, k) for k in (ds, wrong))
    lines, paras = G4.view(T_, L)
    zs = []
    for i in range(Y.SHUFFLES):
        r = random.Random(f"neg {i}")
        zs.append(G4.openings([dict(p, lines=r.sample(p["lines"], len(p["lines"]))) for p in paras], L)["mi_z"])
    r = random.Random("neg 0")
    mixed = [[[r.sample(ln, len(ln)) for ln in para] for para in pg] for pg in T_]
    heads = [para[0][0][0] in Z.HEADS for pg in T_ for para in pg]
    return {"recovered": right, "wrong_key": bad, "whole_mi_z": G4.openings(paras, L)["mi_z"], "shuffled_mi_z": zs,
            "mean_abs_z": statistics.mean(map(abs, zs)), "edge": Z.traits(T_, L)["t448"]["edge"],
            "shuffled_edge": Z.traits(mixed, L)["t448"]["edge"], "paragraphs_with_gallows_head": sum(heads) / len(heads),
            "fell": len(FELL), "forced": len(FORCED)}


def call(name): return name, globals()[name]()


def control():
    names = ("control_off", "control_cycle", "control_manuscript", "control_negative")
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        res = dict(pool.map(call, names, 1))
    a, b, c, d = (res[n] for n in names)
    exact = lambda x: not x["differ"] and x["lines"] and x["layout"]
    ok = {"1": exact(a) and a["extra_equal"], "2": exact(b),
          "3": all(c["pairs_and_mi"].values()) and all(all(v.values()) for v in c["four"].values())
               and all(c["measures"].values()) and c["share"] == ["27%", "18%"],
          "4": d["wrong_key"] < .5, "5": d["mean_abs_z"] <= 2, "6": abs(d["shuffled_edge"]) <= .01}
    dump("controls.json", {"pass": ok, **res})
    rows = [("1", "Cycle off against T1839, B seed 700", f"{a['values'] - len(a['differ'])}/{a['values']} fields equal, extra "
             f"{'equal' if a['extra_equal'] else 'DIFFERS'}, lines {'equal' if a['lines'] else 'DIFFER'}, layout {'equal' if a['layout'] else 'DIFFERS'}",
             "all equal"),
            ("2", "Joining off, 6 tables against T1837, B seed 700", f"{b['values'] - len(b['differ'])}/{b['values']} values equal, lines "
             f"{'identical' if b['lines'] else 'DIFFER'}, layout {'identical' if b['layout'] else 'DIFFERS'}", "all equal"),
            ("3", "Measures on the manuscript", f"pairs and MI {c['pairs_and_mi']}, T549 four {all(all(v.values()) for v in c['four'].values())}, "
             f"other measures {c['measures']}, share {' and '.join(c['share'])}", "equal; 27% and 18%"),
            ("4", "Wrong key, combined B seed 700", f"{d['wrong_key']:.1%} read (right key {d['recovered']:.2%})", "under 50%"),
            ("5", f"Lines shuffled inside paragraphs, {Y.SHUFFLES} times", f"mean abs MI z {d['mean_abs_z']:.2f} (unshuffled {d['whole_mi_z']:.1f})",
             "at most 2"),
            ("6", "Words shuffled inside lines", f"edge MI excess {d['shuffled_edge']:+.4f} (unshuffled {d['edge']:+.3f})", "absolute value at most .01")]
    md = ["## T1840 controls", "", "| # | Control | Result | Pass bar | Pass |", "|---|---|---|---|---|"]
    md += [f"| {n} | {what} | {got} | {bar} | {'yes' if ok[n] else 'NO'} |" for n, what, got, bar in rows]
    (S.OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not all(ok.values()): sys.exit("control-failed: nothing scored")


# ---------------------------------------------------------------- traits

def traits(v):
    """(label, unfitted, value of a text, whether a value is in band, format) against one language's manuscript values."""
    within = lambda ref, share: lambda x: x is not None and abs(x - ref) <= share * ref
    near = lambda ref, width: lambda x: abs(x - ref) <= width
    out = []
    for k in T448.KEYS:
        out.append((SC.LABEL[k], False, lambda x, k=k: x["t448"][k], lambda y, k=k: SC.match(k, y, v["t448"][k]),
                    lambda y, k=k: T448.fmt(k, y), v["t448"][k]))
    four, two = v["four"], "{:.2f}".format
    out += [("Echo peak (T549)", True, lambda x: x["four"]["peak"], lambda y: G4.PEAK[0] <= y <= G4.PEAK[1], "{:+.3f}".format, four["peak"]),
            ("Same-opening O/E (T549)", True, lambda x: x["four"]["open"], near(four["open"], G4.OPEN_TOL), two, four["open"]),
            ("Opening MI z in paragraphs (T549)", False, lambda x: x["four"]["mi_z"], within(four["mi_z"], .25), "{:.1f}".format, four["mi_z"]),
            ("Same word twice O/E (T549)", True, lambda x: x["four"]["word"], near(four["word"], G4.WORD_TOL), two, four["word"])]
    for k in [*PAIRS, "gal>gal"]:
        label = "Gallows after gallows O/E" if k == "gal>gal" else f"Opening {k} O/E"
        out.append((label, k == "o>q", lambda x, k=k: x["pairs"][k]["oe"], within(v["pairs"][k]["oe"], .25), two, v["pairs"][k]["oe"]))
    gates = v["gates"]
    out += [("Opening MI z, line 1 to line 2", True, lambda x: x["mi"]["l1"]["z"], lambda y: abs(y) < 2, "{:.1f}".format, v["mi"]["l1"]["z"]),
            ("Singletons", True, lambda x: x["gates"]["single"], within(gates["single"], .10), "{:.1%}".format, gates["single"]),
            ("Split share, full section", False, lambda x: x["split_full"], within(v["split"], .25), "{:.1%}".format, v["split"]),
            ("h2, characters / glyphs", True, lambda x: [x["gates"]["h2c"], x["gates"]["h2g"]],
             lambda y: abs(y[0] - gates["h2c"]) <= .15 and abs(y[1] - gates["h2g"]) <= .15,
             lambda y: f"{y[0]:.3f} / {y[1]:.3f}", [gates["h2c"], gates["h2g"]]),
            ("Whole-word share of the link", False, lambda x: x["junction_share"], within(v["junction_share"], .25), "{:.0%}".format,
             v["junction_share"])]
    assert len(out) == 26 and sum(t[1] for t in out) == 7
    return out


def middle(xs):
    if isinstance(xs[0], list): return [statistics.median(c) for c in zip(*xs)]
    return statistics.median(xs)


def spread(xs, fmt, label):
    if label == SC.LABEL["drift"]: return fmt(middle(xs))
    if isinstance(xs[0], list): return fmt(middle(xs))
    lo, hi = fmt(min(xs)), fmt(max(xs))
    return fmt(middle(xs)) if lo == hi else f"{fmt(middle(xs))} ({lo} to {hi})"


def judge(runs, voy):
    """Per language and trait: each scribe's values and seeds in band; then the counts and the plan's verdict."""
    out = {}
    for L in "AB":
        rows, texts = [], {a: [runs[key((a, L, s))] for s in SEEDS] for a in SCRIBES}
        texts = {a: [x for x in xs if "undecodable" not in x] for a, xs in texts.items()}
        if not all(len(xs) >= 3 for xs in texts.values()): out[L] = None; continue
        for label, unfitted, get, inside, fmt, ref in traits(voy[L]):
            row = {"trait": label, "unfitted": unfitted, "manuscript": fmt(ref)}
            for a, xs in texts.items():
                vals = [get(x) for x in xs]
                n = sum(bool(inside(y)) for y in vals)
                row[a] = {"text": spread(vals, fmt, label), "seeds_in_band": n, "in_band": n >= 3}
            rows.append(row)
        count = {a: {"all": sum(r[a]["in_band"] for r in rows), "unfitted": sum(r[a]["in_band"] for r in rows if r["unfitted"]),
                     "misses_of_12": statistics.median(len(x["misses"]) for x in xs),
                     "reader_min": min(x["recovered"] for x in xs)} for a, xs in texts.items()}
        for a, c in count.items(): c["all_with_reader"] = c["all"] + (c["reader_min"] >= .99)
        out[L] = {"traits": rows, "count": count,
                  "H1": count["combined"]["all"] > count["t535"]["all"],
                  "H2": count["combined"]["unfitted"] > count["t535"]["unfitted"]}
    unreadable = any("undecodable" in x for x in runs.values()) or \
        any(x["recovered"] < .99 for k, x in runs.items() if k.startswith("combined|") and "undecodable" not in x)
    if unreadable or None in out.values(): verdict = "undecided"
    elif all(out[L]["H1"] and out[L]["H2"] for L in "AB"): verdict = "supported"
    elif not any(out[L]["H1"] for L in "AB"): verdict = "refuted"
    else: verdict = "mixed"
    return out, verdict


def report(judged, verdict):
    md = ["## T1840 held-out results, seeds 720 to 724", "", f"Verdict under the plan's rule: **{verdict}**.", "",
          "Each cell is the median over seeds with the range, then the seeds in band. **Bold** marks a trait in band (3 seeds or more).", ""]
    md += ["| Currier | Scribe | In band (of 26) | Unfitted in band (of 7) | With the reader bar (of 27) | Median misses (of 12) | Lowest share read |",
           "|---|---|---:|---:|---:|---:|---:|"]
    for L in "BA":
        for a, name in (("t535", "T535"), ("combined", "Combined")):
            c = judged[L]["count"][a]
            md.append(f"| {L} | {name} | {c['all']} | {c['unfitted']} | {c['all_with_reader']} | {c['misses_of_12']:g} | {c['reader_min']:.2%} |")
    for L in "BA":
        md += ["", f"### Currier {L}", "", "| Trait | Unfitted | Manuscript | T535 | Combined |", "|---|---|---:|---:|---:|"]
        for r in judged[L]["traits"]:
            cell = lambda a: (f"**{r[a]['text']}**" if r[a]["in_band"] else r[a]["text"]) + f" [{r[a]['seeds_in_band']}/5]"
            md.append(f"| {r['trait']} | {'yes' if r['unfitted'] else ''} | {r['manuscript']} | {cell('t535')} | {cell('combined')} |")
    (S.OUT / "t1840.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)


# ---------------------------------------------------------------- run

def run():
    ctl = load(S.OUT / "controls.json")
    assert all(ctl["pass"].values()), "a control failed"
    voy = ctl["control_manuscript"]["voynich"]
    jobs = [(a, L, s) for a in SCRIBES for L in "BA" for s in SEEDS]
    runs = {}
    (S.OUT / "texts").mkdir(exist_ok=True)
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        for job, x, files in pool.imap_unordered(score, jobs, 1):
            runs[key(job)] = x
            if files and job[0] == "combined":
                for ext, body in zip(("lines.jsonl", "layout.json"), files):
                    (S.OUT / f"texts/{job[1]}_seed{job[2]}.{ext}").write_text(body)
            print(len(runs), "/", len(jobs), key(job), x.get("undecodable") or (len(x["misses"]), x["misses"], round(x["recovered"], 4),
                  round(x["four"]["mi_z"], 1), round(x["t448"]["edge"], 3)), flush=True)
    judged, verdict = judge(runs, voy)
    dump("t1840.json", {"voynich": voy, "runs": runs, "judged": judged, "verdict": verdict})
    report(judged, verdict)


def sethash():
    """The set-order texts under the caller's PYTHONHASHSEED."""
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        res = {key(job): x for job, x, _ in pool.map(score, HASH_JOBS, 1)}
    print(json.dumps(res, sort_keys=True))


def sets():
    res = {}
    for k in "01234":
        args = [*sys.argv[1:3], str(T.BASE / f"hash{k}"), *sys.argv[4:7], "sethash"]
        r = subprocess.run([sys.executable, "-P", "-s", "-B", __file__, *args], env=os.environ | {"PYTHONHASHSEED": k},
                           capture_output=True, text=True, check=True)
        res[k] = json.loads(r.stdout.splitlines()[-1])
        print("PYTHONHASHSEED", k, "identical" if res[k] == res["0"] else "DIFFERS", flush=True)
    held = load(S.OUT / "t1840.json")["runs"]
    out = {"identical_to_seed_0": {k: res[k] == res["0"] for k in "1234"},
           "equal_to_held_out": all(x == held[j] for j, x in res["0"].items()),
           "differing": {k: res[k] for k in "1234" if res[k] != res["0"]}}
    dump("hashseeds.json", out)
    print(json.dumps({k: v for k, v in out.items() if k != "differing"}))


if __name__ == "__main__":
    stage = sys.argv[7]
    if stage != "sethash": assert os.environ.get("PYTHONHASHSEED") in ("0", "1")
    assert not sys.flags.ignore_environment
    setup()
    {"control": control, "run": run, "sets": sets, "sethash": sethash}[stage]()
