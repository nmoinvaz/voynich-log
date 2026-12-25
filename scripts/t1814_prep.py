"""T1814: the three harder ciphers and their gibbs_t1801 problem files. Plan: results/t1814/plan.md.

Usage: t1814_prep.py REPO BIBLES DL OUT PHASE
PHASE: hash (print the sha256 of every problem) | control | main (write problem and job files under OUT).
REPO is voynich-research. OUT holds training text, so it stays outside the repo."""
import ast, collections, hashlib, json, subprocess, sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
argv, sys.argv = sys.argv, sys.argv[:1] + ["."] * 8  # modules t420 imports read paths from argv on import
import t1801_run as G  # noqa: E402
import t469_decode as K  # noqa: E402
sys.argv = argv

ROUND2 = HERE.parent / "results" / "t1801" / "round2"
BRANCH = "origin/runs/i89-t473:scripts/t473_run.py"
CIPHERS, MODES = ("a", "b", "c"), ("blind", "true")
RESTARTS = dict(blind=48, true=12)
SWEEPS, T0, HOLD, GREEDY, SWAPS = 1000, 5, G.HOLD, G.GREEDY, G.SWAPS
PER = 250


def shared_pairs():
    """T473's own function, read from its branch without checking it out."""
    src = subprocess.run(["git", "-C", str(HERE), "show", BRANCH], capture_output=True, check=True, text=True).stdout
    fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "shared_pairs")
    scope = dict(collections=collections)
    exec(compile(ast.Module([fn], []), BRANCH, "exec"), scope)
    return scope["shared_pairs"]


def pages(words):
    return [words[k:k + PER] for k in range(0, len(words), PER)]


def ciphers(repo):
    """Per cipher: words as unit tuples, the true letters, the merged or shared units, and notes."""
    K.REPO = repo
    tpages, truth, _, _ = K.PARSE(repo)
    plain = [w for pg in tpages for w in pg]
    truth = list(truth)
    out = dict(a=dict(words=plain, truth=truth, marked=set(), notes={}))

    merged_pages, merged_truth, share = K.arm_words("undone", "kt")
    merged = [w for pg in merged_pages for w in pg]
    assert merged_truth == truth and len(merged) == len(plain)
    came, changes = collections.defaultdict(set), collections.Counter()
    for old, new in zip(plain, merged):
        assert [r for r, _ in old] == [r for r, _ in new]
        for u, v in zip(old, new):
            came[v].add(u)
            a, b = G.H.G.findall(u[1]), G.H.G.findall(v[1])
            assert len(a) == len(b)
            changes.update(f"{x}>{y}" for x, y in zip(a, b) if x != y)
    out["b"] = dict(words=merged, truth=truth, marked={v for v, us in came.items() if len(us) > 1},
                    notes=dict(words_changed_by_plant=share, glyph_changes=dict(sorted(changes.items())),
                               units_before=len({u for w in plain for u in w}), units_after=len(came)))

    pairs = shared_pairs()(tpages, truth)
    rewrite = {p[1]: p[0] for p in pairs}
    shared = [tuple(rewrite.get(u, u) for u in w) for w in plain]
    out["c"] = dict(words=shared, truth=truth, marked={p[0] for p in pairs},
                    notes=dict(pairs=[[list(p[0]), list(p[1]), p[2], p[3]] for p in pairs],
                               units_before=len({u for w in plain for u in w}), units_after=len({u for w in shared for u in w})))
    return out


def problem(ctx, c, mode):
    gwords = G.P.glyph_words(pages(c["words"]))
    glyphs = len({g for w in gwords for g in w})
    if mode == "true":
        return G.problem(ctx, c["words"], lambda w: [w], lambda u: u[0], G.glyph_count, glyphs, None, c["words"], c["truth"])
    return G.problem(ctx, gwords, G.L.options, lambda u: u[0], G.glyph_count, glyphs, G.Q_TWO, c["words"], c["truth"])


def split_text(prob, seed, sweeps=SWEEPS, t0=T0, hold=HOLD, greedy=GREEDY, state=None):
    """G.text without the training text: what goes before and after it. seed may be the @SEED@ placeholder."""
    head, tail = G.text(dict(prob, train="@TRAIN@"), sweeps, t0, hold, greedy, seed, state, swaps=SWAPS).split("@TRAIN@\n")
    return head, tail


def check_split(prob):
    head, tail = split_text(prob, "@SEED@")
    assert head + prob["train"] + "\n" + tail.replace("@SEED@", "7") == G.text(prob, SWEEPS, T0, HOLD, GREEDY, 7, swaps=SWAPS)


