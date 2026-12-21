"""T442f: T439e (on held-out B paragraphs, do last lines gather near half a line?) replicated on a third transcription.

Same statistic, null, bar and controls as T439e (scripts/t439e_half_line_holdout.py), by import. Held-out paragraphs:
P0 lines from a start mark to an end mark on one page, 3+ lines, layout B, no drawing gap, at least one line not
clean in this transcription. fill = last line's width / mean width of the other lines (every token as transcribed,
in EVA characters after t442b's table; unreadable units count one character each). H = share of last lines with fill
in [.4, .7) minus the own-word pour's share on the same paragraphs; pour = T434l's own-word greedy pour, five seeds
pooled; 95% CI from 1,000 page bootstraps.
Bar (T439e's, applied to the one new transcription as a replication; T439e's control-failed verdict stands):
supported if H CI lower > H_plan; refuted if H CI upper < H_plan; otherwise undecided.
Controls (T439e's, on this transcription's held-out paragraphs): plan plant H CI must exclude 0; a second pour (five
other seeds) scored against the first must have an H CI that includes 0.
Fixed before scoring: GC and FG have no gap marks, so a line counts as having a drawing gap when ZL or IT2a gives it
one. Units are not new: every B paragraph of this kind was already scored in ZL, by T439b (clean in ZL) or by T439e
(not clean in ZL). The overlap with those sets is reported. A replication here tests whether the hump survives another
transcriber's readings and widths, not whether it holds on unseen paragraphs.
Usage: t442f_t439e.py REPO BIBLES WORK DL OUT_DIR controls|score NAME
"""
import random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434i_page_end as I  # noqa: E402
import t439b_paragraph_end_mass as P  # noqa: E402
import t439e_half_line_holdout as E  # noqa: E402
import t442_load as G  # noqa: E402


def keys(L, clean):
    """(page, first line, last line) of the B paragraphs as T439b (clean=True) or T439e (clean=False) select them."""
    out = set()
    for pg, ps in I.paragraphs(L).items():
        for p in ps:
            if len(p) < 3 or not (L[p[0]]["pstart"] and L[p[-1]]["pend"]) or L[p[0]]["lang"] != "B": continue
            if any(L[i]["gap"] for i in p): continue
            if all(L[i]["clean"] for i in p) == clean: out.add((pg, L[p[0]]["num"], L[p[-1]]["num"]))
    return out


if __name__ == "__main__":
    repo, dl, outd, phase, name = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6], sys.argv[7]
    outd.mkdir(parents=True, exist_ok=True)
    T.FILES[name] = G.eva_path(repo, dl, name, False); L = T.vlines(repo, name); gaps = G.gap_loci(dl)
    for l in L:
        if (l["page"], l["num"]) in gaps: l["gap"] = True
    rnd = random.Random(E.SEED); mv = statistics.mean(len(w) for l in L for w in l["words"])
    ps = E.held_out(L); own = [w for l in L if l["clean"] and l["ltype"] == "P0" for w in l["words"]]; random.Random(E.SEED).shuffle(own)
    po = E.pours(ps, own, mv, E.SEED); dp = E.by_page(po)
    held = keys(L, False); ref = {v: (keys(T.vlines(repo, v), True), keys(T.vlines(repo, v), False)) for v in ("ZL", "IT2a")}
    md = [f"## T442f: T439e replicated on {name}\n",
          "H = share of last lines with fill in [.4, .7) minus the own-word pour's share on the same paragraphs; held-out = B paragraphs with "
          f"an uncertain reading in {name}. 95% CIs from 1,000 page bootstraps.\n",
          f"### {name}: {len(ps)} held-out paragraphs on {len({pg for pg, _ in ps})} pages\n",
          "Overlap with paragraphs already scored (same page, first and last line): " +
          "; ".join(f"{v} T439b set {len(held & ref[v][0])}, {v} T439e set {len(held & ref[v][1])}" for v in ("ZL", "IT2a")) +
          f"; in neither ZL set {len(held - ref['ZL'][0] - ref['ZL'][1])}.\n",
          "| Text | Paragraphs | Share in [.4, .7) | Pour share | H (95% CI) |", "|---|---:|---:|---:|---|"]
    pl = E.hstat(E.by_page(P.plant(po, own, "plan", random.Random(E.SEED + 4))), dp, rnd)
    nu = E.hstat(E.by_page(E.pours(ps, own, mv, E.SEED + 1000)), dp, rnd)
    for label, r in (("plan plant", pl), ("second pour (null)", nu)):
        md.append(f"| {label} | {r['n']} | {r['v']:.3f} | {r['p']:.3f} | {E.fmt(r)} |")
    ok = pl["lo"] > 0 and nu["lo"] <= 0 <= nu["hi"]
    md.append(f"\nControls ({name}): {'pass' if ok else 'FAIL'}. Bar H_plan {pl['H']:+.3f}.\n")
    if phase == "controls":
        (outd / f"t442f_{name}_controls.md").write_text("\n".join(md)); print("\n".join(md)); sys.exit()
    v = "control-failed"
    if ok:
        r = E.hstat(E.by_page(ps), dp, rnd); f9 = E.hstat(E.by_page(ps), dp, rnd, .9, 99)
        md += [f"| Voynich {name}, held out | {r['n']} | {r['v']:.3f} | {r['p']:.3f} | {E.fmt(r)} |", "",
               f"Descriptive: full last lines (fill >= .9) {f9['v']:.3f} vs pour {f9['p']:.3f}, difference {E.fmt(f9)}.", ""]
        v = ("supported: last lines gather near half a line" if r["lo"] > pl["H"] else
             "refuted: no hump beyond a plain plan" if r["hi"] < pl["H"] else "undecided")
    md.append(f"- Replication on {name} by T439e's bar: **{v}**\n")
    (outd / f"t442f_{name}.md").write_text("\n".join(md)); print("\n".join(md))
