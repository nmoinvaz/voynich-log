"""T307: (a) cylinder cipher with word-sized disk entries: do identical words recur at multiples of the disk count? (b) letter grid behind a cross-shaped reading: equal-length lines?
Usage: t307_cylinder.py REPO BIBLES WORK DL"""
import random, statistics, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402
from anomaly_map import headers  # noqa: E402
from t130_133 import zl_lines  # noqa: E402
from t223_solver3 import pliny  # noqa: E402

MAXLAG, NS, T, SEEDS, NEG, PERIODS, VOCAB = 32, range(3, 16), 4.0, range(1, 6), 20, (5, 7, 12), 300

def voynich(repo, L):
    pages, last = [], None
    for lang, pg, w, *_ in zl_lines(repo):
        if lang != L: continue
        if pg != last: pages.append([]); last = pg
        pages[-1].append([tuple(x) for x in w])
    return pages

def profile(pages):
    hit, tot = [0] * (MAXLAG + 1), [0] * (MAXLAG + 1)
    for pg in pages:
        s = [w for ln in pg for w in ln]
        for d in range(1, MAXLAG + 1):
            for i in range(len(s) - d): hit[d] += s[i] == s[i + d]; tot[d] += 1
    return [hit[d] / tot[d] if tot[d] else 0.0 for d in range(MAXLAG + 1)]

def period_z(S):
    r = {m: S[m] - (S[m - 1] + S[m + 1]) / 2 for m in range(2, MAXLAG)}
    med = statistics.median(r.values()); mad = 1.4826 * statistics.median(abs(x - med) for x in r.values()) or 1e-12
    return {n: (statistics.mean(r[m] for m in r if m % n == 0) - med) / (mad / sum(m % n == 0 for m in r) ** .5) for n in NS}