def stored_state(path):
    said = dict(line.split(" ", 1) for line in path.read_text().splitlines())
    return dict(choice=[int(x) for x in said["choice"].split()], key=[int(x) for x in said["key"].split()])


def control_problems(ctx):
    """name -> (binary mode, problem, state or None, sweeps)."""
    blind = G.blind_problem(ctx)
    return dict(ctl_true=("solve", G.true_problem(ctx), None, SWEEPS),
                ctl_blind=("solve", blind, None, SWEEPS),
                ctl_score=("score", blind, stored_state(ROUND2 / "states" / "blind_seed5.txt"), 0))


def control_jobs():
    """(job id, binary mode, problem, seed): T1801's check 3 restarts, its kept blind restart and the stored blind state."""
    jobs = [(f"ctl-true-s{s}r{r}", "solve", "ctl_true", G.restart_seed("check3", s, r)) for s in G.SEEDS2 for r in range(G.RESTARTS)]
    return jobs + [("ctl-blind-s5r0", "solve", "ctl_blind", G.restart_seed("blind", 5, 0)), ("ctl-score", "score", "ctl_score", 0)]


def main_problems(ctx, cs):
    out = {}
    for c in CIPHERS:
        for mode in MODES:
            prob = problem(ctx, cs[c], mode)
            out[f"{c}_{mode}"] = ("solve", prob, None, SWEEPS)
            out[f"{c}_{mode}_ref"] = ("score", prob, G.reference(prob), 0)
            out[f"{c}_{mode}_climb"] = ("solve", prob, G.reference(prob), 0)
    return out


def main_jobs():
    jobs = [(f"{c}-{mode}-r{r:02d}", "solve", f"{c}_{mode}", G.restart_seed(f"t1814-{c}-{mode}", 0, r))
            for r in range(max(RESTARTS.values())) for c in CIPHERS for mode in MODES if r < RESTARTS[mode]]
    for c in CIPHERS:
        for mode in MODES:
            jobs.append((f"{c}-{mode}-ref", "score", f"{c}_{mode}_ref", 0))
            jobs.append((f"{c}-{mode}-climb", "solve", f"{c}_{mode}_climb", G.restart_seed(f"t1814-{c}-{mode}-ref", 0, 0)))
    return jobs


def files(name, spec, train):
    """The head and tail of one problem file."""
    mode, prob, state, sweeps = spec
    assert prob["train"] == train
    hold, t0 = (HOLD, T0) if sweeps else (0, 1)
    greedy = GREEDY if mode == "solve" else 0
    return split_text(prob, "@SEED@", sweeps, t0, hold, greedy, state)


if __name__ == "__main__":
    repo, bib, dl, out = (Path(a).resolve() for a in sys.argv[1:5])
    phase = sys.argv[5]
    ctx = G.Ctx(repo, bib, dl, out, out, 1)
    cs = ciphers(repo)
    probs = control_problems(ctx) if phase == "control" else main_problems(ctx, cs)
    if phase == "hash":
        probs.update(control_problems(ctx))
    check_split(probs[next(iter(probs))][1])
    if phase == "hash":
        print("train", hashlib.sha256(ctx.train.encode()).hexdigest())
        for name, spec in probs.items():
            head, tail = files(name, spec, ctx.train)
            print(name, hashlib.sha256((head + tail).encode()).hexdigest())
    else:
        (out / "p").mkdir(parents=True, exist_ok=True)
        (out / "p" / "train.txt").write_text(ctx.train + "\n")
        for name, spec in probs.items():
            head, tail = files(name, spec, ctx.train)
            (out / "p" / f"{name}.head").write_text(head)
            (out / "p" / f"{name}.tail").write_text(tail)
        jobs = control_jobs() if phase == "control" else main_jobs()
        (out / f"{phase}.jobs").write_text("".join(f"{i} {m} {p} {s}\n" for i, m, p, s in jobs))
        sizes = {n: dict(units=len(s[1]["units"]), word_types=len(s[1]["types"]), words=len(s[1]["words"]), letters=len(s[1]["truth"]),
                         glyphs=s[1]["glyphs"]) for n, s in probs.items() if not n.endswith(("_ref", "_climb", "_score"))}
        print(json.dumps(dict(jobs=len(jobs), problems=sizes, notes={c: cs[c]["notes"] for c in cs} if phase == "main" else None), indent=1))
