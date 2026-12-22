"""T506: does a text's word stock shrink or only change from quire to quire? Plan and rules: results/t506/plan.md.
Usage: PYTHONHASHSEED=0 t506_quire_stock.py REPO BIBLES WORK DL OUTDIR"""
import itertools, json, multiprocessing, os, random, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import mx, vx  # noqa: E402
import scorecard as SC  # noqa: E402
import t455_table_walk as TW  # noqa: E402
import t487_sheet_revision as T9  # noqa: E402
from t177_183 import spearman  # noqa: E402

SEEDS, N, NARROW = TW.SEEDS, 1000, .4
V, TAB, SUITS, BOUNDS = T9.V, T9.TAB, T9.SUITS, T9.BOUNDS


def new_share(blocks):
    return statistics.mean(len(b - a) / len(b) for a, b in zip(blocks, blocks[1:])) if len(blocks) > 1 else float("nan")


def stock(words, at):
    """words: the text's flat word list; at: token index where each new quire starts."""
    cuts = [0, *at, max(len(words), at[-1])]
    quires = [words[a:b] for a, b in zip(cuts, cuts[1:])]
    first = [set(map(tuple, q[:N])) for q in quires if len(q) >= N]
    types = [len(s) for s in first]
    rho = p = float("nan")
    if len(types) >= 3:
        order = range(len(types)); rho = spearman(list(order), types)
        perms = [spearman(list(order), list(x)) for x in itertools.permutations(types)]
        p = sum(x <= rho + 1e-9 for x in perms) / len(perms)
    return dict(types=types, rho=rho, p=p, falls=p < .05, new=new_share(first),
                whole=new_share([set(map(tuple, q)) for q in quires if q]))


def match_new(x, t):
    return abs(x - t) <= max(.25 * t, .03)


def narrowed(L, r, seed):
    """Control sheets: rows overwritten by other rows of the sheet before, so parts are lost and none coined."""
    rnd = random.Random(f"t506-{seed}"); tab = TAB[L]; out = [tab]
    for _ in BOUNDS[L]:
        old, tab = tab, [list(c) for c in tab]
        for k, col in enumerate(tab):
            for i in rnd.sample(range(TW.ROWS), round(r * TW.ROWS)): col[i] = rnd.choice(old[k])
        out.append(tab)
    return [(t, T9.rows_for(t, SUITS[L])) for t in out]


def walk(job):
    """T467's walk on unchanged (r = 0) or narrowing sheets."""
    L, r, seed = job
    sk = SC.skeleton(V[L]); n = sum(c for pg in sk for c, _ in pg); at = BOUNDS[L]
    sh = narrowed(L, r, seed)
    pilot = T9.compose(sh, at, n, seed)[0]
    scale = SC.mean_len(pilot[:20000]) / SC.mean_len(SC.words(V[L]))
    ws, starts = T9.compose(sh, at, n, seed, sk, scale)
    cuts = [0, *at, n]
    assert all(TW.legal(t, ws[a:b]) for (t, _), a, b in zip(sh, cuts, cuts[1:]))
    return T9.T7.lay(ws, sk, starts)


def saved(path):
    return [tuple(w) for ln in path.read_text().splitlines() for w in json.loads(ln)]


def setup(repo, dl):
    mx.setup(repo, dl)
    for L in "AB":
        V[L] = SC.structure(L); TAB[L] = TW.table(SC.words(V[L])); SUITS[L] = T9.suits(L); BOUNDS[L] = T9.bounds(L)


def cell(x):
    return "-" if x != x else f"{x:.3f}"


