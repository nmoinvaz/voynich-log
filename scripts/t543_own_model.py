"""T543: T533's scribe on the Italian Bible and on Pliny from book 20, each with its own reader model. Plan: results/t543/plan.md.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t543_own_model.py REPO BIBLES WORK DL OUTDIR SLOTDL"""
import json, multiprocessing, os, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import t536_other_plaintexts as Q  # noqa: E402

M, K, E, S8, C, P, T8 = Q.M, Q.K, Q.E, Q.S8, Q.C, Q.P, Q.T8
NAMES = ("italian", "pliny20")
MODEL_OF = {"bible": "Latin", "italian": "Italian", "pliny20": "Pliny"}
END = "deditquebibendumcumanetopartu"


def use_text(name):
    M.U.UNITS["Latin"] = Q.TEXTS[name]
    M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3 = Q.MODELS[MODEL_OF[name]]
    M.R.step.cache_clear(); M.DESKS.clear()


Q.use_text, Q.SEEDS = use_text, range(650, 655)

if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    Q.DL = Path(sys.argv[4]).resolve()
    M.R.setup(); C.hook(); M.F.place = P.place; M.Desk.use = K.use
    OUT = Q.OUT = M.U.OUT; OUT.mkdir(parents=True, exist_ok=True); RES = OUT.parent; M.OUT = OUT
    M.N.glyphs = M.glyphs; M.BASE.update(M.N.G)
    for role in M.ROLES:
        M.GRAMMAR[role] = set().union(*(T8.pairs(M.glyphs(s)) for c, s in M.BASE.items() if M.column(c) == role))
    for L in "AB": M.QUIRES[L] = M.quires(L)
    M.STRICT, T8.edits, E.EDGE = True, E.edits, True
    res = {}
    md = ["## T543 controls", ""]

    def say(*lines):
        md.extend(lines); (OUT / "controls.md").write_text("\n".join(md) + "\n"); print("\n".join(lines), flush=True)

    def save(): (OUT / "t543.json").write_text(json.dumps(res, indent=1) + "\n")

    def stop(verdict):
        res["verdict"] = verdict; save(); print("verdict:", verdict); sys.exit()

    italian, all_pliny, from20, from26 = Q.vx.bible("Italian"), Q.pliny(), Q.pliny(20), Q.pliny(26)
    before20 = all_pliny[:-len(from20)]
    assert all_pliny[len(before20):] == from20 and from20[-len(from26):] == from26
    held = [x for x in (Q.cipher_letters([w]) for w in before20 + from26) if x]
    full = {"bible": Q.cipher_letters(Q.vx.bible("Latin")), "italian": Q.cipher_letters(italian), "pliny20": Q.cipher_letters(from20)}
    assert all(set(s) <= Q.ALPHABET for s in full.values())
    assert full["pliny20"][:Q.LETTERS].endswith(END)
    assert len(Q.cipher_letters(Q.pliny(21))) <= len(full["pliny20"]) - Q.LETTERS
    Q.TEXTS.update({n: Q.units(s[:Q.LETTERS]) for n, s in full.items()})
    assert Q.TEXTS["bible"] == M.U.UNITS["Latin"]
    Q.MODELS.update(Latin=(M.F.TRI, M.F.BI, M.F.ALPHA, M.R.QUAD, M.R.CTX3), Italian=Q.model(italian[20000:]), Pliny=Q.model(held))
    res["plaintexts"] = {n: {"letters": len(full[n]), "first": full[n][:120], "last": full[n][Q.LETTERS - 80:Q.LETTERS]} for n in NAMES}
    res["model_words"] = {"Italian": len(italian[20000:]), "Pliny held out": len(held)}
    say("### Plaintexts", "", "| Plaintext | Letters available | First 80 used | Last 80 used | Model words |", "|---|---:|---|---|---:|",
        *(f"| {n} | {len(full[n]):,} | `{full[n][:80]}` | `{full[n][Q.LETTERS - 80:Q.LETTERS]}` | {m:,} |"
          for n, m in zip(NAMES, res["model_words"].values())))

    say("", "### 1. T533's Latin Bible seed 600 reproduced", "", "| Section | Lines | Layout | Reader |", "|---|---|---|---:|")
    ok = True
    for L in "BA":
        use_text("bible")
        T, x = K.made(L, Q.H, Q.REV, 600)
        old = RES / "t533" / f"{L}_seed600"
        same = [M.F.dump(T) == Path(f"{old}.lines.jsonl").read_text(), E.P.layout(T) == Path(f"{old}.layout.json").read_text()]
        ok &= all(same); res.setdefault("reproduced", {})[L] = same
        say(f"| {L} | " + " | ".join("byte-identical" if s else "DIFFERS" for s in same) + f" | {x['recovered']:.2%} |")
    if not ok: stop("control-failed")

    say("", "### 2. T518's own controls", "")
    res["slot_controls"] = S8.controls()
    say(*S8.md[1:])
    if not res["slot_controls"]: stop("control-failed")

    pool = multiprocessing.get_context("fork").Pool(2)

    def jobs(f, js):
        for j, x in pool.imap_unordered(f, js, 1):
            res.setdefault("runs", {}).setdefault(Q.key(j), {}).update(x); save()
            print(f.__name__, j, {k: x[k] for k in ("recovered", "near", "misses", "shared", "edges_changed") if k in x}, file=sys.stderr, flush=True)

    js = [(n, L, i) for n in NAMES for L in "BA" for i in Q.SEEDS]
    jobs(Q.read_job, js)
    R = res["runs"]
    say("", "### 3. Reader and tables, every text", "",
        "| Plaintext | Section | Seed | Recovered | Shared spellings | Entries with an edge changed |", "|---|---|---:|---:|---:|---:|",
        *(f"| {n} | {L} | {i} | {(x := R[Q.key((n, L, i))])['recovered']:.2%} | {x['shared']} | {x['edges_changed']} |" for n, L, i in js))
    bad = [j for j in js if R[Q.key(j)]["recovered"] < .99 or R[Q.key(j)]["shared"] or R[Q.key(j)]["edges_changed"]]
    res["bad"] = bad
    say("", f"Texts failing: {bad or 'none'}")
    if bad: stop("control-failed")

    Q.V.update({L: K.measure(M.U.V[L]) for L in "AB"})
    Q.VOY.update({L: list(S8.SC.words(S8.SC.structure(L))) for L in "AB"})
    for L in "AB": Q.V[L]["slot"] = S8.score(Q.VOY[L])
    res["voynich"] = Q.V
    pool.close(); pool.join()
    pool = multiprocessing.get_context("fork").Pool(2)  # workers must see V and VOY
    jobs(Q.score_job, js)

    med = {n: {L: statistics.median(len(R[Q.key((n, L, i))]["misses"]) for i in Q.SEEDS) for L in "BA"} for n in NAMES}
    res["median_misses"] = med
    if any(med[n]["B"] >= 5 for n in NAMES): stop("refuted")
    stop("favored" if all(med[n]["B"] <= 2 and med[n]["A"] <= 3 for n in NAMES) else "undecided")
