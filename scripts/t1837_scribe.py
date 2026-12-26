"""T1837: T1833's scribe, changing table groups only for each line's first word. Plan: results/t1837/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t1837_scribe.py REPO BIBLES WORK DL OUTDIR SLOTDL STAGE
STAGE: control | run"""
import collections, json, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t1833_scribe as Z  # noqa: E402

M, N, P, F, SC, S22, G4, T448 = Z.M, Z.N, Z.P, Z.F, Z.SC, Z.S22, Z.G4, Z.T448
RES = HERE.parent / "results"
SAVED = RES / "t1833"
ORDER = "beta3+gamma2|beta1+gamma1|alpha+beta2"
SEEDS, SHUFFLES = range(700, 705), 20
WHO = [None]  # which words of a line take the group: "none", "first" or "all"


def cycle(groups, head, shift, fell, forced):
    """Z.cycle, with the group used only for the words WHO names. Other words are written as T535 writes them."""
    assert not shift

    def place(units, q, seed, f):
        who = WHO[0]
        s = N.stream(units, "tab", q); scale = SC.mean_len(s[:20000]) / F.VM_[0] / (1 - f)
        sc, join = N.Scribe("tab", q, seed), random.Random(f"fuse {seed}")
        sc.coin, mark = random.Random(f"near {seed}"), random.Random(f"head {seed}")
        tables, cards = N.TABLES, N.cipher.CARD_WEIGHTS[False]
        decks, spare = [[] for _ in groups], []
        T_, truth, i, last, base = [], [], 0, None, None

        def write(u, last, k, grouped):
            nonlocal spare
            desk = base; desk.use()
            if grouped:
                tabs = tuple(groups[k])
                N.TABLES, N.cipher.CARD_WEIGHTS[False] = list(tabs), {t: v for t, v in cards.items() if t in tabs}
                P.CANDS = desk.groups.setdefault(tabs, {})
                if Z.spells(desk, tabs, u):
                    sc.deck = decks[k]
                    sc.table = lambda c, state, letter: t if (t := N.Scribe.table(sc, c, state, letter)) in tabs else None
                    try: x = sc.word(u, last)
                    except RuntimeError:
                        x = sc.rnd.choice(P.candidates(u))[0]; forced.append(u)
                    decks[k] = sc.deck; del sc.table
                    return N.glyphs(x)
                fell.append(u)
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
                    lines, cur, cl, count = [], [], 0, 0
                    while True:
                        fuse = bool(f and cur and join.random() < f)
                        if count == n and not fuse: break
                        if i == len(units): raise RuntimeError("plaintext used up")
                        u = units[i]; i += 1
                        if not cur: last = None
                        first = not cur or (fuse and len(cur) == 1)
                        x = write(u, last, len(lines) % len(groups), who == "all" or (who == "first" and first))
                        if head and who != "none" and not lines and not cur: x = (mark.choice(Z.HEADS),) + x
                        if fuse:
                            cur[-1] += x; truth[-1] += u
                        else:
                            if cur and cl + len(x) > w * scale:
                                lines.append(cur); cur, cl = [], 0
                                x = write(u, None, len(lines) % len(groups), who != "none")
                            cur.append(x); truth.append(u); count += 1
                        sc.hist.append(x)
                        cl += len(x); last = x[-1]
                    lines.append(cur); pg.append(lines)
                T_.append(pg)
        finally:
            N.TABLES, N.cipher.CARD_WEIGHTS[False] = tables, cards
        return T_, truth
    return place


def stripped(T_, head=Z.stripped):
    return T_ if WHO[0] == "none" else head(T_)  # with no group there is no gallows head to strip


Z.cycle, Z.stripped = cycle, stripped


def t1833(): return json.loads((SAVED / "t1833.json").read_text())


def dump_json(name, x): (Z.OUT / name).write_text(json.dumps(x, indent=1, sort_keys=True) + "\n")


def med(xs): return statistics.median(xs)


# ---------------------------------------------------------------- controls

def text(stem): return [Path(f"{stem}.{k}").read_text() for k in ("lines.jsonl", "layout.json")]


def control_job(L):
    stored, out = t1833()["runs"], Z.OUT
    Z.OUT = WORK / "control"; Z.OUT.mkdir(parents=True, exist_ok=True)
    T535 = Z.generate(L, 700)[0]
    wants = {"off": [F.dump(T535), S22.layout(T535)], "all": text(SAVED / f"a_{L}_seed700")}
    res = {}
    for arm, who, key in (("off", "none", f"t535|{L}|700"), ("all", "all", f"a|{L}|700")):
        WHO[0] = who
        x = Z.run_job((arm, L, 700))[1]
        got, old = text(Z.OUT / f"{arm}_{L}_seed700"), stored[key]
        res[arm] = {"lines": got[0] == wants[arm][0], "layout": got[1] == wants[arm][1], "values": len(old),
                    "differ": sorted(k for k in set(x) | set(old) if x.get(k) != old.get(k))}
    lines, paras = G4.view(G4.load(SAVED / f"a_{L}_seed700"), L)
    zs = []
    for i in range(SHUFFLES):
        r = random.Random(f"neg {i}")
        zs.append(G4.openings([dict(p, lines=r.sample(p["lines"], len(p["lines"]))) for p in paras], L)["mi_z"])
    res["open"] = {"whole": G4.openings(paras, L)["mi_z"], "shuffled": zs, "mean_abs_z": statistics.mean(map(abs, zs))}
    r = random.Random("neg 0")
    mixed = [[[r.sample(ln, len(ln)) for ln in para] for para in pg] for pg in T535]
    res["edge"] = {"whole": stored[f"t535|{L}|700"]["t448"]["edge"], "shuffled": Z.traits(mixed, L)["t448"]["edge"]}
    Z.OUT = out
    return L, res