def med(x):
    return statistics.median(x)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    setup(sys.argv[1], sys.argv[4]); out = Path(sys.argv[5]); out.mkdir(parents=True, exist_ok=True)
    pool = multiprocessing.get_context("fork").Pool(2)
    md = ["## T506: quire word stock", ""]

    def emit(*lines):
        md.extend(lines); print("\n".join(lines), flush=True)

    def walked(label, r):
        got = {}
        for L in "AB":
            for seed, T in zip(SEEDS, pool.map(walk, [(L, r, s) for s in SEEDS], chunksize=1)):
                (out / f"{label}_{L}_seed{seed}.lines.jsonl").write_text(T9.text(T))
            got[L] = [stock(saved(out / f"{label}_{L}_seed{s}.lines.jsonl"), BOUNDS[L]) for s in SEEDS]
        return got

    print(md[0])
    res = dict(t467=walked("t467", 0), narrow=walked("narrow", NARROW))
    flat_ = [x["falls"] for x in res["t467"]["A"]]; narrow = [x["falls"] for x in res["narrow"]["A"]]
    floor = min(x["new"] for x in res["t467"]["A"])
    ok = dict(fall=sum(narrow) >= 4 and sum(flat_) <= 1, new=sum(x["new"] < floor for x in res["narrow"]["A"]) >= 4)
    emit("### Controls (A)", "",
         f"- Fall: narrowing sheet falls in {sum(narrow)} of 5 seeds, T467 in {sum(flat_)} of 5: {'pass' if ok['fall'] else 'FAIL'}",
         f"- New share: narrowing sheet {' '.join(cell(x['new']) for x in res['narrow']['A'])}, T467 lowest {floor:.3f}: "
         f"{'pass' if ok['new'] else 'FAIL'}")

    timm = [tuple(vx.glyphs(w)) for w in vx.timm()]
    res["voynich"], res["timm"] = {}, {}
    for L in "AB":
        res["voynich"][L] = [stock(SC.words(V[L]), BOUNDS[L])]
        T = TW.pour(timm, V[L]); (out / f"timm_{L}.lines.jsonl").write_text(T9.text(T))
        res["timm"][L] = [stock(saved(out / f"timm_{L}.lines.jsonl"), BOUNDS[L])]
    for key, folder, stem in (("t498", "t498", "mut_r010"), ("t503", "t503", "common_r020")):
        res[key] = {L: [stock(saved(out.parent / folder / f"{stem}_{L}{'' if s == SEEDS[0] else f'_seed{s}'}.lines.jsonl"),
                              BOUNDS[L]) for s in SEEDS] for L in "AB"}

    names = [("voynich", "Voynich"), ("timm", "Timm"), ("t467", "T467, no drift"), ("t498", "T498 r 0.1"),
             ("t503", "T503 r 0.2"), ("narrow", "Narrowing control")]
    for L in "AB":
        t = res["voynich"][L][0]
        emit("", f"### Layout {L} (medians over seeds)", "",
             "| Text | Types per quire, first 1,000 tokens | Rho | Seeds that fall | New share | New share matches | "
             "Whole-quire new share |", "|---|---|---:|---:|---:|---:|---:|")
        for key, label in names:
            g = res[key][L]; full = [x for x in g if x["types"]]
            types = " ".join(f"{med(c):g}" for c in zip(*(x["types"] for x in full))) if full else "-"
            hits = "-" if key == "voynich" or t["new"] != t["new"] else f"{sum(match_new(x['new'], t['new']) for x in g)} of {len(g)}"
            emit(f"| {label} | {types} | {cell(med([x['rho'] for x in g]))} | "
                 f"{sum(x['falls'] for x in g) if L == 'A' else 'abstain'}{f' of {len(g)}' if L == 'A' else ''} | "
                 f"{cell(med([x['new'] for x in g]))} | {hits} | {cell(med([x['whole'] for x in g]))} |")

    t = res["voynich"]["A"][0]
    hit = dict(fall=lambda x: x["falls"] == t["falls"], new=lambda x: match_new(x["new"], t["new"]))
    emit("", "### Inclusion rule (A)", "", "| Trait | Control | T503 misses | T467 matches | Joins |", "|---|---|---:|---:|---|")
    res["joins"] = {}
    for k, label in (("fall", "Fall"), ("new", "New share")):
        miss = sum(not hit[k](x) for x in res["t503"]["A"]); good = sum(map(hit[k], res["t467"]["A"]))
        res["joins"][k] = ok[k] and miss >= 4 and good >= 4
        emit(f"| {label} | {'pass' if ok[k] else 'FAIL'} | {miss if ok[k] else '-'} of 5 | {good if ok[k] else '-'} of 5 | "
             f"{'yes' if res['joins'][k] else 'no'} |")
    res["control"] = ok
    (out / "t506.md").write_text("\n".join(md) + "\n"); json.dump(res, open(out / "t506.json", "w"), indent=1)