def cylinder(letters, layout, vocab, n, k, seed, mode):
    rnd = random.Random(seed); alpha = sorted(set(letters)); start = rnd.randrange(len(letters) // 2)
    disks = []
    for _ in range(n):
        e = rnd.sample(vocab, k * len(alpha)); disks.append({a: e[i * k:(i + 1) * k] for i, a in enumerate(alpha)})
    out, i, j = [], start, 0
    for page in layout:
        pg = []
        for m in page:
            ln = []
            for p in range(m):
                d = j % n if mode == "in turn" else p % n if mode == "reset each line" else rnd.randrange(n)
                ln.append(rnd.choice(disks[d][letters[i]])); i += 1; j += 1
            pg.append(ln)
        out.append(pg)
    return out

if __name__ == "__main__":
    mx.setup(sys.argv[1], sys.argv[4]); repo = Path(sys.argv[1]); dl = Path(sys.argv[4])
    letters = "".join(pliny(dl, range(20, 28)))
    print(f"## T307: cylinder cipher with word-sized entries, and letter grids for a cross-shaped reading\n\nPlaintext for controls: Pliny NH 20-27, {len(letters)} letters. Detection: z(n) > {T}.\n")
    print("### (a) Identical words at multiples of the disk count\n\n| Text | Language layout | Disks | Entries per letter | Runs | z(true n) > 4 | Max z over n 3-15 (mean) | Best n (most common) |\n|---|---|---:|---:|---:|---:|---:|---|")
    V, ok_pos, ok_neg = {}, [], []
    for L in "AB":
        pages = voynich(repo, L); layout = [[len(ln) for ln in pg] for pg in pages]
        vocab = [w for w, _ in Counter(w for pg in pages for ln in pg for w in ln).most_common(VOCAB)]
        def run(n, k, mode, seeds):
            zs = [period_z(profile(cylinder(letters, layout, vocab, n, k, s, mode))) for s in seeds]
            hits = [z[n] > T for z in zs] if mode != "random disk" else [max(z.values()) > T for z in zs]
            best = Counter(max(z, key=z.get) for z in zs).most_common(1)[0][0]
            return hits, statistics.mean(max(z.values()) for z in zs), best
        for mode, k, ns, seeds in (("in turn", 1, PERIODS, SEEDS), ("in turn", 3, PERIODS, SEEDS), ("reset each line", 1, PERIODS, SEEDS), ("random disk", 1, (7,), range(100, 100 + NEG))):
            for n in ns:
                hits, mz, best = run(n, k, mode, seeds)
                if mode == "in turn" and k == 1: ok_pos += hits
                if mode == "random disk": ok_neg += hits
                col = f"{sum(hits)}/{len(hits)}" if mode != "random disk" else f"{sum(hits)}/{len(hits)} (false alarms)"
                print(f"| Cylinder, disks {mode} | {L} | {n} | {k} | {len(hits)} | {col} | {mz:.2f} | {best} |", flush=True)
        S = profile(pages); z = period_z(S); V[L] = (S, z)
        print(f"| Voynich | {L} | ? | ? | 1 | - | {max(z.values()):.2f} | {max(z, key=z.get)} |", flush=True)
    pos, neg = sum(ok_pos) / len(ok_pos), 1 - sum(ok_neg) / len(ok_neg); ok = pos >= .9 and neg >= .9
    print(f"\n- Controls (positive detection {pos:.0%} >= 90%; negative quiet {neg:.0%} >= 90%): {'PASS' if ok else 'FAIL'}")
    hit = any(max(V[L][1].values()) > T for L in "AB")
    print("- Voynich -> " + (("supported" if hit else "refuted") if ok else "no verdict"))
    for L in "AB":
        S, z = V[L]
        print(f"- Voynich {L} identical-word rate by lag (x1000): " + " ".join(f"{d}:{1000 * S[d]:.1f}" for d in range(1, MAXLAG + 1)))
        print(f"- Voynich {L} z by disk count: " + " ".join(f"{n}:{z[n]:+.2f}" for n in NS))

    print("\n### (b) Equal-length lines (letter grid)\n")
    H = headers(repo); pg_lines = {}
    for lang, pg, w, start, end in zl_lines(repo):
        if not end: pg_lines.setdefault(pg, []).append((sum(len(x) for x in w), len(w)))
    rows = []
    for pg, ls in pg_lines.items():
        if len(ls) < 10: continue
        g = [a for a, _ in ls]; wc = [b for _, b in ls]; mg = Counter(g).most_common(1)[0][0]; mw = Counter(wc).most_common(1)[0][0]
        rows.append((pg, H.get(pg, {}).get("I", "?"), len(ls), sum(abs(x - mg) <= 1 for x in g) / len(ls), sum(x == mw for x in wc) / len(ls),
                     statistics.pstdev(g) / statistics.mean(g), mg, mw))
    print(f"Pages with >= 10 lines that are not paragraph-final: {len(rows)}. Grid viable if >= 80% of those lines are within 1 glyph of the page's mode, or exactly at its modal word count.\n")
    print("| Section | Pages | Median share within 1 glyph of mode | Best page | Median share at modal word count | Best page | Median glyph-count CV | Pages viable |\n|---|---:|---:|---|---:|---|---:|---:|")
    for sec in sorted({r[1] for r in rows}) + ["all"]:
        rs = [r for r in rows if sec == "all" or r[1] == sec]; bg = max(rs, key=lambda r: r[3]); bw = max(rs, key=lambda r: r[4])
        print(f"| {sec} | {len(rs)} | {statistics.median(r[3] for r in rs):.0%} | {bg[0]} {bg[3]:.0%} | {statistics.median(r[4] for r in rs):.0%} | {bw[0]} {bw[4]:.0%} | "
              f"{statistics.median(r[5] for r in rs):.2f} | {sum(r[3] >= .8 or r[4] >= .8 for r in rs)} |")
    viable = [r for r in rows if r[3] >= .8 or r[4] >= .8]
    print(f"\n- Grid -> {'supported on ' + ', '.join(r[0] for r in viable) if viable else 'refuted'} (no generated controls: a Hrabanus-style grid scores 100% by construction)")
