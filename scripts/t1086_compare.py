"""T1086: compare the T576 replay with results/t576, its full-text commit and F655; write compare.md and texts.sha256.
Usage (from the worktree root): PYTHONHASHSEED=0 python3.14 -P -s -B scripts/t1086_compare.py WORK [REPLAYDIR]"""
import collections, csv, hashlib, json, os, statistics, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
work = sys.argv[1]
REP = Path(sys.argv[2] if len(sys.argv) > 2 else ROOT / "results/t1086/replay/t576").resolve()
OLD, COMMIT = ROOT / "results/t576", "66bb3c7"
home = Path.home()
DL = home / "Source/voynich-log/dl"
sys.argv = ["", str(home / "Source/voynich-research"), str(DL / "bible"), work, str(DL), work, str(DL)]
import t576_open_concentration as A  # noqa: E402
A.V.setup()

out, bad = [], []
def P(*lines): out.extend(lines)
def sha(b): return hashlib.sha256(b).hexdigest()
def check(ok, what):
    if not ok: bad.append(what)
    return "yes" if ok else "NO"
def row(name, old, new, ok=None):
    P(f"| {name} | {old} | {new} | {check(old == new if ok is None else ok, name)} |")
def head(title): P("", f"## {title}", "", "| Number | T576 | Replay | Same |", "|---|---|---|---|")


def leaves(x, path=""):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, f"{path}/{k}")
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, f"{path}/{i}")
    else: yield path, x


old, new = (json.loads((d / "t576.json").read_text()) for d in (OLD, REP))
a, b = dict(leaves(old)), dict(leaves(new))
diff = sorted(k for k in a.keys() | b.keys() if k not in a or k not in b or repr(a[k]) != repr(b[k]))
numbers = sum(isinstance(v, (int, float)) and not isinstance(v, bool) for v in a.values())
P("# T1086 compared numbers and files", "", "## Files", "", "| File | Result | Same |", "|---|---|---|")
P(f"| t576.json | {len(a)} values ({numbers} numbers), {len(diff)} differ; "
  f"bytes {'identical' if (OLD / 't576.json').read_bytes() == (REP / 't576.json').read_bytes() else 'differ (run order)'} | {check(not diff, 't576.json values')} |")
for k in diff[:40]: P(f"| t576.json {k} | {a.get(k)!r} -> {b.get(k)!r} | NO |")
tops = collections.Counter(k.split("/")[1] for k, v in a.items() if isinstance(v, (int, float)) and not isinstance(v, bool))
P(*(f"| t576.json `{g}` | {n} numbers, {sum(k.split('/')[1] == g for k in diff)} differ | {'yes' if not any(k.split('/')[1] == g for k in diff) else 'NO'} |"
    for g, n in tops.items()))
for name in ("controls.md", "t576.md", "t576.svg", "run.log"):
    x, y = (OLD / name).read_text().splitlines(), (REP / name).read_text().splitlines()
    if x == y: P(f"| {name} | {len(x)} lines, byte-identical | yes |"); continue
    if name == "run.log":
        ok = sorted(x) == sorted(y)
        P(f"| {name} | {len(x)} and {len(y)} lines, {'same set, order differs' if ok else 'lines differ'} | {check(ok, name)} |")
    else:
        d = [(i + 1, p, q) for i, (p, q) in enumerate(zip(x, y)) if p != q]
        host = name == "t576.svg" and len(x) == len(y) and all("macOS" in p and "macOS" in q for _, p, q in d)
        P(f"| {name} | {len(d)} of {len(x)} lines differ (lines {', '.join(str(i) for i, _, _ in d[:8])})"
          f"{', the host footnote only' if host else ''} | {check(host, name)} |")

files = sorted(p for p in REP.iterdir() if p.name.endswith((".lines.jsonl", ".layout.json")))
shas, same_old, same_main, n_main = [], 0, 0, 0
for p in files:
    data = p.read_bytes()
    shas.append(f"{sha(data)}  {p.relative_to(ROOT) if p.is_relative_to(ROOT) else p.name}")
    same_old += data == subprocess.check_output(["git", "-C", str(ROOT), "show", f"{COMMIT}:results/t576/{p.name}"])
    if (OLD / p.name).exists(): n_main += 1; same_main += data == (OLD / p.name).read_bytes()
old_n = sum(n.endswith((".lines.jsonl", ".layout.json")) for n in subprocess.check_output(
    ["git", "-C", str(ROOT), "ls-tree", "-r", "--name-only", COMMIT, "results/t576"], text=True).split())
P(f"| texts and layouts vs {COMMIT} | {same_old} of {old_n} byte-identical ({len(files)} replayed) | {check(same_old == old_n == len(files), 'texts')} |")
P(f"| B seed 860 copies on main | {same_main} of {n_main} byte-identical | {check(same_main == n_main == 14, 'main copies')} |")
(REP.parent / "texts.sha256").write_text("\n".join(shas) + "\n")

