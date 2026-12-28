"""T1843: T1840's combined scribe with a page-matching habit, scored beside it. Plan: results/t1843/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1843_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL STAGE
STAGE: control | reads | fit | run | sets | sethash"""
import collections, json, multiprocessing, os, random, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1840_scribe as C  # noqa: E402
from t348_vertical_avoid import cover, offsets  # noqa: E402

Z, T, S, SC, M, N, P, F, H = C.Z, C.T, C.S, C.SC, C.M, C.N, C.P, C.F, C.H
WHO, FELL, FORCED, Y = C.WHO, C.FELL, C.FORCED, C.Y
RES = HERE.parent / "results"
FIT_SEEDS, SEEDS = range(730, 733), range(735, 740)
GRID = (.25, .5)  # .75 and 1 fail the reader bar: results/t1843/plan_amendment.md
EIGHT = ("Echo peak (T549)", "Same-opening O/E (T549)", "Opening MI z in paragraphs (T549)", "Same word twice O/E (T549)",
         "Opening q>ch O/E", "Opening d>q O/E", "Split share, full section", "Whole-word share of the link")
GLANCE = [0.0]  # share of words the scribe re-picks by the page
COUNT = collections.Counter()
for g in (0.0, *GRID):
    C.SCRIBES[f"g{round(g * 100)}"] = C.SCRIBES["combined"]


def glance_of(scribe): return int(scribe[1:]) / 100 if scribe.startswith("g") else 0.0


def dice(a, b):
    """Glyph-bigram Dice similarity, word edges marked."""
    x = collections.Counter(zip(("^", *a), (*a, "$")))
    y = collections.Counter(zip(("^", *b), (*b, "$")))
    return 2 * sum((x & y).values()) / (sum(x.values()) + sum(y.values()))


def options(unit, rule):
    """(card weight, spelling, glyphs) the scribe may take from the tables on the desk; the charted table stays."""
    key = "t1843", unit, rule, tuple(N.TABLES)
    if key not in P.CANDS:
        w = N.cipher.CARD_WEIGHTS[False]
        first = [rule] if rule else list(N.TABLES)
        out = []
        for t in first:
            if len(unit) == 1: out.append((w.get(t, 0), N.G[f"unigram_{t}_{unit}"])); continue
            for t2 in N.TABLES:
                p, s = f"prefix_{t}_{unit[0]}", f"suffix_{t2}_{unit[1]}"
                g = N.G[p] + N.G[s]
                if g not in N.cipher.unigram_glyphs and not any(x != (p, s) for x in N.cipher.bigram_catalog.get(g, ())):
                    out.append((w.get(t2, 0) if rule else w.get(t, 0) * w.get(t2, 0), g))
        P.CANDS[key] = [(k, g, N.glyphs(g)) for k, g in out if k > 0]
    return P.CANDS[key]


def match(page, glyphs):
    kind, targets = page
    if kind == "open":
        t = targets[0]
        return dice(glyphs[1:], t[1:]) - (glyphs[0] == t[0])
    return max(dice(glyphs, t) for t in targets)


def hook():
    base = N.Scribe.__mro__[1]
    base.page = base.ruled = None
    inner, table = base.word, base.table

    def table_seen(self, c, state, letter):
        self.ruled = table(self, c, state, letter); return self.ruled

    def word(self, unit, last):
        self.ruled = None
        s = inner(self, unit, last)
        if not GLANCE[0] or self.page is None: return s
        if self.glance.random() >= GLANCE[0]: return s
        c = options(unit, self.ruled)
        if not c: return s
        scored = [(match(self.page, x[2]), x) for x in c]
        best = max(m for m, _ in scored)
        top = [x for m, x in scored if m == best]
        pick = self.glance.choices(top, [x[0] for x in top])[0][1]
        COUNT["glances"] += 1; COUNT["changed"] += pick != s
        return pick

    base.table, base.word = table_seen, word


