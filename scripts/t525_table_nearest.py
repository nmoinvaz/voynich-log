"""T525: the nearest-spelling habit kept off the chart's choice. Plan: results/t525/plan.md.
Usage: PYTHONHASHSEED=0 t525_table_nearest.py REPO BIBLES WORK DL OUTDIR"""
import collections, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t521_nearest_spelling as P  # noqa: E402

R, D9 = P.R, P.D9
F, U, N, SC = R.F, R.U, R.N, P.SC
H_GRID, FIT, SEEDS = (.1, .25, .5, 1.0), range(480, 483), range(560, 565)
READINGS = ("table", "card")  # the issue's rule, then the habit taking the card's place
MODE = {"reading": "table"}
COUNT = collections.Counter()


def allowed(unit, rule):
    """Spellings the scribe may choose from: all six tables, unless the chart named the first one."""
    if rule is None: return P.candidates(unit)
    w = N.cipher.CARD_WEIGHTS[False]
    if len(unit) == 1: return [(N.G[f"unigram_{rule}_{unit}"], N.glyphs(N.G[f"unigram_{rule}_{unit}"]))]
    out, p = [], f"prefix_{rule}_{unit[0]}"
    for t in N.TABLES:
        s = f"suffix_{t}_{unit[1]}"; g = N.G[p] + N.G[s]
        if g not in N.cipher.unigram_glyphs and not any(x != (p, s) for x in N.cipher.bigram_catalog.get(g, ())):
            out.append((w[t], g))
    return [(g, N.glyphs(g)) for _, g in sorted(out, key=lambda x: -x[0])] or P.candidates(unit)


def hook():
    base = N.Scribe.__mro__[1]
    plain = base.word

    def word(self, unit, last):
        if not (P.HABIT["h"] and getattr(self, "hist", None) and self.coin.random() < P.HABIT["h"]): return plain(self, unit, last)
        COUNT["habit"] += 1
        if MODE["reading"] == "table":
            COUNT["no choice"] += 1  # one code per table, role and letter
            return plain(self, unit, last)
        rule = None
        if last is not None and self.q and self.rnd.random() < self.q:
            rule = self.table(N.cls(last), "unigram" if len(unit) == 1 else "prefix", unit[0])
        c = allowed(unit, rule)
        COUNT["no choice"] += len(c) == 1
        return min(c, key=lambda x: min((P.distance(x[1], h), age) for age, h in enumerate(reversed(self.hist))))[0]

    base.word = word


def text(reading, L, h, seed):
    MODE["reading"] = reading
    return P.text(L, h, seed)


def run(job):
    reading, L, h, seed = job
    MODE["reading"] = reading; COUNT.clear()
    x = P.run((L, h, seed))[1]
    return job, {**x, "habit": COUNT["habit"], "no choice": COUNT["no choice"]}


