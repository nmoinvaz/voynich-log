"""T1571: the deciding rows, judged from recount.json, and every pair on which `|` and the Volpiano
barline differ. Usage: t1571_checks.py CHANT_CSV RECOUNT_JSON OUT"""
import csv, json, math, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from t1571_recount import BASE, SEEDS, below_normal, load, pair_sets  # noqa: E402

SRC = "dl/cantus/csv/chant.csv"


def main(path, recount, out):
    below_normal()
    result = json.loads(Path(recount).read_text(encoding="utf-8"))
    code, stated, loose = (result["readings"][k] for k in ("code", "stated", "stated-any"))
    rows = []

    def exact(ident, role, reading, what, own, logged):
        rows.append([ident, role, reading, what, own, logged, "exact", "pass" if own == logged else "fail"])

    def draw(ident, role, reading, block, key, logged):
        own = block[key]
        # SE_target is one run of the reviewed design; SE_own is this reading's mean over SEEDS runs
        tol = 4 * math.hypot(code[key]["sd"], own["sd"] / math.sqrt(SEEDS)) + 0.5
        ok = abs(own["mean"] - logged) <= tol
        rows.append([ident, role, reading, key, f"{own['mean']:.2f}", logged, f"{tol:.2f}", "pass" if ok else "fail"])

    exact("D1", "judged", "both", "aligned chants", result["chants"], 14407)
    exact("D2", "judged", "stated", "lyrics barline pairs", stated["lyrics bar"]["pairs"], 11069)
    exact("D2", "judged", "stated", "melody barline pairs", code["melody bar"]["pairs"], 11069)
    exact("D3", "judged", "stated", "staff-break pairs", stated["lyrics staff"]["pairs"], 16790)
    draw("D4", "judged", "stated", stated, "lyrics bar", 132)
    draw("D5", "judged", "stated", code, "melody bar", 69)
    draw("D6", "judged", "stated", stated, "lyrics staff", 83)
    draw("D7", "judged", "stated", code, "melody staff", 82)
    mean = stated["lyrics bar"]["mean"]
    rows.append(["G1", "judged", "stated", "lyrics barline >= 60: no difference between layers",
                 f"{mean:.2f}", ">=60", "", "pass" if mean >= 60 else "fail"])

    exact("D2", "beside", "code", "barline pairs", code["lyrics bar"]["pairs"], 11069)
    exact("D3", "beside", "code", "staff-break pairs", code["lyrics staff"]["pairs"], 16790)
    for ident, key, logged in (("D4", "lyrics bar", 132), ("D5", "melody bar", 69),
                               ("D6", "lyrics staff", 83), ("D7", "melody staff", 82)):
        draw(ident, "beside", "code", code, key, logged)
    exact("D2", "beside", "stated-any", "barline pairs", loose["lyrics bar"]["pairs"], 11069)
    draw("D4", "beside", "stated-any", loose, "lyrics bar", 132)
    draw("D5", "beside", "melody on `|` pairs", stated, "melody bar", 69)

    chants = load(path, BASE)
    in_code = {(p[2], p[3]) for p in pair_sets(chants, BASE, "code")["bar"]}
    in_text = {(p[2], p[3]) for p in pair_sets(chants, BASE, "stated")["bar"]}
    for label, cases in (("Volpiano barline, no `|`", in_code - in_text),
                         ("`|`, no Volpiano barline", in_text - in_code)):
        for line, i in sorted(cases):
            rows.append(["D2", "case", "stated", f"{SRC}:{line} words {i + 1}-{i + 2}: {label}", "", "", "", "fail"])

    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["id", "role", "reading", "what", "own", "logged", "tolerance", "verdict"])
        w.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:4])
