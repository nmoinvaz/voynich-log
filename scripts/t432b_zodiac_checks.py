"""T432b (exploratory, after T432 found glyph counts rising along the zodiac rings): is the rise a count, or a habit of any labels?
- per ring: rho of glyph count vs position, and how many rings rise;
- the ring order checked against ZL's clock positions (<!HH:MM>), and rho with positions taken from the clock;
- first label dropped, first and last dropped;
- the same statistic on every other label kind, in runs of consecutive labels of one kind on a page (@ starts a run), >= 8 labels.
Null: label texts shuffled over the positions of their ring or run, 5,000x (a first run moved the clock positions with the
labels, which tests nothing; fixed before this output).
Usage: t432b_zodiac_checks.py REPO BIBLES WORK DL OUT.md"""
import random, re, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from t432_zodiac_count import G, rho  # noqa: E402

NNULL, MINR, SEED = 5000, 8, 4322


def runs(path, kinds):
    out, cur = [], None
    for raw in open(path, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)(L\w?)>\s*(.*)", raw)
        if not m or m[4] not in kinds: continue
        clock = re.search(r"<!(\d\d):(\d\d)>", m[5]); t = re.sub(r"<[^>]*>", "", m[5])
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", t); t = re.sub(r"\{([^}]*)\}", r"\1", t); g = G.findall(re.sub(r"[^a-z]", "", t))
        if m[3] == "@" or cur is None or cur[0] != m[1] or cur[1] != m[4]: cur = (m[1], m[4], []); out.append(cur)
        if g: cur[2].append((g, (int(clock[1]) % 12) * 60 + int(clock[2]) if clock else None))
    return [r for r in out if len(r[2]) >= MINR]


def mean_abs(R, pos=None):
    rs = [rho([len(g) for g, _ in ls], pos(ls) if pos else list(range(len(ls)))) for ls in R]
    return statistics.mean(abs(r) for r in rs), statistics.mean(rs), rs


def shuf(ls, rnd):
    """Label texts shuffled over the ring's positions, which stay in place."""
    gs = [g for g, _ in ls]; rnd.shuffle(gs); return [(g, c) for g, (_, c) in zip(gs, ls)]


def perm(R, rnd, pos=None):
    a, s, rs = mean_abs(R, pos); hits = sum(mean_abs([shuf(ls, rnd) for ls in R], pos)[0] >= a for _ in range(NNULL))
    return a, s, rs, (1 + hits) / (1 + NNULL)


def unwrap(ls):
    """Clock minutes measured from the first label's position, going clockwise."""
    c0 = ls[0][1]; return [((c - c0) % 720) for _, c in ls]


if __name__ == "__main__":
    repo, out = Path(sys.argv[1]), Path(sys.argv[5]); rnd = random.Random(SEED); zl = repo / "voynich_20261028/data/ZL3b-n.txt"
    Z = [r[2] for r in runs(zl, {"Lz"})]; md = ["## T432b (exploratory): checks on the glyph-count rise along the zodiac rings\n"]
    a, s, rs, p = perm(Z, rnd)
    md += [f"Locus order (as T432, ZL): mean abs rho {a:.3f}, signed {s:+.3f}, p {p:.4f}; rings rising {sum(r > 0 for r in rs)} of {len(rs)}.\n",
           "Per ring rho: " + ", ".join(f"{r:+.2f}" for r in rs) + "\n"]
    Zc = [ls for ls in Z if all(c is not None for _, c in ls)]
    agree = statistics.mean(rho(list(range(len(ls))), unwrap(ls)) for ls in Zc)
    a, s, rs, p = perm(Zc, rnd, unwrap)
    md.append(f"Clock order ({len(Zc)} rings with every clock position): rho(locus order, clock) {agree:.3f}; glyph count vs clock: mean abs rho {a:.3f}, signed {s:+.3f}, p {p:.4f}.\n")
    for name, cut in (("first label dropped", lambda ls: ls[1:]), ("first and last dropped", lambda ls: ls[1:-1])):
        a, s, rs, p = perm([cut(ls) for ls in Z], rnd); md.append(f"{name}: mean abs rho {a:.3f}, signed {s:+.3f}, p {p:.4f}.\n")
    md += ["### Other label kinds (runs of one kind on a page, >= 8 labels)\n", "| Kind | Runs | Labels | Mean abs rho | Signed mean | Rising runs | p |", "|---|---:|---:|---:|---:|---:|---:|"]
    for k in ("Lf", "L0", "Ls", "Ln", "Lt", "Lc"):
        R = [r[2] for r in runs(zl, {k})]
        if not R: md.append(f"| {k} | 0 | 0 | | | | |"); continue
        a, s, rs, p = perm(R, rnd); md.append(f"| {k} | {len(R)} | {sum(map(len, R))} | {a:.3f} | {s:+.3f} | {sum(r > 0 for r in rs)} of {len(rs)} | {p:.4f} |")
        print(k, a, s, p, file=sys.stderr, flush=True)
    out.parent.mkdir(parents=True, exist_ok=True); out.write_text("\n".join(md)); print("\n".join(md))
