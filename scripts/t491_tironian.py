"""T491: T454's sign-word matching with an annealed matcher and a specificity control. See results/t491/plan.md.
Usage: t491_tironian.py REPO BIBLES WORK DL OUTDIR JOB... (JOB: a test name, or "report"). A run stops after
MINUTES and keeps its progress in OUTDIR/tests; run it again to go on."""
import ctypes as C, json, random, subprocess, sys, tempfile, time
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent))
import t454_tironian as T4  # noqa: E402
from t454_tironian import abbreviate, bible, cut, mx, norm, pliny, profile, save, vx, zl_lines  # noqa: E402

SEED, K, STARTS, MOVES, SHUFFLES, LAM, HELD, MINUTES = 491, 30, 200, 20000, 299, .5, 300000, 18
REFS = ("Bible", "Pliny")
RECOVERY = ["rec_A", "rec_B"]
MEANINGLESS = [f"{g}_{L}_{n}" for g in ("timm", "walk") for L in "AB" for n in REFS]
VOYNICH = [f"V_{L}_{n}" for L in "AB" for n in REFS]


def build():
    lib_path = Path(tempfile.mkdtemp()) / "t491_match.so"
    subprocess.run(["cc", "-O3", "-ffast-math", "-shared", "-fPIC", "-o", str(lib_path), str(Path(__file__).with_name("t491_match.c"))], check=True)
    lib = C.CDLL(str(lib_path)); D = np.ctypeslib.ndpointer(np.float64, flags="C"); I = np.ctypeslib.ndpointer(np.int32, flags="C")
    lib.match.restype = C.c_double; lib.match.argtypes = [D] * 6 + [C.c_double, C.c_int, C.c_int, C.c_uint64, I, I]
    return lib


def match(S, T):
    """(matching, mean cosine, starts that reached the best objective)."""
    arr = lambda x: np.ascontiguousarray(x, np.float64)
    out, again = np.zeros(K, np.int32), np.zeros(1, np.int32)
    obj = LIB.match(*map(arr, S[1:]), *map(arr, T[1:]), LAM, STARTS, MOVES, SEED, out, again)
    s, o = T4.scores(S, T, out[None].astype(int))
    assert abs(o[0] - obj) < 1e-6, (o[0], obj)
    return out, float(s[0]), int(again[0])


class Data:
    def __init__(self, repo, dl):
        self.repo = repo
        abbr = lambda ws: [abbreviate(w, True) for w in ws]
        self.bib = abbr([w for w in map(norm, bible(dl, "Latin")) if w]); self.pl = abbr(pliny(dl))
        self.lens = {L: [len(ws) for lang, _, ws, _, _ in zl_lines(repo) if lang == L] for L in "AB"}

    def source(self, job, out):
        """(source lines, reference profile, code to word or None)."""
        kind, L, *ref = job.split("_"); lens = self.lens[L]
        if kind == "rec":
            src = cut(self.bib[HELD:], lens); used = sum(map(len, src))
            T = profile(cut(self.bib[:HELD] + self.bib[HELD + used:], lens, True))
            vocab = sorted({w for l in src for w in l}); code = [(f"w{i}",) for i in range(len(vocab))]; random.Random(SEED).shuffle(code)
            enc = dict(zip(vocab, code)); lines = [[enc[w] for w in l] for l in src]
            save(lines, out / f"control_code_{L}.lines.jsonl")
            return lines, T, {v: k for k, v in enc.items()}
        if kind == "timm":
            lines = cut([tuple(vx.glyphs(w)) for w in vx.timm()], lens)
            save(lines, out / f"timm_{L}.lines.jsonl")
        elif kind == "walk":
            path = out.parent / "t455" / f"{L}_s06_jump.lines.jsonl"
            lines = [[tuple(w) for w in json.loads(l)] for l in path.open()]
        else:
            lines = [[tuple(g) for g in ws] for lang, _, ws, _, _ in zl_lines(self.repo) if lang == L]
        text = self.bib if ref == ["Bible"] else self.pl
        return lines, profile(cut(text, lens, True)), None