def control():
    with Z.pool() as p: res = dict(p.map(control_job, "BA", 1))
    same = lambda x: x["lines"] and x["layout"] and not x["differ"]
    ok = {"1": all(same(x["off"]) for x in res.values()), "2": all(same(x["all"]) for x in res.values()),
          "3": all(x["open"]["mean_abs_z"] <= 2 for x in res.values()),
          "4": all(abs(x["edge"]["shuffled"]) <= .01 for x in res.values())}
    dump_json("controls.json", {"pass": ok, "arms": res})
    md = ["## T1837 controls, seed 700", "", "| # | Control | Currier | Result | Pass bar | Pass |", "|---|---|---|---|---|---|"]
    for n, arm, what, bar in (("1", "off", "No word takes the group, against T535", "texts identical, no value differs"),
                              ("2", "all", "Every word takes the group, against arm (a)", "texts identical, no value differs")):
        md += [f"| {n} | {what} | {L} | lines {'identical' if x[arm]['lines'] else 'DIFFER'}, layout "
               f"{'identical' if x[arm]['layout'] else 'DIFFERS'}, {x[arm]['values'] - len(x[arm]['differ'])}/{x[arm]['values']} values equal | "
               f"{bar} | {'yes' if same(x[arm]) else 'NO'} |" for L, x in sorted(res.items(), reverse=True)]
    md += [f"| 3 | Arm (a), lines shuffled inside paragraphs, {SHUFFLES} times | {L} | mean abs MI z {x['open']['mean_abs_z']:.2f} "
           f"(unshuffled z {x['open']['whole']:.1f}) | at most 2 | {'yes' if x['open']['mean_abs_z'] <= 2 else 'NO'} |"
           for L, x in sorted(res.items(), reverse=True)]
    md += [f"| 4 | T535, words shuffled inside lines | {L} | edge MI excess {x['edge']['shuffled']:+.4f} (unshuffled "
           f"{x['edge']['whole']:+.3f}) | absolute value at most .01 | {'yes' if abs(x['edge']['shuffled']) <= .01 else 'NO'} |"
           for L, x in sorted(res.items(), reverse=True)]
    (Z.OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)
    if not all(ok.values()): sys.exit("control-failed: nothing scored")


# ---------------------------------------------------------------- held-out

def judge(runs, stored):
    res = {}
    for L in "BA":
        mine = [x for s in SEEDS if "undecodable" not in (x := runs[f"first|{L}|{s}"])]
        base = [stored[f"t535|{L}|{s}"] for s in SEEDS]
        if len(mine) < 3: res[L] = None; continue
        z = med([x["four"]["mi_z"] for x in mine])
        edge, floor = med([x["t448"]["edge"] for x in mine]), .9 * med([x["t448"]["edge"] for x in base])
        misses, cap = med([len(x["misses"]) for x in mine]), med([len(x["misses"]) for x in base]) + 1
        res[L] = {"mi_z": z, "mi_z_bar": 2, "h1": z >= 2, "edge": edge, "edge_bar": floor, "misses": misses, "misses_bar": cap,
                  "h2": edge >= floor and misses <= cap}
    if None in res.values(): return res, "undecided"
    h1, h2 = ([res[L][h] for L in "BA"] for h in ("h1", "h2"))
    return res, "supported" if all(h1 + h2) else "refuted" if not any(h1) or not any(h2) else "mixed"


def span(xs, f):
    xs = [v for v in xs if v is not None]
    if not xs: return "-"
    m, lo, hi = (f.format(v) for v in (med(xs), min(xs), max(xs)))
    return m if lo == hi else f"{m} ({lo} to {hi})"


