"""T442d: T439a (with the rest of the next word fixed, does the end glyph still pick the first stroke's class?)
replicated on a third transcription.

Same statistic, null, bar and controls as T439a (scripts/t439a_entry_given_rest.py), by import. In-line space pairs;
X = conditional excess MI of the end glyph and the next word's first glyph given the rest R, null permuting first
glyphs within (page, R) 30x; S = pen-class share of X; p against 1,000 random partitions of the same sizes (11, 4, 3).
Bar (T439a's, applied to the one new transcription as a replication; the T439a verdict, undecided, stands):
supported (a stroke rule acts within word types) if z_g >= 3 and p < .01; refuted if z_g < 3 or S <= the random
median; otherwise undecided.
Controls (T439a's, on the new transcription's own (page, end glyph, rest) triples, strength matched to its own X_g,
10 runs each, 200 partitions per run): class-led p < .01 in >= 9 of 10; identity-led p < .01 in <= 1 of 10;
word-type z_g < 3 in >= 9 of 10.
Population, fixed before scoring: as t442c (GC and FG lose the lines that have a drawing gap in ZL or IT2a).
Descriptive (not part of the bar): Stolfi start classes; T437's marginal share (no R); ZL and IT2a on the same
gap-free lines.
Usage: t442d_t439a.py REPO BIBLES WORK DL OUT_DIR controls|score NAME
"""
import random, statistics, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import t439a_entry_given_rest as A  # noqa: E402
import t442_load as G  # noqa: E402
import t442c_t430 as C  # noqa: E402

if __name__ == "__main__":
    repo, dl, outd, phase, name = Path(sys.argv[1]).resolve(), Path(sys.argv[4]), Path(sys.argv[5]), sys.argv[6], sys.argv[7]
    outd.mkdir(parents=True, exist_ok=True); rnd = random.Random(A.SEED)
    P = A.vpairs(repo, G.eva_path(repo, dl, name, C.NOGAP[name]))
    md = [f"## T442d: T439a replicated on {name} ({'gap lines of ZL/IT2a dropped' if C.NOGAP[name] else 'own gap marks'})\n",
          "In-line pairs; X = conditional excess MI of the end glyph and the next word's first glyph given the rest R; null permutes "
          "first glyphs within (page, R). S = class share of X for T430's pen entry classes; p against random partitions of the same sizes.\n"]
    if phase == "controls":
        W, N, Tg = A.signatures(P, rnd); target = A.xval(W, N, list(range(len(A.STARTS))))
        md += [f"### Controls (synthetic first glyphs on {name}'s real (page, end glyph, rest) triples)\n",
               "| Kind | Runs with p < .01 | Runs with z_g >= 3 | Median S | Median random median | Median X / target | Pass |", "|---|---:|---:|---:|---:|---:|---|"]
        ok = True
        for kind in ("class-led", "identity-led", "word-type"):
            rs = []
            for i in range(A.NCTL):
                rs.append(A.score(A.synth(P, kind, target, rnd), rnd, nrand=200)); print(kind, i, rs[-1], file=sys.stderr, flush=True)
            hp = sum(r["p"] < .01 for r in rs); hz = sum(r["z"] >= 3 for r in rs)
            good = hp >= 9 if kind == "class-led" else hp <= 1 if kind == "identity-led" else hz <= 1
            ok &= good
            med = lambda k: statistics.median(r[k] for r in rs if r[k] == r[k]) if any(r[k] == r[k] for r in rs) else float("nan")
            md.append(f"| {kind} | {hp}/{A.NCTL} | {hz}/{A.NCTL} | {med('S'):.3f} | {med('med'):.3f} | {statistics.median(r['X'] for r in rs) / target:.2f} | {'yes' if good else 'no'} |")
        md.append(f"\nControls {'pass' if ok else 'FAIL'}. Control runs use 200 random partitions each.\n")
        (outd / f"t442d_{name}_controls.md").write_text("\n".join(md)); print("\n".join(md)); sys.exit()
    ok = "Controls pass" in (outd / f"t442d_{name}_controls.md").read_text()
    r = A.score(P, rnd); print("main", r, file=sys.stderr, flush=True)
    md += ["### Scored\n"] + A.HDR + [A.row(f"Voynich {name}", r)]
    md += ["", "Descriptive:", ""] + A.HDR + [A.row(f"Voynich {name}, Stolfi start classes", A.score(P, rnd, part=A.STO_E))]
    md.append(A.row(f"Voynich {name}, marginal (no R, null within page)", A.score(P, rnd, cond=False, nrand=200)))
    if C.NOGAP[name]:
        for f, v in (("ZL3b-n.txt", "ZL"), ("IT2a-n.txt", "IT2a")):
            md.append(A.row(f"Voynich {v}, same gap-free lines", A.score(A.vpairs(repo, C.nogap_ref(dl, f)), rnd))); print(v, file=sys.stderr, flush=True)
    v = "control-failed"
    if ok:
        v = ("supported: a stroke rule acts within word types" if r["z"] >= 3 and r["p"] < .01 else
             "refuted: word types carry the classes" if r["z"] < 3 or r["S"] <= r["med"] else "undecided")
    md.append(f"\n- Replication on {name} by T439a's bar: **{v}**\n")
    (outd / f"t442d_{name}.md").write_text("\n".join(md)); print("\n".join(md))
