"""T1284 runner. Usage: t1284_run.py REPO DL OUT STEP [READING]
STEP: controls READING | latin | gate | score READING | verdict"""
import csv, random, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1284_lib as L  # noqa: E402

READINGS = {"ZL3b": "ZL3b-n.txt", "IT2a": "IT2a-n.txt"}
PLANTS, NEED, DRAWS, WIN = 20, 16, 200, 190
HEAD = ["word", "pages", "occurrences", "variance", "hits", "p", "p_bh"]


def write(path, head, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(head); w.writerows(rows)


def read(path):
    with open(path, encoding="utf-8") as fh: return list(csv.DictReader(fh))


def fmt(r): return [r[0], r[1], r[2], f"{r[3]:.6f}", r[4], f"{r[5]:.6f}", f"{r[6]:.12f}"]


def sets(dl, reading): return L.voynich_sets(dl / "ivtff" / READINGS[reading])


def controls(dl, out, reading):
    herbal, _ = sets(dl, reading)
    rows = []
    for i in range(PLANTS):
        label = f"1282:{reading}:plant:{i}"
        pages, height = L.plant(herbal, label)
        tested = L.test(pages, label + ":perm")
        got = next(r for r in tested if r[0] == "PLANT")
        rows.append([i, f"{height:.4f}", len(herbal), len(tested), got[1], got[4], f"{got[6]:.6f}", int(got[6] < L.LEVEL)])
        print(reading, "plant", i, flush=True)
    write(out / f"controls_plant_{reading}.csv", ["plant", "height", "pages", "types", "plant_pages", "hits", "p_bh", "found"], rows)


def latin(repo, dl, out):
    for name, pages, label in (("macer", L.macer(repo / "research/2026-11-18-opcheor-paralleles/latin/vers.tsv"), "latin"),
                               ("dioscorides", L.dioscorides(dl / "dioscorides/dioscorides.xml"), "greek")):
        rows = L.test(pages, f"1282:{label}:{name}:perm")
        write(out / f"controls_{name}.csv", ["units"] + HEAD, [[len(pages)] + fmt(r) for r in rows])
        print(name, len(pages), len(rows), len(L.templates(rows)), flush=True)


def gate(out):
    lines = []
    ok = True
    for reading in READINGS:
        rows = read(out / f"controls_plant_{reading}.csv")
        found = sum(int(r["found"]) for r in rows)
        passed = len(rows) == PLANTS and found >= NEED
        ok &= passed
        lines.append(f"plant {reading}: found {found} of {len(rows)}, need {NEED}: {'pass' if passed else 'fail'}")
    for name, decides in (("macer", True), ("dioscorides", False)):
        rows = read(out / f"controls_{name}.csv")
        n = sum(float(r["p_bh"]) < L.LEVEL for r in rows)
        note = ("pass" if n else "fail") if decides else "information only"
        if decides: ok &= n > 0
        lines.append(f"{name}: {n} template types of {len(rows)} tested: {note}")
    lines.append(f"controls: {'pass' if ok else 'fail'}")
    (out / "controls.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


def passed(out): return (out / "controls.txt").read_text(encoding="utf-8").endswith("controls: pass\n")


def score(dl, out, reading):
    if not passed(out): sys.exit("controls did not pass: the manuscript is not scored")
    herbal, other = sets(dl, reading)
    rows = L.test(herbal, f"1282:{reading}:herbal:perm")
    write(out / f"herbal_{reading}.csv", ["units"] + HEAD, [[len(herbal)] + fmt(r) for r in rows])
    draws = []
    for d in range(DRAWS):
        label = f"1282:{reading}:draw:{d}"
        rng = random.Random(label)
        if len(other) < len(herbal): pages = [rng.choice(other) for _ in herbal]
        else: pages = rng.sample(other, len(herbal))
        got = L.test(pages, label + ":perm")
        draws.append([d, len(other), len(pages), len(got), len(L.templates(got))])
        print(reading, "draw", d, flush=True)
    write(out / f"draws_{reading}.csv", ["draw", "pool", "pages", "types", "templates"], draws)


def verdict(out):
    if not passed(out): v, lines = "control-failed", []
    else:
        lines, counts, beats = [], [], []
        for reading in READINGS:
            n = sum(float(r["p_bh"]) < L.LEVEL for r in read(out / f"herbal_{reading}.csv"))
            won = sum(n > int(r["templates"]) for r in read(out / f"draws_{reading}.csv"))
            counts.append(n); beats.append(won)
            lines.append(f"{reading}: {n} template types; more than {won} of {DRAWS} draws")
        if all(n >= 2 for n in counts) and all(b >= WIN for b in beats): v = "supported"
        elif all(n == 0 for n in counts): v = "refuted"
        else: v = "undecided"
    (out / "verdict.txt").write_text("\n".join(lines + [f"verdict: {v}"]) + "\n", encoding="utf-8")
    print(v)


if __name__ == "__main__":
    repo, dl, out, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    out.mkdir(parents=True, exist_ok=True)
    if step == "controls": controls(dl, out, sys.argv[5])
    elif step == "latin": latin(repo, dl, out)
    elif step == "gate": gate(out)
    elif step == "score": score(dl, out, sys.argv[5])
    elif step == "verdict": verdict(out)
    else: sys.exit("unknown step")