# results/t576/plan.md: opening shares and ending counts
M, D = A.M, A.V.R.D
conc, cards = A.concentrations(), D.deck("fixed", 2)
head("Opening shares (plan.md)")
for line in (OLD / "plan.md").read_text().splitlines():
    cell = [c.strip() for c in line.strip("|").split("|")]
    if not line.startswith("|") or cell[0] not in A.TABLES: continue
    t, n_cards, common, distinct, c_old, q_old = cell
    first = collections.Counter(M.glyphs(s)[0] for c, s in M.BASE.items()
                                if c.split("_")[0] in ("unigram", "prefix") and c.split("_")[1] == t)
    listed = {g: int(n) for g, n in (x.split() for x in common.split(", "))}
    unlisted = max((v for g, v in first.items() if g not in listed), default=0)
    row(f"{t} cards", n_cards, str(cards[t]))
    row(f"{t} commonest openings", common, ", ".join(f"{g} {first[g]}" for g in listed),
        all(first[g] == n for g, n in listed.items()) and unlisted <= min(listed.values()))
    row(f"{t} distinct openings", distinct, str(len(first)))
    row(f"{t} concentration", c_old, f"{new['concentration'][t]:.6f}", c_old == f"{new['concentration'][t]:.6f}" == f"{conc[t]:.6f}")
    k, n = new["q_share"][t] * first.total(), first.total()
    row(f"{t} q share", q_old, f"{round(k)} of {n} ({new['q_share'][t]:.1%})")
row("distinct first glyphs, all tables", "19", str(len({M.glyphs(s)[0] for c, s in M.BASE.items()
                                                        if c.split("_")[0] in ("unigram", "prefix")})))
ends = collections.Counter(w[-1] for l in (ROOT / "results/t535/B_seed610.lines.jsonl").read_text().splitlines() for w in json.loads(l))
for g, n in (("y", "10,030"), ("r", "3,848"), ("n", "3,748"), ("l", "2,720")): row(f"words ending in {g}, T535 B seed 610", n, f"{ends[g]:,}")

# t576.md Reading and F655, recomputed from the replayed t576.json
runs, edge = new["runs"], new["edge"]
T = list(A.TABLES)
F655 = next(r for r in csv.reader((ROOT / "findings.csv").open()) if r and r[0] == "F655")
head("F655 (findings.csv)")
row("verdict", F655[3], new["verdict"])
row("rho B, concentration", "+.14", f"{new['rho_conc']['B']:+.2f}".replace("0.", "."))
row("rho A, concentration", "+.09", f"{new['rho_conc']['A']:+.2f}".replace("0.", "."))
row("rho B, gamma1 and gamma2 tied", "+.29", f"{new['rho_conc_tied']['B']:+.2f}".replace("0.", "."))
row("rho B, q share", "-.90", f"{new['rho_q']['B']:+.2f}".replace("0.", "."))
gap_old, gap_new = (x["concentration"]["gamma1"] - x["concentration"]["gamma2"] for x in (old, new))
row("gamma1 - gamma2 concentration", ".000015", f"{gap_new:.6f}"[1:])
row("same gap, unrounded, both t576.json", f"{gap_old:.10f}"[1:], f"{gap_new:.10f}"[1:])
for t, v in (("gamma2", ".255"), ("beta1", ".235"), ("beta2", ".230"), ("beta3", ".218"), ("alpha", ".215"), ("gamma1", ".207")):
    row(f"B edge, r to {t}", "+" + v, f"{edge['B'][f'r_{t}']:+.3f}".replace("0.", "."))
row("B edge, Voynich", "+.250", f"{new['voynich']['B']['gates']['edge']:+.3f}".replace("0.", "."))
row("B edge, no y entry", "+.125", f"{edge['B']['noy']:+.3f}".replace("0.", "."))
row("A edge, no y entry", "+.071", f"{edge['A']['noy']:+.3f}".replace("0.", "."))
row("no y entry as share of r2, B", "53%", f"{edge['B']['noy'] / edge['B']['r_beta1']:.0%}")
r2g = [runs[f"r_gamma2_B_seed{s}"] for s in A.SEEDS]
row("median traits missed, r to gamma2 B", "1", f"{statistics.median(len(x['misses']) for x in r2g):g}")
row("r to gamma2 B seed 860 misses", "wordmi, near, types", ", ".join(runs["r_gamma2_B_seed860"]["misses"]))
row("control: T535 B seed 610 lines, layout byte-identical", "True, True", ", ".join(map(str, new["control"]["reproduced"])))
texts = [x["recovered"] for x in runs.values()]
row("arm texts read", "70", str(len(texts)))
row("lowest reader", "99.10%", f"{min(texts):.2%}")

head("Reading and controls (t576.md, controls.md, not already above)")
row("control reader", "99.30%", f"{new['control']['reader']:.2%}")
row("rho A, q share", "-0.75", f"{new['rho_q']['A']:+.2f}")
row("rho A, tied", "+0.23", f"{new['rho_conc_tied']['A']:+.2f}")
row("T571 y arms rho B, A", "+0.14, +0.14", f"{new['t571_y']['rho_conc']['B']:+.2f}, {new['t571_y']['rho_conc']['A']:+.2f}")
row("no y entry as share of r2, B, A", "53.1%, 56.6%", ", ".join(f"{edge[L]['noy'] / edge[L]['r_beta1']:.1%}" for L in "BA"))
low3 = sorted(T, key=lambda t: new["concentration"][t])[:3]
row("three least concentrated all above gamma1 on B edge", "alpha, beta1, beta3; True",
    f"{', '.join(sorted(low3))}; {all(edge['B'][f'r_{t}'] > edge['B']['r_gamma1'] for t in low3)}")
row("no y entry vs T571 y to beta1, B edge", "+0.125 vs +0.124", f"{edge['B']['noy']:+.3f} vs {new['t571_y']['edge']['B']['beta1']:+.3f}")

P("", f"Mismatches: {len(bad)}" + (": " + "; ".join(bad) if bad else "."))
(REP.parent.parent / "compare.md").write_text("\n".join(out) + "\n")
print("\n".join(out))
