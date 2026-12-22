"""T563: registered rerun of T562 on seeds 780-784, reader bar 98.5%. Plan: results/t563/plan.md. Identical to t562_inner_lift_dose.py except SEEDS, BAR and report strings.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t562_inner_lift_dose.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import t557_lift_boundary as B  # noqa: E402
import t459_hands as _H  # noqa: E402
_H.page_info.__defaults__ = (Path(sys.argv[4]) / 'ivtff/ZL3b-n.txt',)  # t459 hardcodes a macOS path

E, W, T, C, K, M, N, U, R, SC, SLOT, F, J, S22 = (B.E, B.W, B.T, B.C, B.K, B.M, B.N, B.U, B.R, B.SC, B.SLOT, B.F, B.J,
                                                   B.S22)
DOSES, SEEDS, BAR = (0.0, .05, .1, .2), range(780, 785), .985
PF, PO = .85, .3
KEYS = ("edge", "R", "split")
RES = HERE.parent / "results"


def name(job):
    L, ph, seed = job
    return f"h{round(ph * 100):03d}_{L}_seed{seed}"


def setup(final, voy, out=None):
    global OUT
    OUT = out
    C.setup(); K.T8.edits = K.edits; F.place = B.place; E.chance = B.chance
    E.FINAL.update(final); T.VOY.update(voy)


def make(job):
    L, ph, seed = job
    return B.generate("between", L, PF, PO, seed, ph)


def read(X, truth, L, seed):
    ds, count = M.desks("revise", L, T.CELL["r"], seed)
    rec = E.recover(X, truth, L, ds)
    return ds, count, {"recovered": rec, "lines needing skips": W.COUNT["lines needing skips"]}


def run(job):
    L, ph, seed = job
    try: X, truth = make(job)
    except RuntimeError as e: return job, {"undecodable": str(e)}
    pen = {**W.COUNT, "tokens": sum(W.SIZES.values()), "ends": dict(E.ENDS)}
    p = OUT / name(job)
    Path(f"{p}.lines.jsonl").write_text(F.dump(X)); Path(f"{p}.layout.json").write_text(S22.layout(X))
    ds, count, x = read(X, truth, L, seed)
    x.update(pen=pen, shared=S22.shared(ds), edges_changed=sum(K.ends(s) != K.ends(M.BASE[c]) for d in ds for c, s in d.G.items()),
             **count)
    x.update(E.score(((None, None, L), X))[1])
    return job, x


def control(job):
    L, ph, seed, ref, was = job
    X, truth = make((L, ph, seed))
    same = [F.dump(X) == Path(f"{ref}.lines.jsonl").read_text(), S22.layout(X) == Path(f"{ref}.layout.json").read_text()]
    got = read(X, truth, L, seed)[2]["recovered"]
    return job, {"identical": same, "recovered": got, "then": was}


def values(x): return {"edge": x["gates"]["edge"], "R": x["t448"]["R"], "split": x["split"], "edge_t448": x["t448"]["edge"]}


def ranks(xs):
    order = sorted(xs)
    return [order.index(v) + (order.count(v) + 1) / 2 for v in xs]


def spearman(a, b):
    a, b = ranks(a), ranks(b)
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    den = (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** .5
    return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / den if den else 0.0


def decide(rho, edge):
    if all(rho[L][k] > .7 for L in "AB" for k in (edge, "R", "split")): return "favored"
    return "refuted" if any(rho[L][edge] < .3 for L in "AB") else "undecided"


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    OUT = Path(sys.argv[5]).resolve(); OUT.mkdir(parents=True, exist_ok=True)
    res = {"controls": {}, "runs": {}}
    md = []
    C.setup()

    def dump(): (OUT / "t563.json").write_text(json.dumps(res, indent=1) + "\n")

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def stop(verdict):
        res["verdict"] = verdict; dump(); print("verdict:", verdict, flush=True); sys.exit()

    say("## T563 controls", "", "Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.", "")
    words = SC.words(SC.structure("B"))
    total, last = E.collections.Counter(g for w in words for g in w), E.collections.Counter(w[-1] for w in words)
    final = sorted(g for g in total if 2 * last[g] >= total[g])
    res["final"] = final
    say(f"0. Final set from Voynich B words: {' '.join(final)} ({'as T546' if set(final) == set('ynrlmgbu') else 'DIFFERS'}).")
    ok = set(final) == set("ynrlmgbu")

    # controls need no Voynich measures
    old46 = json.load(open(RES / "t546/t546.json"))["runs"]
    old57 = json.load(open(RES / "t557/t557.json"))["runs"]
    jobs = [(L, 0.0, 680, str(RES / f"t546/cell/{L}_seed680"), old46[f"verdict|cell|{L}|0.85|0.3|680"]["recovered"]) for L in "BA"]
    jobs += [(L, .1, 750, str(RES / f"t557/between_{L}_seed750"), old57[f"verdict|between|{L}|0.85|0.3|750"]["recovered"]) for L in "BA"]
    ctx = multiprocessing.get_context("spawn")
    got = {}
    with ctx.Pool(2, setup, (final, {})) as pool:
        for j, x in pool.imap_unordered(control, jobs, 1):
            got[j] = x; print("control", j[:3], x, flush=True)
    for n, j in enumerate(jobs):
        x = got[j]; L, ph, seed, ref, was = j
        res["controls"][f"{L}|{ph}|{seed}"] = x
        good = all(x["identical"]) and x["recovered"] == was and was >= BAR
        ok &= good
        say(f"{1 + n // 2}. p_h {ph}, seed {seed}, section {L}, against `{Path(ref).relative_to(RES.parent)}`: lines "
            f"{'byte-identical' if x['identical'][0] else 'DIFFER'}, layout {'byte-identical' if x['identical'][1] else 'DIFFERS'}; "
            f"reader {x['recovered']:.4%}, recorded {was:.4%} ({'pass' if good else 'FAIL'}).")
    res["slot_controls"] = SLOT.controls()
    say("4. T518 classifier controls:", *(f"   - {x.strip()}" for x in SLOT.md[-3:]))
    ok &= res["slot_controls"]
    dump()
    if not ok: stop("control-failed")

    ratio = {L: J.ratio_of(SC.words(SC.structure(L))) for L in "AB"}
    join = {L: W.regular_join(SC.structure(L)) for L in "AB"}
    for L in "AB":
        T.VOY[L] = {"words": SC.words(SC.structure(L))}
        slot = SLOT.score(T.VOY[L]["words"])
        m = R.measure(U.V[L])
        T.VOY[L].update(t448=m["t448"], near=m["near"], split=C.joins(SC.words(U.V[L]))[1], gates=C.D9.gate_measures(N.flat(U.V[L])),
                        tok_R=slot["tok_R"], typ_R=slot["typ_R"], t529=ratio[L], join=join[L])
    res["voynich"] = {L: {k: v for k, v in x.items() if k != "words"} for L, x in T.VOY.items()}
    dump()

    jobs = [(L, ph, s) for s in SEEDS for ph in DOSES for L in "BA"]
    with ctx.Pool(2, setup, (final, T.VOY, OUT)) as pool:
        for (L, ph, seed), x in pool.imap_unordered(run, jobs, 1):
            res["runs"][f"{L}|{ph}|{seed}"] = x; dump()
            print("done", L, ph, seed, x.get("undecodable") or
                  {"rec": round(x["recovered"], 4), **{k: round(v, 3) for k, v in values(x).items()}}, flush=True)
    xs = res["runs"].values()
    bad = [k for k, x in res["runs"].items() if "undecodable" in x or x["recovered"] < BAR or x["shared"] or x["edges_changed"]]
    say("", f"5-6. Reader at least 98.5%, no shared spelling, no changed edge on all {len(xs)} texts: "
        f"{'pass' if not bad else 'FAIL ' + str(bad)}.")
    if bad: stop("control-failed")
    res["rho"] = {L: {k: spearman([ph for ph in DOSES for _ in SEEDS],
                                  [values(res["runs"][f"{L}|{ph}|{s}"])[k] for ph in DOSES for s in SEEDS])
                      for k in (*KEYS, "edge_t448")} for L in "BA"}
    res["verdict_t448_edge"] = decide(res["rho"], "edge_t448")
    print("rho", res["rho"], "with T448 edge:", res["verdict_t448_edge"], flush=True)
    stop(decide(res["rho"], "edge"))
