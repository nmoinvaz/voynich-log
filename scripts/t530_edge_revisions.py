"""T530: T522's strict revisions, keeping each spelling's first and last glyph. Plan: results/t530/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t530_edge_revisions.py REPO BIBLES WORK DL OUTDIR"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t522_strict_tables as P  # noqa: E402

M, T8 = P.M, P.M.T8
R, SEEDS, ARMS = P.R_STRICT, range(590, 595), ("t530", "r0", "t522")
JOBS = [(arm, L, s) for arm in ARMS for L in "BA" for s in SEEDS]
EDITS, EDGE = T8.edits, False


def edits(part, ok):
    return [p for p in EDITS(part, ok) if not EDGE or (p and p[0] == part[0] and p[-1] == part[-1])]


def put(arm, outdir):
    """Set the arm's rule and output folder, and drop tables made under another rule."""
    global EDGE
    EDGE = arm == "t530"
    M.OUT = outdir / "t522_arm" if arm == "t522" else outdir
    M.OUT.mkdir(parents=True, exist_ok=True)
    M.DESKS.clear()
    return 0 if arm == "r0" else R


def ends(s): g = M.glyphs(s); return g[0], g[-1]


def write(job):
    arm, L, seed = job
    r = put(arm, OUT)
    _, x = P.write((L, r, seed))
    if "undecodable" not in x:
        ds = M.desks("revise", L, r, seed)[0]
        x["edges_changed"] = sum(ends(s) != ends(M.BASE[c]) for d in ds for c, s in d.G.items())
        x["codes_changed"] = sum(s != M.BASE[c] for c, s in ds[-1].G.items())
        x["short_changed"] = sum(s != M.BASE[c] and len(M.glyphs(M.BASE[c])) < 3 for c, s in ds[-1].G.items())
    return job, x


def score(job):
    arm, L, seed = job
    r = put(arm, OUT)
    T = M.text("revise", L, r, seed)[0]
    assert M.F.dump(T) == (M.OUT / f"{P.name(L, r, seed)}.lines.jsonl").read_text()
    m = M.R.measure(T)
    return job, {"t448": m["t448"], "split": m["split"], "near": m["near"], "gates": M.D9.gate_measures(M.N.flat(T))}


def count():
    """Codes with an interior glyph, their share of card weight, and codes that have a legal edge-keeping edit."""
    global EDGE
    EDGE, out = True, {}
    for L in "AB":
        M.R.use(M.DECK[L]); w = M.N.cipher.CARD_WEIGHTS[False]
        x = out[L] = {}
        for role in (*M.ROLES, None):
            codes = [c for c in M.BASE if role in (None, M.column(c))]
            weight = {c: w[c.split("_")[1]] for c in codes}
            inner = [c for c in codes if len(M.glyphs(M.BASE[c])) >= 3]
            legal = [c for c in codes if any(M.glyphs("".join(p)) == p for p in edits(M.glyphs(M.BASE[c]), M.GRAMMAR[M.column(c)]))]
            x[role or "all"] = {"codes": len(codes), "interior": len(inner), "share": sum(map(weight.get, inner)) / sum(weight.values()),
                                "editable": len(legal), "editable_share": sum(map(weight.get, legal)) / sum(weight.values())}
    EDGE = False
    return out


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    M.R.setup(); OUT = M.U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT, T8.edits = True, edits
    md = ["## T530 count and controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used."]
    res = {}

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def save(): (OUT / "t530.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict); sys.exit()

    res["count"] = count()
    say("", "### Count: codes with an interior glyph (3 glyphs or more)", "",
        "| Section | Column | Codes | With interior | Card weight | With a legal edge-keeping edit | Card weight |", "|---|---|---:|---:|---:|---:|---:|",
        *(f"| {L} | {k} | {v['codes']} | {v['interior']} | {v['share']:.1%} | {v['editable']} | {v['editable_share']:.1%} |"
          for L, x in res["count"].items() for k, v in x.items()))
    if min(x["all"]["share"] for x in res["count"].values()) < .3: stop("untestable")

    put("off", OUT / "off")  # any arm name but t530 leaves the restriction off
    T = M.text("revise", "B", R, 540)[0]
    old = RES / "t522" / "B_seed540"
    res["reproduced"] = [M.F.dump(T) == Path(f"{old}.lines.jsonl").read_text(), P.layout(T) == Path(f"{old}.layout.json").read_text()]
    say("", "### 1. Restriction off against T522 B seed 540", "",
        "Lines: " + ("byte-identical" if res["reproduced"][0] else "DIFFERS") + ". Layout: " + ("byte-identical" if res["reproduced"][1] else "DIFFERS") + ".")
    (OUT / "off").rmdir(); M.DESKS.clear()
    if not all(res["reproduced"]): stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)
    runs = {}
    for j, x in pool.imap_unordered(write, JOBS, 1):
        runs[j] = x; print("wrote", j, x, file=sys.stderr, flush=True)
    res["runs"] = {"|".join(map(str, j)): runs[j] for j in JOBS}
    say("", "### 2 and 3. Tables and reader", "",
        "| Arm | Section | Seed | Recovered | Shared | Entries with an edge changed | Entries changed, last quire | of them under 3 glyphs | Draws | Stuck |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|",
        *(f"| {a} | {L} | {s} | " + ("undecodable | - | - | - | - | - | - |" if "undecodable" in (x := runs[a, L, s]) else
          f"{x['recovered']:.2%} | {x['shared']} | {x['edges_changed']} | {x['codes_changed']} | {x['short_changed']} | {x.get('tried', 0)} | {x.get('stuck', 0)} |")
          for a, L, s in JOBS))
    bad = [j for j in JOBS if "undecodable" in runs[j] or runs[j]["recovered"] < .99 or runs[j]["shared"]
           or (j[0] == "t530" and runs[j]["edges_changed"])]
    say("", f"Controls pass: {not bad}")
    if bad: stop("control-failed")

    V = {L: M.R.measure(M.U.V[L]) for L in "AB"}
    res["voynich"] = {L: {"t448": v["t448"], "split": v["split"], "near": v["near"], "gates": M.D9.gate_measures(M.N.flat(M.U.V[L]))}
                      for L, v in V.items()}
    for j, x in pool.imap_unordered(score, JOBS, 1):
        x["match"] = {k: M.SC.match(k, x["t448"][k], V[j[1]]["t448"][k]) for k in M.T448.KEYS}
        res["runs"]["|".join(map(str, j))].update(x); save()
        print("scored", j, round(x["t448"]["drift"][0], 3), round(x["gates"]["edge"], 3), file=sys.stderr, flush=True)

    five = lambda a, L: [res["runs"][f"{a}|{L}|{s}"] for s in SEEDS]
    res["drift_matched"] = {a: {L: sum(x["match"]["drift"] for x in five(a, L)) for L in "AB"} for a in ARMS}
    edge = lambda a, L: statistics.median(x["gates"]["edge"] for x in five(a, L))
    res["edge_change"] = {a: {L: edge(a, L) / edge("r0", L) - 1 for L in "AB"} for a in ("t530", "t522")}
    n, d = res["drift_matched"]["t530"], res["edge_change"]["t530"]
    stop("favored" if min(n.values()) == 5 and max(map(abs, d.values())) <= .1 else "refuted" if min(n.values()) < 3 else "undecided")