def run(job, data, out, deadline):
    path = out / "tests" / f"{job}.json"
    r = json.loads(path.read_text()) if path.exists() else {"null": []}
    if len(r["null"]) == SHUFFLES: return True
    src, T, dec = data.source(job, out)
    if "S" not in r:
        S = profile(src); p, s, again = match(S, T)
        r.update(S=s, starts_at_best=again, words=sum(map(len, src)), pairs=[[" ".join(S[0][i]), " ".join(T[0][p[i]])] for i in range(K)])
        if dec:
            r["recovered"] = sum(dec[S[0][i]] == T[0][p[i]] for i in range(K)) / K
            r["in_both_lists"] = len({dec[w] for w in S[0]} & set(T[0])) / K
    sh = random.Random(SEED + 2)
    for i in range(SHUFFLES):
        lines = [sh.sample(l, len(l)) for l in src]  # drawn every time, so a resumed run sees the same copies
        if i < len(r["null"]): continue
        r["null"].append(match(profile(lines), T)[1])
        if len(r["null"]) % 20 == 0 or len(r["null"]) == SHUFFLES or time.time() > deadline:
            path.write_text(json.dumps(r))
        if time.time() > deadline: break
    done = len(r["null"]) == SHUFFLES
    print(job, len(r["null"]), {k: v for k, v in r.items() if k not in ("null", "pairs")}, p_value(r), flush=True)
    return done


def p_value(r):
    return (1 + sum(x >= r["S"] - 1e-12 for x in r["null"])) / (1 + len(r["null"]))


def load(out, job):
    path = out / "tests" / f"{job}.json"
    r = json.loads(path.read_text()) if path.exists() else None
    return r if r and len(r["null"]) == SHUFFLES else None


def controls(out):
    """(both controls complete, control 1 passes, control 2 passes, relabeled Latin beats the null)."""
    rs = {j: load(out, j) for j in RECOVERY + MEANINGLESS}
    if any(r is None for r in rs.values()): return False, False, False, False
    return (True, all(rs[j]["recovered"] >= .5 for j in RECOVERY), all(p_value(rs[j]) >= .01 for j in MEANINGLESS),
            all(p_value(rs[j]) < .01 for j in RECOVERY))


def report(out):
    res = {j: load(out, j) for j in RECOVERY + MEANINGLESS + VOYNICH}
    done, c1, c2, power = controls(out)
    assert done, "controls not finished"

    def row(label, j):
        r = res[j]; null = np.array(r["null"])
        return (f"| {label} | {r['words']:,} | {r['S']:.3f} | {null.mean():.3f} | {np.quantile(null, .99):.3f} | {p_value(r):.3f} | "
                f"{'yes' if p_value(r) < .01 else 'no'} | {r['starts_at_best']} |")

    head = ["| Source vs reference | Words | S | Shuffled S, mean | Shuffled S, q99 | p | Beats | Starts at best |", "|---|---:|---:|---:|---:|---:|---|---:|"]
    lines = ["## T491: common words as single signs, stronger matcher", "",
             f"{STARTS} annealed starts of {MOVES:,} swaps; {SHUFFLES} within-line shuffles.", "", "### Control 1: relabeled Latin Bible", "",
             "| Size | Words | Recovered of 30 | In both top lists | S | p against shuffles |", "|---|---:|---:|---:|---:|---:|"]
    for j in RECOVERY:
        r = res[j]
        lines.append(f"| {j[-1]} | {r['words']:,} | {r['recovered']:.0%} | {r['in_both_lists']:.0%} | {r['S']:.3f} | {p_value(r):.3f} |")
    lines += ["", f"Control 1 passes: {c1}", "", "### Control 2: meaningless text must not beat the null", ""] + head
    for j in MEANINGLESS:
        g, L, n = j.split("_")
        lines.append(row(f"{'Timm' if g == 'timm' else 'Table walk'}, {L} layout, vs {n}", j))
    lines += ["", f"Control 2 passes: {c2}", ""]
    if c1 and c2:
        assert all(res[j] for j in VOYNICH), "Voynich not finished"
        lines += ["### Voynich", ""] + head + [row(f"Voynich {j.split('_')[1]} vs {j.split('_')[2]}", j) for j in VOYNICH]
        ps = [p_value(res[j]) for j in VOYNICH]
        verdict = "favored" if all(p < .01 for p in ps) else "refuted" if all(p > .2 for p in ps) and power else "undecided"
    else:
        verdict = "control-failed** (Voynich not scored)"
    lines += ["", f"Verdict: **{verdict}" + ("" if verdict.endswith(")") else "**")]
    (out / "t491.md").write_text("\n".join(lines) + "\n"); print("\n".join(lines))
    json.dump({j: r for j, r in res.items() if r}, open(out / "t491.json", "w"))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo, dl, out = Path(sys.argv[1]), Path(sys.argv[4]), Path(sys.argv[5])
    jobs = sys.argv[6:]
    if jobs == ["report"]:
        report(out); sys.exit()
    if any(j in VOYNICH for j in jobs):
        done, c1, c2, _ = controls(out)
        if not (done and c1 and c2): sys.exit("controls not passed: Voynich not scored")
    (out / "tests").mkdir(parents=True, exist_ok=True)
    LIB = build(); data = Data(repo, dl); deadline = time.time() + 60 * MINUTES
    for job in jobs:
        if not run(job, data, out, deadline): sys.exit(3)