def place(units, q, seed, f):
    """T1840's place, with the scribe shown the page before each word that is not run on to the last."""
    who = WHO[0]
    groups = [tuple(t for t in g if t in N.TABLES) for g in Z.parse(Y.ORDER)]
    assert all(groups)
    s = N.stream(units, "tab", q); scale = (SC.mean_len(s[:20000]) + T.added() * (1 - f)) / F.VM_[0] / (1 - f)
    sc, fuses = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
    sc.coin, mark = random.Random(f"near {seed}"), random.Random(f"head {seed}")
    joins, ends = random.Random(f"join {seed}"), random.Random(f"end {seed}")
    sc.glance, sc.page = random.Random(f"glance {seed}"), None
    COUNT.clear()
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
                except RuntimeError:
                    x = sc.rnd.choice(P.candidates(u))[0]; FORCED.append(u)
                decks[k] = sc.deck; del sc.table
                return N.glyphs(x)
            FELL.append(u)
        N.TABLES, N.cipher.CARD_WEIGHTS[False] = tables, cards
        P.CANDS, sc.deck = desk.spell, spare
        x = sc.word(u, last); spare = sc.deck
        return N.glyphs(x)

    def above(lines, cur):
        if not lines or not cur: return []
        up = lines[-1]
        return [up[cover(up, offsets(up)[0], sum(len(x) + 1 for x in cur))]]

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
                        sc.page = None
                        x = write(u, last, len(lines) % len(groups), grouped)
                        cur[-1] = cur[-1][:len(cur[-1]) - len(tail)] + x + tail; truth[-1] += u
                        cl += len(x); last = x[-1]
                    else:
                        before = cur[-1][-1] if cur else None
                        sc.page = ("mid", [cur[-1], *above(lines, cur)]) if cur else None
                        x = write(u, before, len(lines) % len(groups), grouped)
                        if who != "none" and not lines and not cur: x = (mark.choice(Z.HEADS),) + x
                        join = T.joining() and joins.random() < T.STEP["j"]
                        tail = (ends.choice(T.ENDINGS),) if T.ending() and ends.random() < T.STEP["j"] else ()
                        head = (T.CHART[N.cls(before)],) if join and before is not None else ()
                        if cur and cl + len(head) + len(x) + len(tail) > w * scale:
                            lines.append(cur); cur, cl, head = [], 0, ()
                            sc.page = ("open", [lines[-1][0]])
                            x = write(u, None, len(lines) % len(groups), who != "none")
                        cur.append(head + x + tail); truth.append(u); count += 1
                        cl += len(cur[-1]); last = x[-1]
                    sc.page = None
                    sc.hist.append(x)
                lines.append(cur); pg.append(lines)
            T_.append(pg)
    finally:
        N.TABLES, N.cipher.CARD_WEIGHTS[False] = tables, cards
        sc.page = None
    return T_, truth


def cycle(groups, head, shift, fell, forced):
    assert groups == Z.parse(Y.ORDER) and head and not shift

    def run(units, q, seed, f):
        FELL.clear(); FORCED.clear()
        out = place(units, q, seed, f)
        fell.extend(FELL); forced.extend(FORCED)
        return out
    return run


prepare = C.prepare


def prepare_glance(scribe, L, seed):
    GLANCE[0] = glance_of(scribe)
    return prepare(scribe, L, seed)


def setup():
    C.setup()
    hook()
    F.place = place
    Z.cycle = cycle
    Z.BASE_PLACE[0] = place
    C.prepare = prepare_glance


def score(job):
    job, x, files = C.score(job)
    if "undecodable" not in x: x["glances"], x["changed"] = COUNT["glances"], COUNT["changed"]
    return job, x, files


def key(job): return "|".join(map(str, job))


def load(path): return json.loads(Path(path).read_text())


def dump(name, x): (S.OUT / name).write_text(json.dumps(x, indent=1, sort_keys=True) + "\n")


def voynich(): return load(RES / "t1840/controls.json")["control_manuscript"]["voynich"]


def pool_map(jobs, tag):
    runs = {}
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        for job, x, files in pool.imap_unordered(score, jobs, 1):
            runs[key(job)] = x
            if files and tag:
                (S.OUT / tag).mkdir(exist_ok=True)
                for ext, body in zip(("lines.jsonl", "layout.json"), files):
                    (S.OUT / f"{tag}/{job[0]}_{job[1]}_seed{job[2]}.{ext}").write_text(body)
            print(len(runs), "/", len(jobs), key(job), x.get("undecodable") or (
                len(x["misses"]), round(x["recovered"], 4), round(x["four"]["mi_z"], 1), round(x["four"]["open"], 2),
                x.get("glances"), x.get("changed")), flush=True)
    return runs


# ---------------------------------------------------------------- controls

def control_zero():
    """1. No glances against T1840's committed combined B seed 720."""
    old = load(RES / "t1840/t1840.json")["runs"]["combined|B|720"]
    _, x, _ = score(("g0", "B", 720))
    x = C.plain(x)
    x.pop("glances", None); x.pop("changed", None)
    differ = sorted(k for k in set(x) | set(old) if x.get(k) != old.get(k))
    return {"values": len(old), "differ": differ, "lines": x.get("lines_sha256") == old["lines_sha256"]}


def control_negative():
    """2 to 5. The page scribe at the grid's largest g, B seed 700: a wrong key, lines shuffled in paragraphs, words shuffled in lines."""
    g = max(GRID)
    real = C.prepare
    C.prepare = lambda scribe, L, seed: (GLANCE.__setitem__(0, g), prepare(scribe, L, seed))[1]
    try: out = C.control_negative()
    finally: C.prepare = real
    out["glances"], out["changed"] = COUNT["glances"], COUNT["changed"]
    return out


