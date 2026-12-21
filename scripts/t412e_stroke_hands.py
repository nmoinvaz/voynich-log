"""T412e: are the free stroke counts (T412b: e-run and i-run length, nearly free of the word) a scribe's habit, or a drift with the
section within one scribe?
Scribe's process tested: (hand habit) each of Davis's scribes counts e strokes and i minims his own way, so the same frame gets
longer runs on one hand's pages; (section drift) one scribe's count shifts with the section he is writing (or with time); (neither).
Tokens: T412b run units in Currier B, marked long if the run has 2+ strokes; frame = the word with the run masked. Statistic and
null from t383_hands2 (residual of each token from its frame's long rate, summed per label; null shuffles labels among pages,
2000x; only frames with both short and long runs). Labels: hands 2, 3, 5 on all B pages and on herbal B pages; within hand 2,
book-order halves (drift) and section ($I) as labels.
Controls (per glyph and transcription): marks shuffled within frame across labelled pages must give |z| < 3 (negative); the same
shuffled marks with +15% long runs planted on hand 3 pages must give z >= 5 (positive).
Rule, fixed before running, per glyph and transcription: "hand habit" if z(hands, all B) >= 5, z(hands, herbal B) >= 3 and
z(hand 2 halves) < 5; else "section drift" if z(hand 2 sections) >= 5; else "none" if z(hands, all B) < 3 and z(hand 2 sections)
< 3; else undecided. Verdict per glyph: the same reading in ZL and IT2a, else undecided. Control-failed: the Voynich is not scored.
Currier A (hands 1 and 4, if present) is descriptive.
Usage: t412e_stroke_hands.py REPO BIBLES WORK DL OUT.md"""
import collections, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import mx  # noqa: E402,F401
from t328_gap_junction import lines  # noqa: E402
from t383_hands import folio_key, halves, headers  # noqa: E402
from t383_hands2 import shuffle_within_frame, test  # noqa: E402
from t412b_run_lengths import FILES, runs  # noqa: E402

NPERM, SEED = 2000, 4125


def marks(L, g):
    return [(t[1], int(t[2] >= 2), t[0]) for t in runs(L, g)]


def fmt(v):
    return f"{v['z']:.1f} | {v['pages']} | {v['slots']} | " + " ".join(f"{h}:{x:.2f}" for h, x in v["oe"].items())


if __name__ == "__main__":
    repo, outp = Path(sys.argv[1]).resolve(), Path(sys.argv[5]); r = random.Random(SEED)
    md = ["## T412e: are the free stroke counts a scribe's habit?\n",
          f"Long run = 2+ strokes. Statistic: t383_hands2 residual sums per label; null: {NPERM} shuffles of page labels. O/E: long runs over the frame-rate expectation.\n",
          "| Text | Glyph | Labels | z | Pages | Tokens | O/E per label |", "|---|---|---|---:|---:|---:|---|"]
    res, ok = {}, True
    for k, f in FILES.items():
        H = headers(repo / f); L = lines(repo / f); B = [l for l in L if l[0] == "B"]; A = [l for l in L if l[0] == "A"]
        hand = {pg: H[pg].get("H") for pg in {l[1] for l in B} if H.get(pg, {}).get("H") in ("2", "3", "5")}
        herb = {pg: h for pg, h in hand.items() if H[pg].get("I") == "H"}
        h2 = [pg for pg, h in hand.items() if h == "2"]; drift = halves(h2, folio_key)
        sec2 = {pg: H[pg].get("I") for pg in h2}; seccount = collections.Counter(sec2.values()); sec2 = {p: s for p, s in sec2.items() if seccount[s] >= 5}
        handA = {pg: H[pg].get("H") for pg in {l[1] for l in A} if H.get(pg, {}).get("H") in ("1", "4")}
        if k == "ZL": md.insert(2, f"Pages: hands 2/3/5 on B {collections.Counter(hand.values())}; hand 2 sections used {collections.Counter(sec2.values())}; A hands {collections.Counter(handA.values())}.\n")
        for g in "ei":
            T = marks(B, g); N = shuffle_within_frame(T, hand, r); P = [(fr, 1 if (m == 0 and hand.get(pg) == "3" and r.random() < .15) else m, pg) for fr, m, pg in N]
            neg, pos = test(N, hand, r, NPERM), test(P, hand, r, NPERM); c_ok = abs(neg["z"]) < 3 and pos["z"] >= 5; ok &= c_ok
            md.append(f"| {k} control: marks shuffled within frame | {g} | hands | {fmt(neg)} |")
            md.append(f"| {k} control: shuffled, +15% long on hand 3 | {g} | hands | {fmt(pos)} |")
            z = {}
            for nm, lab in (("hands, all B", hand), ("hands, herbal B", herb), ("hand 2 book-order halves", drift), ("hand 2 sections", sec2)):
                v = test(T, lab, r, NPERM); z[nm] = v["z"]; md.append(f"| {k} B | {g} | {nm} | {fmt(v)} |")
            if len(set(handA.values())) == 2:
                v = test(marks(A, g), handA, r, NPERM); md.append(f"| {k} A (descriptive) | {g} | hands 1 and 4 | {fmt(v)} |")
            res[(k, g)] = ("hand habit" if z["hands, all B"] >= 5 and z["hands, herbal B"] >= 3 and z["hand 2 book-order halves"] < 5 else
                           "section drift" if z["hand 2 sections"] >= 5 else
                           "none" if z["hands, all B"] < 3 and z["hand 2 sections"] < 3 else "undecided")
            print(k, g, file=sys.stderr, flush=True)
    md.append(f"\nControls: {'pass' if ok else 'FAIL'}.\n")
    out = [f"{g}: {res[('ZL', g)] if res[('ZL', g)] == res[('IT', g)] else 'undecided'} (ZL {res[('ZL', g)]}, IT2a {res[('IT', g)]})" for g in "ei"]
    md.append(f"Verdict: {'control-failed' if not ok else '; '.join(out)}.")
    outp.parent.mkdir(parents=True, exist_ok=True); outp.write_text("\n".join(md) + "\n"); print("\n".join(md))
