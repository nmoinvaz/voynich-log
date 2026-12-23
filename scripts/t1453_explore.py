"""T1453 exploratory, after the results: seed replay and one-change sensitivity. Usage: t1453_explore.py DL OUTDIR"""
import contextlib, csv, io, json, re, sys, tempfile
from pathlib import Path

SRC = Path(__file__).with_name("t1453_check.py").read_text()


def variant(dl, *changes):
    """Run t1453_check.py with source substitutions and return its recount."""
    src = SRC
    for old, new in changes:
        assert src.count(old) == 1, old
        src = src.replace(old, new)
    with tempfile.TemporaryDirectory() as tmp:
        argv, sys.argv = sys.argv, ["check", dl, tmp]
        with contextlib.redirect_stdout(io.StringIO()):
            exec(compile(src, "t1453_check", "exec"), {"__name__": "__main__"})
        sys.argv = argv
        return json.loads(Path(tmp, "recount.json").read_text())["own"]


def main(dl, outdir):
    few = ("PLANT_SEEDS = 1453, 200", "PLANT_SEEDS = 1453, 2")
    replay = variant(dl, ("PLANT_SEEDS = 1453, 200", "PLANT_SEEDS = 413, 2"),
                     ("random.Random(OWN_SEED)),", "random.Random(4134)),"))
    logged = SRC.split('LOGGED = """')[1].split('"""')[0]
    n, differing = 0, []
    for line in logged.splitlines():
        key, _, *v = line.split()
        for i, m in enumerate(("m1", "m2")):
            for f, x in zip(["head", "later", "body", "D", "null", "p_up", "p_lo"], v[i * 7:i * 7 + 7]):
                n += 1
                if float(f"{replay[key][m][f]:.{len(x.split('.')[1])}f}") != float(x):
                    differing.append(f"{key} {m} {f}")
    cases = {
        "reviewed": [],
        "no first-paragraph rule": [(" and len(ps[0]) >= 2", "")],
        "fRos kept": [(r'h = re.match(r"<(f\d+[rv]\d?)>', r'h = re.match(r"<(f\d+[rv]\d?|fRos)>'),
                      (r'm = re.match(r"<(f\d+[rv]\d?)\.', r'm = re.match(r"<(f\d+[rv]\d?|fRos)\.')],
        "paragraphs start at <%> only": [(' or m[2] == "@"', "")],
        "braces deleted": [(r'r"\1", re.sub(r"<[^>]*>", "", t))', r'"", re.sub(r"<[^>]*>", "", t))')],
        "odd words stripped, not dropped": [
            ('words = [UNIT.findall(x) for x in parts if re.fullmatch(r"[a-z]+", x)]',
             'words = [UNIT.findall(y) for y in (re.sub(r"[^a-z]", "", x.lower()) for x in parts) if y]')],
    }
    with open(f"{outdir}/sensitivity.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["case", "text", "pages", "m1_head", "m1_later", "m1_D", "m1_p", "m2_p"])
        for name, changes in cases.items():
            own = variant(dl, few, *changes)
            for key in ("zl_A", "zl_B", "it_A", "it_B"):
                r = own[key]
                w.writerow([name, key, r["pages"]] + [f"{r['m1'][x]:.4f}" for x in ("head", "later", "D", "p_up")]
                           + [f"{r['m2']['p_up']:.4f}"])
    Path(outdir, "replay.txt").write_text(
        f"seeds 413 and 4134: {n} table values, {len(differing)} differ at the printed digit\n"
        + "".join(d + "\n" for d in differing))
    # p upper of the two values nearest a bar, over more draws
    big = variant(dl, few, ("DRAWS, PF = 5000,", "DRAWS, PF = 200000,"))
    with open(f"{outdir}/replay.txt", "a") as f:
        f.write(f"200000 draws: latin_A m2 p {big['latin_A']['m2']['p_up']:.5f}, zl_B m1 p {big['zl_B']['m1']['p_up']:.5f}\n")


main(*sys.argv[1:])
