"""T515: scan of deck exponent and run-together rate for the split share. Plan: results/t515/plan.md.
Usage: t515_split_scan.py REPO BIBLES WORK DL OUTDIR controls|A|B0|B1|B2|report"""
import collections, json, multiprocessing, statistics, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import gates, vx  # noqa: E402
import t504_deck_fusion as R  # noqa: E402
from t252_joins import joins  # noqa: E402

F, U, N, SC = R.F, R.U, R.N, R.SC
S_GRID = [i / 8 for i in range(17)]
FS = [round(.03 * i, 2) for i in range(9)]
SEEDS = (520, 521)
PARTS = {"A": ("A", S_GRID), "B0": ("B", S_GRID[::3]), "B1": ("B", S_GRID[1::3]), "B2": ("B", S_GRID[2::3])}
KEYS = ("split", "single", "h2c", "h2g", "edge", "read")


class Word(tuple):
    """A written word; adding to it marks it as run together."""
    def __add__(self, other): return Fused(tuple(self) + tuple(other))


class Fused(Word): pass


def marked(L, s, f, seed):
    plain = N.glyphs
    N.glyphs = lambda w: Word(plain(w))
    try: return R.text(L, s, f, seed)[0]
    finally: N.glyphs = plain


def origin(T):
    """One-off words and how many split, by whether the scribe ran two words together."""
    toks = [w for ln in N.flat(T) for w in ln]
    ws = SC.words(T); c = collections.Counter(ws); common = {w for w, n in c.items() if n >= 5}
    assert len(ws) == len(toks)
    out = {k: 0 for k in ("fused", "fused_split", "table", "table_split", "tokens_fused")}
    for w, t in zip(ws, toks):
        fused = isinstance(t, Fused); out["tokens_fused"] += fused
        if c[w] != 1: continue
        k = "fused" if fused else "table"; out[k] += 1
        out[k + "_split"] += any(w[:i] in common and w[i:] in common for i in range(1, len(w)))
    n, share, _ = joins(ws)
    assert n == out["fused"] + out["table"] and abs(share - (out["fused_split"] + out["table_split"]) / n) < 1e-12
    return out


def cell(job):
    L, s, f, seed = job
    T = marked(L, s, f, seed); g = N.gate(T); o = origin(T)
    split = (o["fused_split"] + o["table_split"]) / (o["fused"] + o["table"])
    return job, {**g, **o, "split": split, "read": R.recovery(L, s, f, seed)}


def saved(L, q, s, f, seed): F.Q[L] = q; return F.dump(R.text(L, s, f, seed)[0])


def controls(OUT):
    RES = OUT.parent
    md = ["## T515 controls", "", "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (the first 60,000 words, Genesis on).", "",
          "| Control | Result | Pass |", "|---|---|---|"]
    checks = []
    def add(name, got, ok): checks.append(ok); md.append(f"| {name} | {got} | {'yes' if ok else 'no'} |"); print(md[-1], flush=True)
    for L, q, s, f, seed, path in (("A", .5, .625, .12, 470, "t504/r2_q050_m025_fixed_s0625_f012_A_seed470"),
                                   ("A", .5, .125, .09, 490, "t511/r2_q050_m025_fixed_s0125_f009_A_seed490"),
                                   ("B", .7, 2, .06, 480, "t509/r2_q070_m025_fixed_s200_f006_B_seed480")):
        same = saved(L, q, s, f, seed) == (RES / f"{path}.lines.jsonl").read_text()
        add(f"Saved text `{path}` reproduced", "byte-identical" if same else "differs", same)
    share = lambda T: joins(SC.words(T))[1]
    for L, want in (("A", .332), ("B", .412)):
        v = share(U.V[L]); add(f"Split share of Voynich {L}", f"{v:.1%}", abs(v - want) < .0005)
    v = share(R.text("B", 2, .06, 480)[0])
    add("Split share of T509 B seed 480, a cipher text", f"{v:.1%}", v >= .75 * share(U.V["A"]))
    v = R.recovery("A", .125, .09, 490); add("Reader on T511 A seed 490", f"{v:.2%}", v >= .99)
    for L, s, f, seed in (("A", .125, .09, 490), ("B", 2, .24, 520)):
        same = F.dump(marked(L, s, f, seed)) == F.dump(R.text(L, s, f, seed)[0])
        add(f"Marked text {L}, s {s}, f {f} identical to unmarked", same, same)
    md += ["", f"Controls pass: {all(checks)}"]
    (OUT / "controls.md").write_text("\n".join(md) + "\n")
    if not all(checks): sys.exit("control-failed: scan not run")


