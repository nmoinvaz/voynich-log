"""T442g (exploratory, chosen after seeing t442d): is GC's weaker T439a share a matter of word spacing?

GC's S is .524 (p .050) where ZL and IT2a on the same gap-free lines give .609 / .588. GC splits more words (26,208
pairs vs 24,974), and T439a's word types (the rest R) are defined by the spacing. Split the gap-free lines into those
where GC and ZL have the same token count (spacing mostly the same) and the rest, and score T439a's statistic on GC and
ZL for each part. No bar; descriptive.
Usage: t442g_t439a_spacing.py REPO BIBLES WORK DL OUT_DIR
"""
import os, random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t439a_entry_given_rest as A  # noqa: E402
import t442_ivtff as V  # noqa: E402
import t442_load as G  # noqa: E402
import t442c_t430 as C  # noqa: E402


def subset(path, keep, out):
    lines = []
    for raw in Path(path).read_text(encoding="utf-8").splitlines():
        m = V.LOCUS.match(raw)
        if m and m[4].startswith("P") and (m[1], int(m[2])) not in keep: continue
        lines.append(raw)
    part = Path(out).with_suffix(f".{os.getpid()}.part"); part.write_text("\n".join(lines) + "\n", encoding="utf-8"); os.replace(part, out)
    return str(out)


if __name__ == "__main__":
    repo, dl, outd = Path(sys.argv[1]).resolve(), Path(sys.argv[4]).resolve(), Path(sys.argv[5]); rnd = random.Random(A.SEED)
    gc = G.eva_path(repo, dl, "GC", True); zl = C.nogap_ref(dl, "ZL3b-n.txt")
    g = {(l["page"], l["num"]): len(l["toks"]) for l in V.read(gc)[1] if l["ltype"].startswith("P")}
    z = {(l["page"], l["num"]): len(l["toks"]) for l in V.read(zl)[1] if l["ltype"].startswith("P")}
    same = {k for k in g if z.get(k) == g[k]}; diff = {k for k in g if k in z and z[k] != g[k]}
    md = ["## T442g (exploratory): T439a's share on lines where GC and ZL space alike\n",
          f"Gap-free paragraph lines: {len(same):,} with the same token count in GC and ZL, {len(diff):,} with different counts.\n"] + A.HDR
    for label, keep in (("same count", same), ("different count", diff)):
        for name, path in (("GC", gc), ("ZL", zl)):
            P = A.vpairs(repo, subset(path, keep, dl / "ivtff_eva" / f"{name}-{label.replace(' ', '')}.txt"))
            md.append(A.row(f"{name}, {label}", A.score(P, rnd))); print(md[-1], file=sys.stderr, flush=True)
    (outd / "t442g_t439a_spacing.md").write_text("\n".join(md) + "\n"); print("\n".join(md))