def key(job): return "|".join(map(str, job))


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    R.setup(); hook(); F.place = P.place
    OUT = U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent
    for L in "AB": P.TV[L] = {**R.measure(U.V[L]), "gates": D9.gate_measures(N.flat(U.V[L]))}
    V = P.TV
    res = {"voynich": V, "fit": {}, "verdict_runs": {}}
    md = ["## T525 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used."]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def dump():
        (OUT / "t525.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict); sys.exit()

    codes = [x.split(",")[0] for x in (Path(sys.argv[1]) / "voynich_20261028/controls/references/naibbe_tables.csv").read_text().split()[1:]]
    res["table codes"] = [len(codes), len(set(codes))]
    say("", "### 0. Spellings per table", "", f"{len(codes)} rows, {len(set(codes))} distinct codes (table, role, letter).")

    # control 1: h = 0
    same = {}
    for rd in READINGS:
        same[rd] = {"B": sum(F.dump(text(rd, "B", 0, i)[0]) == (RES / f"t509/{D9.NAME}_seed{i}.lines.jsonl").read_text() for i in range(480, 485)),
                    "A": sum(F.dump(text(rd, "A", 0, i)[0]) == (RES / f"t489/r2_q050_m025_f006_A_seed{i}.lines.jsonl").read_text() for i in range(1, 6))}
    res["reproduced"] = same
    say("", "### 1. h 0", "", *(f"Reading `{rd}`: B against T509 seeds 480-484 {s['B']}/5, A against T489 seeds 1-5 {s['A']}/5 byte-identical."
                                 for rd, s in same.items()))
    if any(s != {"A": 5, "B": 5} for s in same.values()): stop("control-failed")

    # control 2: planted near-repeats
    planted = {i: SC.near(P.plant(text("table", "B", 0, i)[0], random.Random(f"plant {i}")), random.Random(1)) for i in range(480, 485)}
    res["planted"] = planted
    ok = all(v > 0 for v in planted.values())
    say("", "### 2. Planted near-repeats (rate .2), B", "", "| Seed | Near-repeat excess |", "|---:|---:|",
        *(f"| {i} | {v:+.1%} |" for i, v in planted.items()), "", f"All above 0: {ok}")
    if not ok: stop("control-failed")

    # reading 1 changes nothing, checked on every text it would score
    base = {(L, i): F.dump(text("table", L, 0, i)[0]) for L in "AB" for i in (*FIT, *SEEDS)}
    ident = {h: sum(F.dump(text("table", L, h, i)[0]) == t for (L, i), t in base.items()) for h in H_GRID}
    res["identical to h 0"] = {"of": len(base), **{str(h): n for h, n in ident.items()}}
    say("", "### Reading `table`: texts identical to h 0 (A and B, fit and verdict seeds)", "",
        "| h | Identical |", "|---:|---:|", *(f"| {h} | {n}/{len(base)} |" for h, n in ident.items()))

    pool = multiprocessing.get_context("fork").Pool(2)

    def jobs(js, tag):
        out = {}
        for j, x in pool.imap_unordered(run, js, 1):
            out[j] = x
            print(tag, j, round(x["recovered"], 4), round(x["near"], 3), round(x["gates"]["edge"], 3), x["misses"], file=sys.stderr, flush=True)
            res[tag][key(j)] = x; dump()
        return out

    fit = jobs([(rd, "B", h, i) for rd in READINGS for h in (0, *H_GRID) for i in FIT], "fit")
    med = lambda rd, h, f: statistics.median(f(fit[rd, "B", h, i]) for i in FIT)
    low = lambda rd, h: min(fit[rd, "B", h, i]["recovered"] for i in FIT)
    edge_ok = lambda e, L: abs(e - V[L]["gates"]["edge"]) <= .25 * V[L]["gates"]["edge"]
    near_ok = lambda n, L: abs(n - V[L]["near"]) <= .25 * V[L]["near"]
    near, edge = (lambda x: x["near"]), (lambda x: x["gates"]["edge"])
    res["chosen"], res["checks"] = {}, {}
    for rd in READINGS:
        elig = [h for h in H_GRID if low(rd, h) >= .99]
        best = min(elig, key=lambda h: (abs(med(rd, h, near) - V["B"]["near"]), h)) if elig else H_GRID[0]
        passing = [h for h in elig if med(rd, h, near) > 0 and edge_ok(med(rd, h, edge), "B")]
        res["chosen"][rd] = best; res["checks"][rd] = {"eligible": elig, "h with near above 0 and edge within 25%": passing}

    ver = jobs([(rd, L, h, i) for rd in READINGS for h in (res["chosen"][rd], 0) for L in "BA" for i in SEEDS
                if h or rd == "table"], "verdict_runs")
    for rd in READINGS:
        best, c = res["chosen"][rd], res["checks"][rd]
        for L in "BA":
            for i in SEEDS:
                T = text(rd, L, best, i)[0]
                name = f"{'' if rd == 'table' else 'card_'}{L}_seed{i}"
                (OUT / f"{name}.lines.jsonl").write_text(F.dump(T))
                layout = [[[len(ln) for ln in para] for para in page] for page in T]
                (OUT / f"{name}.layout.json").write_text(json.dumps(layout, separators=(",", ":")) + "\n")
        mid = lambda L, f: statistics.median(f(ver[rd, L, best, i]) for i in SEEDS)
        failed = [(L, i) for L in "BA" for i in SEEDS if ver[rd, L, best, i]["recovered"] < .99]
        c.update({"near within 25%": {L: near_ok(mid(L, near), L) for L in "AB"}, "edge within 25%": {L: edge_ok(mid(L, edge), L) for L in "AB"},
                  "B misses": mid("B", lambda x: len(x["misses"])), "verdict seeds under 99%": len(failed)})
        favored = all(c["near within 25%"].values()) and all(c["edge within 25%"].values()) and c["B misses"] <= 3
        c["rule"] = ("control-failed" if failed and c["eligible"] else "favored" if favored else
                     "refuted" if not c["h with near above 0 and edge within 25%"] else "undecided")
        say("", f"### 3. Reading `{rd}`: reader on the verdict seeds, h = {best}", "", "| Layout | Seed | Recovered |", "|---|---:|---:|",
            *(f"| {L} | {i} | {ver[rd, L, best, i]['recovered']:.2%} |" for L in "BA" for i in SEEDS), "", f"All at 99% or more: {not failed}")

    # a habit that never changes a word cannot be tested
    stop("untestable" if all(n == len(base) for n in ident.values()) else res["checks"]["table"]["rule"])