def scan(OUT, part):
    assert "Controls pass: True" in (OUT / "controls.md").read_text()
    L, ss = PARTS[part]
    jobs = [(L, s, f, seed) for s in ss for f in FS for seed in SEEDS]
    pool = multiprocessing.get_context("fork").Pool(2)
    rows = {}
    for n, (job, r) in enumerate(pool.imap(cell, jobs, 1), 1):
        rows["|".join(map(str, job))] = r
        if n % 34 == 0 or n == len(jobs): print(part, n, "/", len(jobs), flush=True)
    (OUT / f"part_{part}.json").write_text(json.dumps(rows, indent=0) + "\n")


def report(OUT):
    rows = {}
    for p in PARTS: rows.update(json.loads((OUT / f"part_{p}.json").read_text()))
    V = {}
    for L in "AB":
        lines = N.flat(U.V[L]); ch = N.chars(lines)
        V[L] = {"split": joins(SC.words(U.V[L]))[1], "single": gates.singleton_share(lines), "edge": gates.edge_excess(lines),
                "h2c": gates.h2(ch), "h2g": gates.h2(lines)}
    C = {}
    for L in "AB":
        for s in S_GRID:
            for f in FS:
                a, b = (rows[f"{L}|{s}|{f}|{i}"] for i in SEEDS)
                c = {k: (a[k] + b[k]) / 2 for k in a if k != "tokens"}
                c["read"] = min(a["read"], b["read"]); c["seeds"] = [a["split"], b["split"]]
                C[L, s, f] = c
    line = .75 * V["A"]["split"]
    readable = {L: [k for k, c in C.items() if k[0] == L and c["read"] >= .99] for L in "AB"}
    order = lambda k: (-C[k]["split"], k[2], k[1])
    reach = sorted([k for k in readable["A"] if C[k]["split"] >= line], key=order)
    verdict = "untestable" if not readable["A"] else "undecided" if reach else "refuted"

    def gate_text(k):
        c, t = C[k], V[k[0]]
        rel = lambda m: (c[m] - t[m]) / t[m]
        h2 = all(abs(c[m] - t[m]) <= .15 for m in ("h2c", "h2g"))
        return (f"{c['split']:.1%} | {c['seeds'][0]:.1%}, {c['seeds'][1]:.1%} | {c['read']:.2%} | {c['single']:.1%} "
                f"({'10%' if abs(rel('single')) <= .10 else '25%' if abs(rel('single')) <= .25 else 'no'}) | "
                f"{c['h2c']:.3f} / {c['h2g']:.3f} ({'yes' if h2 else 'no'}) | {c['edge']:+.3f} ({'yes' if abs(rel('edge')) <= .25 else 'no'})")

    head = ["| s | f | Split share | Per seed | Reader, lower seed | Singletons (within) | h2 chars / glyphs (within .15) | Edge excess (within 25%) |",
            "|---:|---:|---:|---|---:|---:|---:|---:|"]
    vrow = lambda L: (f"| Voynich {L} | | {V[L]['split']:.1%} | | | {V[L]['single']:.1%} | {V[L]['h2c']:.3f} / {V[L]['h2g']:.3f} "
                      f"| {V[L]['edge']:+.3f} |")
    table = lambda L, keys: head + [vrow(L)] + [f"| {k[1]} | {k[2]:.2f} | {gate_text(k)} |" for k in keys]

    def matrix(L, key, fmt):
        out = ["| s \\ f | " + " | ".join(f"{f:.2f}" for f in FS) + " |", "|---:|" + "---:|" * len(FS)]
        for s in S_GRID:
            out.append(f"| {s} | " + " | ".join(fmt(C[L, s, f][key]) + ("" if C[L, s, f]["read"] >= .99 else " x") for f in FS) + " |")
        return out

    best = sorted(readable["A"], key=order)[0]
    top = sorted([k for k in C if k[0] == "A"], key=order)[0]
    md = ["## T515: split share over deck exponent s and run-together rate f", "",
          "Plaintext: Latin Bible, the first 56,000 letters of `vx.bible` (the first 60,000 words, Genesis on). r2, m .25, fixed card "
          "order. Seeds 520 and 521; each cell is the mean of the two, the reader the lower of the two. `x` = reader under 99%.", ""]
    md += [f"Readable cells: A {len(readable['A'])} of 153, B {len(readable['B'])} of 153.", "",
           f"### Readable A cells at {line:.1%} or more: {len(reach)}", ""]
    md += table("A", reach) if reach else ["None."]
    md += ["", "### Ten highest readable A cells", ""] + table("A", sorted(readable["A"], key=order)[:10])
    md += ["", f"Highest A cell regardless of the reader: s {top[1]}, f {top[2]:.2f}, {C[top]['split']:.1%}, reader {C[top]['read']:.2%}.",
           f"Highest single seed among readable A cells: {max(max(C[k]['seeds']) for k in readable['A']):.1%}."]
    pct = lambda v: f"{v:.1%}"
    for key, label, fmt in (("split", "split share", pct), ("single", "singletons", pct), ("h2c", "h2, characters", "{:.3f}".format),
                            ("h2g", "h2, glyphs", "{:.3f}".format), ("edge", "edge MI excess", "{:+.3f}".format),
                            ("read", "reader, lower seed", "{:.2%}".format)):
        md += ["", f"### A, {label}", ""] + matrix("A", key, fmt)
    md += ["", "### B at q .70, description only", "", f"Voynich B split share {V['B']['split']:.1%}. Ten highest readable cells:", ""]
    md += table("B", sorted(readable["B"], key=order)[:10])
    md += ["", "### B, split share", ""] + matrix("B", "split", pct)
    md += ["", "### B, reader, lower seed", ""] + matrix("B", "read", "{:.2%}".format)

    # exploratory
    md += ["", "## Exploratory: where the one-off words come from", "",
           "Counts are means of the two seeds. Run together = the scribe wrote two table words as one.", "",
           "| Layout | s | f | Tokens run together | One-off words | Run together | Share of one-offs | Split, run together | "
           "One table word | Split, one table word |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    picks = []
    for L in "AB":
        b = sorted(readable[L], key=order)[0]
        picks += [(L, b[1], f) for f in FS] + [(L, .125, .09)]
    for k in dict.fromkeys(picks):
        c = C[k]; n = c["fused"] + c["table"]
        tok = rows[f"{k[0]}|{k[1]}|{k[2]}|520"]["tokens"]
        md.append(f"| {k[0]} | {k[1]} | {k[2]:.2f} | {c['tokens_fused'] / tok:.1%} | {n:,.0f} | {c['fused']:,.0f} | {c['fused'] / n:.1%} | "
                  f"{c['fused_split'] / c['fused'] if c['fused'] else 0:.1%} | {c['table']:,.0f} | {c['table_split'] / c['table']:.1%} |")
    md += ["", "## Verdict", "",
           f"- Line: {line:.1%} (75% of Voynich A's {V['A']['split']:.1%}).",
           f"- Highest readable A cell: s {best[1]}, f {best[2]:.2f}, {C[best]['split']:.1%}"
           f"{', on the grid edge' if best[1] in (0, 2) or best[2] == .24 else ''}.",
           f"- Readable A cells at the line or above: {len(reach)}.", f"- Verdict: {verdict}"]
    (OUT / "t515.md").write_text("\n".join(md) + "\n")

    for seed in SEEDS:
        T = R.text("A", best[1], best[2], seed)[0]
        stem = f"r2_q050_m025_fixed_s{round(best[1] * 1000):04d}_f{round(best[2] * 100):03d}_A_seed{seed}"
        (OUT / f"{stem}.lines.jsonl").write_text(F.dump(T))
        (OUT / f"{stem}.layout.json").write_text(json.dumps([[[len(ln) for ln in p] for p in pg] for pg in T], separators=(",", ":")) + "\n")
    (OUT / "t515.json").write_text(json.dumps({"voynich": V, "line": line, "best": best[1:], "reach": [k[1:] for k in reach],
                                              "verdict": verdict, "cells": {f"{L}|{s}|{f}": c for (L, s, f), c in C.items()},
                                              "seeds": rows}, indent=0) + "\n")
    for p in PARTS: (OUT / f"part_{p}.json").rename(Path.home() / ".Trash" / f"t515_part_{p}.json")
    print("\n".join(md[:40])); print("\n".join(md[-60:]))


if __name__ == "__main__":
    R.setup()
    OUT = U.OUT; what = sys.argv[6]
    if what == "controls": controls(OUT)
    elif what == "report": report(OUT)
    else: scan(OUT, what)
