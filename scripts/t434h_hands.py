"""T434h (exploratory, no rule): T434b, T434c and T434e split by scribal hand and by the kind of drawing that splits lines.

The traits were scored by layout (A, B). Layout is tied to hand (ZL $H: hand 1 writes A; hands 2 and 3 write B) and the
drawings that split lines differ by section: plant stems in the herbal, tubes and figures in quire M (the balneological
quire, hand 2). Asked here, after the scoring: is the line-end fit (T434b) a habit of one hand or shared by hands 2 and 3
in the same layout; and is T434e's A/B difference a hand difference or a drawing difference (hand 2 inside and outside
quire M)? Subsets reuse each test's own statistic; T434c uses the pooled scores, T434e scores fitted on the subset as in
its layout rows. Small subsets are reported with their CIs and read only where the CIs separate.

Usage: t434h_hands.py REPO BIBLES WORK DL OUT_DIR
"""
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t434_load as T  # noqa: E402
import t434a_lookahead as A  # noqa: E402
import t434b_last_word_fill as B  # noqa: E402
import t434c_restart_after_stem as C  # noqa: E402
import t434e_stem_asymmetry as E  # noqa: E402

SUBS = (("hand 1 (A)", lambda l: l["hand"] == "1"), ("hand 2 (B)", lambda l: l["hand"] == "2"),
        ("hand 2, quire M", lambda l: l["hand"] == "2" and l["quire"] == "M"), ("hand 2, other quires", lambda l: l["hand"] == "2" and l["quire"] != "M"),
        ("hand 3 (B)", lambda l: l["hand"] == "3"))

if __name__ == "__main__":
    repo, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[5])
    md = ["## T434h (exploratory): T434b, T434c and T434e by hand and drawing type\n"]
    for v in ("ZL", "IT2a"):
        L = T.vlines(repo, v); pages = [l["page"] for l in L]; words = [l["words"] for l in L]; tg = B.targets(L)
        md += [f"### {v}\n", "| Subset | T434b lines | F (95% CI) | T434c PG | R (95% CI) | T434e PG / PRE | R_start | R_end | Delta (95% CI) |",
               "|---|---:|---|---:|---|---|---:|---:|---|"]
        ctoks = C.tokens(L); cfold = C.folds(ctoks); s_v = C.scores(ctoks, cfold)
        for nm, fl in SUBS:
            rnd = random.Random(4348)
            sub = [(i, nb) for i, nb in tg if fl(L[i])]; fb = B.fstat(B.rows(words, pages, sub), rnd)
            pg_sel = {l["page"] for l in L if fl(l)}
            ix = [i for i, t in enumerate(ctoks) if t[0] in pg_sel]
            rc = C.rstat([ctoks[i] for i in ix], [s_v[i] for i in ix], rnd)
            etoks = E.tokens([l for l in L if fl(l)]); efold = C.folds(etoks)
            try:
                re_ = E.boot(etoks, efold, rnd)
                ecol = (f"{re_['npg']} / {re_['npre']} | {re_['Rs']:+.3f} | {re_['Re']:+.3f} ({re_['Relo']:+.3f} to {re_['Rehi']:+.3f}) | "
                        f"{re_['D']:+.3f} ({re_['Dlo']:+.3f} to {re_['Dhi']:+.3f})")
            except Exception as ex:  # too few post-stem tokens for the cross-fitted tables
                ecol = f"too few ({type(ex).__name__}) | | |"
            md.append(f"| {nm} | {fb['n']} | {B.fmt(fb)} | {rc['npg']} | {C.fmt(rc)} | {ecol} |")
        md.append("")
    (outd / "t434h.md").write_text("\n".join(md)); print("\n".join(md))
