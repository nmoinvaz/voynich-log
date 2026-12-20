"""T324: T311's fresh-word message test with a statistic that uses every pair, not only exact repeats: mutual information between the
frequency classes of consecutive fresh words (same page, not adjacent in the text). Classes: the text's word types ranked by count and cut into
16 bins of equal token mass, so a rank word code carries the plaintext's word-order information into the classes. Scribe, message, controls,
null and thresholds as T311.
Usage: t324_fresh_classes.py REPO BIBLES WORK DL"""
import collections, json, math, random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
import t311_fresh_message as M  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

K = 16


def classes(pages):
    c = collections.Counter(w for pg in pages for l in pg for w in l if w); tot = sum(c.values()); out, acc = {}, 0
    for w, n in c.most_common(): out[w] = min(K - 1, int(K * acc / tot)); acc += n
    return out


def mi(fr, words, cl):
    pc = collections.Counter()
    for f, ws in zip(fr, words):
        for (k1, _, _), (k2, _, _), a, b in zip(f, f[1:], ws, ws[1:]):
            if k2 - k1 >= 2: pc[(cl[a], cl[b])] += 1
    n = sum(pc.values()); ca, cb = collections.Counter(), collections.Counter()
    for (a, b), v in pc.items(): ca[a] += v; cb[b] += v
    return sum(v / n * math.log(v * n / (ca[a] * cb[b])) for (a, b), v in pc.items()), n


def score(pages, seed):
    fr = M.fresh(pages); cl = classes(pages); obs, n = mi(fr, [[w for _, w, _ in f] for f in fr], cl); r = random.Random(seed); null = []
    for _ in range(M.SHUF):
        ws = []
        for f in fr:
            cls = {c: [w for _, w, i in f if i == c] for c in (True, False)}
            for c in cls: r.shuffle(cls[c])
            it = {c: iter(cls[c]) for c in cls}; ws.append([next(it[i]) for _, _, i in f])
        null.append(mi(fr, ws, cl)[0])
    m, s = statistics.mean(null), statistics.stdev(null) or 1e-9
    return dict(z=(obs - m) / s, obs=obs, null=m, pairs=n, fresh=sum(len(f) for f in fr), words=sum(len(l) for pg in pages for l in pg))


if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]).resolve(); dl = Path(sys.argv[4])
    fab = repo / "research/2026-12-19-fabrication"; sys.path.insert(0, str(fab)); argv = sys.argv; sys.argv = [argv[0]]
    import fabriquer as F1; LOCAL = F1.retoucher; import fabriquer2 as F2, fabriquer3 as F3  # noqa: E402,E401
    F1.retoucher = LOCAL; sys.argv = argv
    M.SETTINGS = json.loads(next(l for l in (Path(__file__).parent.parent / "results/t310.md").read_text().splitlines() if l.startswith("Best settings: "))[15:])
    V = F3.B.voynich("ZL", "B"); mep, res, _ = F2.section("B", M.SETTINGS["reserve"])
    btypes = [w for w, _ in collections.Counter(w for pg in V for l in pg for w in l if w).most_common()]
    plain = pliny(dl, range(20, 28)); ptypes = [w for w, _ in collections.Counter(plain).most_common()]
    code = {w: btypes[i % len(btypes)] for i, w in enumerate(ptypes)}

    def message(seed, noise):
        r = random.Random(seed); i = r.randrange(len(plain))
        while True:
            w = code[plain[i % len(plain)]]; i += 1
            yield F1.retoucher(w, r) if r.random() < noise else w
    rows = []

    def run(name, pages, seed):
        s = score(pages, seed); rows.append((name, s)); print(f"{name}: z {s['z']:.2f}", file=sys.stderr, flush=True); return s
    clean = [run(f"clean code, seed {g}", M.write(F1, mep, res, g, message(g, 0.0)), g) for g in M.POS]
    noisy = [run(f"1 in 6 respelled, seed {g}", M.write(F1, mep, res, g, message(g, 1 / 6)), g) for g in M.POS]
    neg = [run(f"no message, seed {g}", M.write(F1, mep, res, g), g) for g in M.NEG]
    vb = run("Voynich B", V, 7)
    det = lambda xs: sum(x["z"] >= M.THRESH for x in xs); ok = det(clean) >= 4 and det(noisy) >= 4 and det(neg) <= 2
    md = ["## T324: fresh-word message test, class-level pair information (B)\n",
          f"As T311 (scribe T310 best settings; fresh: no identical or one-edit copy among the last {M.VIEW} words or on the previous page). Statistic: "
          f"MI between the frequency classes ({K} equal-mass bins) of consecutive fresh words, same page, not adjacent; null: fresh words shuffled within page "
          f"and line-initial class, {M.SHUF} times.\n", "| Text | Words | Fresh | Pairs | MI (nats) | Null mean | z |", "|---|---:|---:|---:|---:|---:|---:|"]
    md += [f"| {nm} | {s['words']} | {s['fresh']} ({s['fresh'] / s['words']:.0%}) | {s['pairs']} | {s['obs']:.4f} | {s['null']:.4f} | {s['z']:.2f} |" for nm, s in rows]
    md += ["", f"- Controls: clean code detected {det(clean)}/5, 1 in 6 respelled {det(noisy)}/5, no-message false alarms {det(neg)}/20 (z >= {M.THRESH}) -> {'pass' if ok else 'FAIL'}",
           "- Rule, fixed before the run (T311's): controls need 4/5, 4/5 and at most 2/20; supported if Voynich B z >= 3, else refuted.",
           f"- Voynich B z {vb['z']:.2f}. Verdict: {'control-failed' if not ok else 'supported' if vb['z'] >= M.THRESH else 'refuted'}\n"]
    print("\n".join(md))