def call(name): return name, globals()[name]()


def control():
    names = ("control_zero", "control_negative")
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        res = dict(pool.map(call, names, 1))
    a, d = res["control_zero"], res["control_negative"]
    ok = {"1": not a["differ"] and a["lines"], "2": d["wrong_key"] < .5, "3": d["mean_abs_z"] <= 2,
          "4": abs(d["shuffled_edge"]) <= .01, "5": d["changed"] > 0 and d["recovered"] >= .99}
    dump("controls.json", {"pass": ok, **res})
    rows = [("1", "No glances against T1840's combined B seed 720", f"{a['values'] - len(a['differ'])}/{a['values']} fields equal, "
             f"lines {'equal' if a['lines'] else 'DIFFER'}", "all equal"),
            ("2", f"Wrong key, page scribe g = {max(GRID):g}, B seed 700", f"{d['wrong_key']:.1%} read (right key {d['recovered']:.2%})", "under 50%"),
            ("3", f"Lines shuffled inside paragraphs, {Y.SHUFFLES} times", f"mean abs MI z {d['mean_abs_z']:.2f} (unshuffled {d['whole_mi_z']:.1f})",
             "at most 2"),
            ("4", "Words shuffled inside lines", f"edge MI excess {d['shuffled_edge']:+.4f} (unshuffled {d['edge']:+.3f})", "absolute value at most .01"),
            ("5", "The habit acts and the text still reads", f"{d['changed']} of {d['glances']} glances changed a spelling; {d['recovered']:.2%} read",
             "some changed; 99% read")]
    md = ["## T1843 controls", "", "| # | Control | Result | Pass bar | Pass |", "|---|---|---|---|---|"]
    md += [f"| {n} | {what} | {got} | {bar} | {'yes' if ok[n] else 'NO'} |" for n, what, got, bar in rows]
    (S.OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not all(ok.values()): sys.exit("control-failed: nothing scored")


# ---------------------------------------------------------------- traits

def rows_for(runs, scribes, L, seeds, need):
    out = []
    texts = {a: [runs[key((a, L, s))] for s in seeds] for a in scribes}
    if any("undecodable" in x for xs in texts.values() for x in xs): return None, texts
    for label, unfitted, get, inside, fmt, ref in C.traits(voynich()[L]):
        row = {"trait": label, "eight": label in EIGHT, "manuscript": fmt(ref)}
        for a, xs in texts.items():
            vals = [get(x) for x in xs]
            n = sum(bool(inside(y)) for y in vals)
            row[a] = {"text": C.spread(vals, fmt, label), "seeds_in_band": n, "in_band": n >= need}
        out.append(row)
    return out, texts


def counts(rows, texts):
    return {a: {"all": sum(r[a]["in_band"] for r in rows), "eight": sum(r[a]["in_band"] for r in rows if r["eight"]),
                "reader_min": min(x["recovered"] for x in xs),
                "changed_share": statistics.median(x["changed"] / max(1, x["words"]) for x in xs)} for a, xs in texts.items()}


def fit():
    assert all(load(S.OUT / "controls.json")["pass"].values()), "a control failed"
    assert sum(1 for x in EIGHT if x in [t[0] for t in C.traits(voynich()["B"])]) == 8
    scribes = [f"g{round(g * 100)}" for g in GRID]
    runs = pool_map([(a, "B", s) for a in scribes for s in FIT_SEEDS], None)
    rows, texts = rows_for(runs, scribes, "B", FIT_SEEDS, 2)
    c = counts(rows, texts) if rows else {}
    ok = [a for a in scribes if a in c and c[a]["reader_min"] >= .99]
    chosen = max(ok, key=lambda a: (c[a]["all"], c[a]["eight"], -glance_of(a))) if ok else None
    dump("fit.json", {"runs": runs, "rows": rows, "count": c, "chosen": chosen})
    md = ["## T1843 fit, Currier B, seeds 730 to 732", "", f"Chosen: **{chosen}**", "",
          "| g | In band (of 26) | Of the eight | Lowest share read | Words changed |", "|---|---:|---:|---:|---:|"]
    md += [f"| {glance_of(a):g} | {c[a]['all']} | {c[a]['eight']} | {c[a]['reader_min']:.2%} | {c[a]['changed_share']:.1%} |" for a in scribes if a in c]
    md += ["", "| Trait | Eight | Manuscript | " + " | ".join(f"g {glance_of(a):g}" for a in scribes) + " |", "|---|---|---:|" + "---:|" * len(scribes)]
    for r in rows or []:
        cell = lambda a: (f"**{r[a]['text']}**" if r[a]["in_band"] else r[a]["text"]) + f" [{r[a]['seeds_in_band']}/3]"
        md.append(f"| {r['trait']} | {'yes' if r['eight'] else ''} | {r['manuscript']} | " + " | ".join(cell(a) for a in scribes) + " |")
    (S.OUT / "fit.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if chosen is None: sys.exit("no g reads back at 99%: nothing held out")


def run():
    chosen = load(S.OUT / "fit.json")["chosen"]
    assert chosen
    scribes = ["g0", chosen]
    runs = pool_map([(a, L, s) for a in scribes for L in "BA" for s in SEEDS], "texts")
    judged = {}
    for L in "BA":
        rows, texts = rows_for(runs, scribes, L, SEEDS, 3)
        if rows is None: judged[L] = None; continue
        c = counts(rows, texts)
        judged[L] = {"rows": rows, "count": c, "more_all": c[chosen]["all"] > c["g0"]["all"],
                     "more_eight": c[chosen]["eight"] > c["g0"]["eight"]}
    unread = any(j is None for j in judged.values()) or any(j["count"][chosen]["reader_min"] < .99 for j in judged.values())
    if unread: verdict = "undecided"
    elif all(j["more_all"] and j["more_eight"] for j in judged.values()): verdict = "supported"
    elif not any(j["more_all"] or j["more_eight"] for j in judged.values()): verdict = "refuted"
    else: verdict = "mixed"
    dump("t1843.json", {"chosen": chosen, "runs": runs, "judged": judged, "verdict": verdict})
    md = ["## T1843 held-out results, seeds 735 to 739", "", f"Chosen g: {glance_of(chosen):g}. Verdict under the plan's rule: **{verdict}**.", "",
          "| Currier | Scribe | In band (of 26) | Of the eight | Lowest share read | Words changed |", "|---|---|---:|---:|---:|---:|"]
    for L in "BA":
        if not judged[L]: md.append(f"| {L} | | undecodable text | | | |"); continue
        for a, name in (("g0", "Combined (T1840)"), (chosen, "Page scribe")):
            c = judged[L]["count"][a]
            md.append(f"| {L} | {name} | {c['all']} | {c['eight']} | {c['reader_min']:.2%} | {c['changed_share']:.1%} |")
    for L in "BA":
        if not judged[L]: continue
        md += ["", f"### Currier {L}", "", "| Trait | Eight | Manuscript | Combined | Page scribe |", "|---|---|---:|---:|---:|"]
        for r in judged[L]["rows"]:
            cell = lambda a: (f"**{r[a]['text']}**" if r[a]["in_band"] else r[a]["text"]) + f" [{r[a]['seeds_in_band']}/5]"
            md.append(f"| {r['trait']} | {'yes' if r['eight'] else ''} | {r['manuscript']} | {cell('g0')} | {cell(chosen)} |")
    (S.OUT / "t1843.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)


def reads():
    """Readback alone at each g, B seed 700 (the controls' text); no trait is printed."""
    jobs = [(f"g{round(g * 100)}", "B", 700) for g in (0.0, *GRID)]
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        got = {key(j): {"recovered": x["recovered"], "glances": x["glances"], "changed": x["changed"]}
               for j, x, _ in pool.imap_unordered(score, jobs, 1)}
    dump("reads.json", got); print(json.dumps(got, indent=1, sort_keys=True))


def sethash():
    chosen = load(S.OUT / "fit.json")["chosen"]
    with multiprocessing.get_context("fork").Pool(2, maxtasksperchild=1) as pool:
        res = {key(job): x for job, x, _ in pool.map(score, [("g0", "B", 735), (chosen, "B", 735)], 1)}
    print(json.dumps(res, sort_keys=True))


def sets():
    res = {}
    for k in "01":
        args = [*sys.argv[1:3], str(T.BASE / f"hash{k}"), *sys.argv[4:7], "sethash"]
        r = subprocess.run([sys.executable, "-P", "-s", "-B", __file__, *args], env=os.environ | {"PYTHONHASHSEED": k},
                           capture_output=True, text=True, check=True)
        res[k] = json.loads(r.stdout.splitlines()[-1])
    held = load(S.OUT / "t1843.json")["runs"]
    out = {"identical_hash_1": res["1"] == res["0"], "equal_to_held_out": all(x == held[j] for j, x in res["0"].items())}
    dump("hashseeds.json", out); print(json.dumps(out))


if __name__ == "__main__":
    stage = sys.argv[7]
    if stage != "sethash": assert os.environ.get("PYTHONHASHSEED") in ("0", "1")
    assert not sys.flags.ignore_environment
    setup()
    {"control": control, "reads": reads, "fit": fit, "run": run, "sets": sets, "sethash": sethash}[stage]()
