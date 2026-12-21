"""T419e: are the free stroke counts a scribe's habit? T412e's hand test with a plant calibrated until it can be found.
Scribe's process tested: as T412e. Each of Davis's B scribes (hands 2, 3, 5) counts e strokes and i minims his own way, so the
same frame gets longer (or shorter) runs on one hand's pages. T412e's i-run control failed: a +15% plant reached z 4.4 / 2.7,
bar 5, because most i-runs are already long. Here the plant strength is raised in steps until the test finds it, in both
directions, and the Voynich result is read as a bound at that strength.
Tokens, statistic and null: T412e (t412e.marks: run long if 2+ strokes; t383_hands2.test: residual from the frame's long rate summed
per hand; null shuffles hand labels among pages; only frames with both short and long runs). Label sets: hands 2, 3, 5 on all B
pages, and on herbal B pages only.
Plants, on marks first shuffled within frame across the labelled pages (t383_hands2.shuffle_within_frame), on hand 3's pages:
"up" turns a short run long with probability s, "down" turns a long run short with probability s; s in .15, .20, .30, .40, .60;
20 draws each, 500 label shuffles per draw. The planted hand 3 O/E (long runs over the frame expectation) is reported so the bound
reads in the same units as the Voynich O/E. Negative: the shuffled marks alone, 20 draws.
Detection strength s*(direction) = the smallest s whose plant reaches z >= 5 in >= 80% of draws. Controls pass for a glyph, label
set and transcription if the negatives stay below z 3 in >= 90% of draws and s* exists in both directions.
Rule, fixed before running, per glyph and label set: "hand habit" if z >= 5; "no hand habit as large as the bound" if z < 3 (the
bound: hand 3 O/E outside the planted O/E range at s*, up and down); else undecided. Verdict: the same reading in ZL and IT2a.
T412e's own Voynich z values (i: -0.8 / -0.9 on all B) are already known, so the new information is the bound, not the reading.
Usage: t419e_stroke_hands_power.py REPO BIBLES WORK DL OUT.md"""
import random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t328_gap_junction import lines  # noqa: E402
from t383_hands import headers  # noqa: E402
from t383_hands2 import shuffle_within_frame, test  # noqa: E402
from t412b_run_lengths import FILES  # noqa: E402
from t412e_stroke_hands import marks  # noqa: E402

SEED, NDRAW, NP, NPERM = 4195, 20, 500, 2000
STEPS = (.15, .20, .30, .40, .60)


def plant(N, lab, s, up, r):
    out = []
    for f, m, pg in N:
        if lab.get(pg) == "3" and r.random() < s and m == (0 if up else 1): m = 1 - m
        out.append((f, m, pg))
    return out


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    md = ["## T419e: stroke counts as a hand's habit, with a plant strong enough to be found\n",
          f"Statistic and null as T412e (t383_hands2). Plant on hand 3 pages of within-frame-shuffled marks; share of {NDRAW} draws reaching z >= 5 ({NP} label shuffles each), with the mean planted hand 3 O/E.\n",
          "### Controls\n", "| Transcription | Glyph | Labels | Negative: share z < 3 | " + " | ".join(f"up {s:.2f}" for s in STEPS) + " | " + " | ".join(f"down {s:.2f}" for s in STEPS) + " | s* up / down | Pass |",
          "|---|---|---|---:|" + "---|" * (2 * len(STEPS)) + "---|---|"]
    rows, res, ok_all = [], {}, {}
    for k, f in FILES.items():
        H = headers(repo / f); B = [l for l in lines(repo / f) if l[0] == "B"]
        hand = {pg: H[pg].get("H") for pg in {l[1] for l in B} if H.get(pg, {}).get("H") in ("2", "3", "5")}
        herb = {pg: h for pg, h in hand.items() if H[pg].get("I") == "H"}
        for g in "ei":
            T = marks(B, g)
            for nm, lab in (("hands, all B", hand), ("hands, herbal B", herb)):
                neg = [test(shuffle_within_frame(T, lab, r), lab, r, NP)["z"] for _ in range(NDRAW)]
                cells, sstar, oe_at = [], {}, {}
                for up in (True, False):
                    for s in STEPS:
                        zs, oes = [], []
                        for _ in range(NDRAW):
                            v = test(plant(shuffle_within_frame(T, lab, r), lab, s, up, r), lab, r, NP); zs.append(v["z"]); oes.append(v["oe"].get("3", float("nan")))
                        rate = sum(z >= 5 for z in zs) / NDRAW; d = "up" if up else "down"
                        cells.append(f"{rate:.2f} (O/E {statistics.mean(oes):.2f})")
                        if rate >= .8 and d not in sstar: sstar[d] = s; oe_at[d] = statistics.mean(oes)
                nok = sum(z < 3 for z in neg) / NDRAW >= .9; ok = nok and len(sstar) == 2; ok_all[(k, g, nm)] = ok
                md.append(f"| {k} | {g} | {nm} | {sum(z < 3 for z in neg) / NDRAW:.2f} | " + " | ".join(cells) +
                          f" | {sstar.get('up', '-')} / {sstar.get('down', '-')} | {'pass' if ok else 'FAIL'} |")
                v = test(T, lab, r, NPERM)
                bound = f"hand 3 O/E {oe_at.get('down', float('nan')):.2f} to {oe_at.get('up', float('nan')):.2f}" if ok else "-"
                rd = "hand habit" if v["z"] >= 5 else "no hand habit as large as the bound" if v["z"] < 3 else "undecided"
                res[(k, g, nm)] = rd
                rows.append(f"| {k} | {g} | {nm} | {v['z']:.1f} | {v['pages']} | {v['slots']} | " + " ".join(f"{h}:{x:.2f}" for h, x in v["oe"].items()) + f" | {bound} | {rd} |")
                print(k, g, nm, file=sys.stderr, flush=True)
    md += ["", "### Voynich", "", "| Transcription | Glyph | Labels | z | Pages | Tokens | O/E per hand | Bound (planted O/E found at s*) | Reading |", "|---|---|---|---:|---:|---:|---|---|---|"] + rows
    out = []
    for g in "ei":
        for nm in ("hands, all B", "hands, herbal B"):
            if not (ok_all[("ZL", g, nm)] and ok_all[("IT", g, nm)]): out.append(f"{g} {nm}: control-failed"); continue
            a, b = res[("ZL", g, nm)], res[("IT", g, nm)]; out.append(f"{g} {nm}: " + (a if a == b else f"undecided (ZL {a}, IT2a {b})"))
    md.append("\nVerdict: " + "; ".join(out) + ".")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
