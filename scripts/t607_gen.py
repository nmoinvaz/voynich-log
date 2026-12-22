"""T607: regenerate T580 B seed 900 with one of the scribe's habits removed and record the cipher units of every written word. Plan: results/t607/plan.md.
Imports T587's recorder and the T579/T580 generators and edits none of them. One variant per process, so no table state leaks between variants.
Usage: PYTHONHASHSEED=0 python3 -P -s -B t607_gen.py REPO BIBLES WORK DL OUTDIR SLOTDL VARIANT
VARIANT is one of VARIANTS, or `t572_ref` (T572's own make, the reference for no_cap, lines and layout only)."""
import collections, hashlib, json, os, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
VARIANT = sys.argv[7]
sys.argv[7] = "t580"  # t587_gen reads its text name from argv at import
import t579_tables_lift_cap as E579  # noqa: E402
ORIG_PLACE = E579.place  # T579's own place; importing T580 replaces it by the run-on copy
import t587_gen as TG  # noqa: E402
sys.argv[7] = VARIANT
import t572_tables_lift as P572  # noqa: E402

G, F, S22 = TG.G, TG.F, TG.S22
E = G.E
RES, OUT = HERE.parent / "results", Path(sys.argv[5]).resolve()
SEED, PH = 900, .05
# name: (label, generator call). x is T580's run-on chance, ph the inner lift, tables the desk size, q the chart share of B (None keeps .7)
VARIANTS = {
    "t580": dict(label="as is (T580)", x=.25, ph=PH, tables=4, q=None, orig=False),
    "no_lift": dict(label="no inner lift (p_h 0)", x=.25, ph=0.0, tables=4, q=None, orig=False),
    "no_runon": dict(label="no run-on (x 0)", x=0.0, ph=PH, tables=4, q=None, orig=False),
    "no_cap": dict(label="no cap, no run-on (T572's scribe)", x=None, ph=PH, tables=4, q=None, orig=True),
    "six_tables": dict(label="six tables (k 6)", x=.25, ph=PH, tables=6, q=None, orig=False),
    "chart_off": dict(label="chart off (q 0)", x=.25, ph=PH, tables=4, q=0, orig=False),
    "three_tables": dict(label="three tables (k 3, in place of k 1)", x=.25, ph=PH, tables=3, q=None, orig=False),
}
STORED = {"t580": "t580/B_seed900", "no_cap": None}


def call_text(v):
    """The generator call as plan.md states it."""
    s = VARIANTS[v]
    if s["orig"]: return f't579 make(("t572", 0, "B", {s["ph"]}, {SEED})) with T579\'s own place, desk of {s["tables"]} tables'
    extra = (f", E.TABLES = {s['tables']}" if s["tables"] != 4 else "") + (f", F.Q['B'] = {s['q']}" if s["q"] is not None else "")
    return f't580 make({s["x"]}, "B", {s["ph"]}, {SEED}){extra}'


def generate(v):
    s = VARIANTS[v]
    assert F is sys.modules["t489_fusion"], "chart share lives in t489_fusion.Q"
    (OUT / "grid").mkdir(parents=True, exist_ok=True)
    G.setup(OUT)
    E.place = TG.wrap(ORIG_PLACE if s["orig"] else E.place)
    E.TABLES = s["tables"]
    if s["q"] is not None: F.Q.update(B=s["q"])
    if s["orig"]: return E.make(("t572", 0, "B", s["ph"], SEED))
    return G.make(s["x"], "B", s["ph"], SEED)


def reference():
    """T572's own scribe on four tables at p_h .05, seed 900."""
    (OUT / "grid").mkdir(parents=True, exist_ok=True)
    P572.setup(OUT)
    return P572.make((4, "B", PH, SEED))


def summarize(rec):
    """Units per written word, and entries (plaintext units) split across two written words."""
    words = [w for ln in rec for w in ln]
    size = collections.Counter(min(len(w), 3) for w in words)
    flat = [(i, j) for i, w in enumerate(words) for j in range(len(w))]
    roles = [words[i][j][0] for i, j in flat]
    pairs = split = 0
    for k, r in enumerate(roles):
        if r == "P":
            pairs += 1
            split += flat[k][0] != flat[k + 1][0]
    entries = sum(1 for r in roles if r in "UB") + pairs
    n = len(words)
    return dict(words=n, units=len(roles), roles=dict(collections.Counter(roles)), words_1_unit=size[1] / n, words_2_units=size[2] / n,
                words_3plus_units=size[3] / n, entries=entries, pair_entries=pairs, entries_split=split,
                split_share_of_entries=split / entries, split_share_of_pair_entries=split / pairs if pairs else 0.0)


if __name__ == "__main__":
    assert os.environ.get("PYTHONHASHSEED") == "0" and not sys.flags.ignore_environment
    OUT.mkdir(parents=True, exist_ok=True)
    if VARIANT == "t572_ref":
        X, _ = reference()
        (OUT / "t572_ref.lines.jsonl").write_text(F.dump(X)); (OUT / "t572_ref.layout.json").write_text(S22.layout(X))
        print("t572_ref written", flush=True); sys.exit(0)
    X, truth = generate(VARIANT)
    lines, layout = F.dump(X), S22.layout(X)
    stored = STORED.get(VARIANT)
    same = None if stored is None else [lines == (RES / f"{stored}.lines.jsonl").read_text(), layout == (RES / f"{stored}.layout.json").read_text()]
    rec = TG.records(X)
    (OUT / f"{VARIANT}_B_units.jsonl").write_text("".join(json.dumps(ln, separators=(",", ":")) + "\n" for ln in rec))
    (OUT / f"{VARIANT}_B.lines.jsonl").write_text(lines); (OUT / f"{VARIANT}_B.layout.json").write_text(layout)
    info = dict(variant=VARIANT, label=VARIANTS[VARIANT]["label"], call=call_text(VARIANT), lines_sha256=hashlib.sha256(lines.encode()).hexdigest(),
                layout_sha256=hashlib.sha256(layout.encode()).hexdigest(), identical_to_stored=same, halves_disagree_with_t544=TG.REC.bad,
                lines=len(rec), letters=sum(len(u[2]) for ln in rec for w in ln for u in w), **summarize(rec))
    (OUT / f"{VARIANT}_B_gen.json").write_text(json.dumps(info, indent=1) + "\n")
    print(json.dumps(info), flush=True)
    sys.exit(0 if same is None or all(same) else 3)