def report(runs, old, judged, verdict):
    stored, voy = old["runs"], old["voynich"]
    head = "| Measure | Manuscript | T535 | Arm (a) | First word only |"
    md = ["## T1837 held-out results, seeds 700 to 704", "",
          f"Group order: `{ORDER}`. Each cell is the median over seeds, with the range. T535 and arm (a) are read from T1833.", "",
          f"Verdict on the issue's hypothesis: **{verdict}**.", "",
          "| Currier | Deciding value | This scribe | Bar | Holds |", "|---|---|---:|---:|---|"]
    for L, x in judged.items():
        md += [f"| {L} | H1: opening MI z (T549), median | {x['mi_z']:.2f} | at least {x['mi_z_bar']} | {'yes' if x['h1'] else 'NO'} |",
               f"| {L} | H2: edge MI excess, median | {x['edge']:+.4f} | at least {x['edge_bar']:+.4f} | "
               f"{'yes' if x['edge'] >= x['edge_bar'] else 'NO'} |",
               f"| {L} | H2: traits missed, median | {x['misses']:g} | at most {x['misses_bar']:g} | "
               f"{'yes' if x['misses'] <= x['misses_bar'] else 'NO'} |"]
    for L in "BA":
        arms = [[y for s in SEEDS if "undecodable" not in (y := src[f"{a}|{L}|{s}"])]
                for a, src in (("t535", stored), ("a", stored), ("first", runs))]
        cols = lambda get, f: " | ".join(span([get(x) for x in xs], f) for xs in arms)
        md += ["", f"### Currier {L}", "", "12 traits of T448. In brackets after a cell: seeds that miss the trait.", "", head,
               "|---|---:|---:|---:|---:|"]
        for k in T448.KEYS:
            cells = [Z.trait(k, [x["t448"][k] for x in xs]) + (f" [{n}]" if (n := sum(k in x["misses"] for x in xs)) else "")
                     for xs in arms]
            md.append(f"| {SC.LABEL[k]} | {T448.fmt(k, voy[L]['t448'][k])} | " + " | ".join(cells) + " |")
        md.append(f"| Traits missed (of 12) | - | {cols(lambda x: len(x['misses']), '{:g}')} |")
        md += ["", "Line above.", "", head, "|---|---:|---:|---:|---:|"]
        rows = [("Echo at distance 0 (T549)", lambda x: x["four"]["echo"], "{:.2f}"),
                ("Echo peak (T549)", lambda x: x["four"]["peak"], "{:+.3f}"),
                ("Same-opening O/E (T549)", lambda x: x["four"]["open"], "{:.2f}"),
                ("Opening MI z, inside paragraphs (T549)", lambda x: x["four"]["mi_z"], "{:.1f}"),
                ("Same word twice O/E (T549)", lambda x: x["four"]["word"], "{:.2f}")]
        md += [f"| {n} | {f.format(get(voy[L]))} | {cols(get, f)} |" for n, get, f in rows]
        for k in [f"{a}>{b}" for a, b in Z.PAIRS] + ["gal>gal"]:
            v = voy[L]["pairs"][k]
            md.append(f"| {'Gallows after gallows' if k == 'gal>gal' else 'Opening ' + k} O/E (O) | {v['oe']:.2f} ({v['O']}) | "
                      + " | ".join(f"{span([x['pairs'][k]['oe'] for x in xs], '{:.2f}')} ; O {span([x['pairs'][k]['O'] for x in xs], '{:g}')}"
                                   for xs in arms) + " |")
        for k, label in (("all", "all pairs"), ("l1", "line 1 to line 2")):
            for q, f in (("mi", "{:.3f}"), ("z", "{:.1f}")):
                get = lambda x, k=k, q=q: x["mi"][k][q]
                md.append(f"| Opening MI{' z' if q == 'z' else ' (bits)'}, {label} (T586) | {f.format(get(voy[L]))} | {cols(get, f)} |")
        md += ["", "Reading and writing.", "", "| Measure | T535 | Arm (a) | First word only |", "|---|---:|---:|---:|"]
        md += [f"| {n} | {cols(get, f)} |" for n, get, f in (
            ("Letters read by the fixed key", lambda x: x["recovered"], "{:.2%}"),
            ("Words drawn from all six tables because the group had none", lambda x: x["fell"], "{:g}"),
            ("Group pairs the deck never dealt", lambda x: x["forced"], "{:g}"),
            ("Lines", lambda x: x["lines"], "{:g}"),
            ("Words", lambda x: x["words"], "{:g}"))]
    (Z.OUT / "t1837.md").write_text("\n".join(md) + "\n"); print("\n".join(md), flush=True)


def run():
    assert all(json.loads((Z.OUT / "controls.json").read_text())["pass"].values())
    WHO[0] = "first"
    runs = {}
    with Z.pool() as p:
        for job, x in p.imap_unordered(Z.run_job, [("first", L, s) for L in "BA" for s in SEEDS], 1):
            runs["|".join(map(str, job))] = x
            print(job, x.get("undecodable") or (x["misses"], round(x["recovered"], 4), round(x["four"]["mi_z"], 1),
                                                round(x["t448"]["edge"], 3)), flush=True)
    old = t1833()
    judged, verdict = judge(runs, old["runs"])
    dump_json("t1837.json", {"order": ORDER, "runs": runs, "judged": judged, "verdict": verdict})
    report(runs, old, judged, verdict)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") in ("0", "1") and not sys.flags.ignore_environment
    assert json.loads((SAVED / "fit.json").read_text())["chosen"] == ORDER
    Z.setup()
    WORK = Path(sys.argv[3])
    Z.OUT = Path(sys.argv[5]); Z.OUT.mkdir(parents=True, exist_ok=True)
    Z.CHOSEN.append(ORDER)
    {"control": control, "run": run}[sys.argv[7]]()
