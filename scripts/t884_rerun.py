"""Rerun the Dutch and Italian Bible control stretches of T848, T859 and T865.

The original control functions run unchanged. Only the Bible reader of the imported module differs.
Usage: t884_rerun.py REPO DL WORK run TASK READER k/n   READER is as_read or parsed
       t884_rerun.py REPO DL WORK merge OUTDIR
"""
import csv, functools, sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t884_reader as R
import t848_brevity as T848
import t859_surprisal as T859
import t865_alternation as T865

LANGS = ("Dutch", "Italian")
MODULES = {"t848": T848, "t859": T859, "t865": T865}
RESULTS = Path(__file__).resolve().parent.parent / "results"


def use(reader):
    words, tokens = (R.READ848, R.READ859) if reader == "as_read" else (R.bible_words, R.bible_tokens)
    T848.bible_words, T859.bible_tokens = functools.cache(words), functools.cache(tokens)


def key(task, row):
    lang, size, i = row[:3] if task == "t865" else row[1:4]
    return lang, size, int(i)


def run(repo, dl, work, task, reader, arg):
    k, n = map(int, arg.split("/"))
    use(reader)
    mod, out = MODULES[task], work / f"{task}_{reader}"
    out.mkdir(parents=True, exist_ok=True)
    picks = [s for s, item in enumerate(T848.stretch_list(dl)) if item[0] in LANGS]
    for s in picks[k::n]:
        if task == "t865":
            mod.DL, mod.OUTDIR = dl, out
            mod.cmd_controls(f"{s}/{T848.NSTRETCH}")
        else:
            mod.cmd_controls(None, out, repo, dl, f"{s}/{T848.NSTRETCH}")


def read(folder):
    return [r for p in sorted(folder.glob("controls_part*.csv")) for r in csv.reader(open(p))]


def merged(task, rows, folder, dl):
    folder.mkdir(parents=True, exist_ok=True)
    with open(folder / "controls_part0of1.csv", "w", newline="") as f:
        csv.writer(f).writerows(rows)
    mod = MODULES[task]
    mod.merge_controls(folder) if task == "t865" else mod.merge_controls(folder, dl)
    return {r["control"]: r for r in csv.DictReader(open(folder / "controls.csv"))}


def d3(x):
    return f"{x:.3f}"


def t848_numbers(rows, controls, dl):
    out = [("call", f"{c} {field}", controls[c][field]) for c in controls for field in ("calls", "result")]
    stretches = T848.stretch_list(dl)
    for size in ("A", "B"):
        r = np.array([T848.rho_pair(st, len) for _, s, _, st in stretches if s == size])
        for j, name in enumerate(("rho_all", "rho_content")):
            for stat, f in (("min", np.min), ("mean", np.mean), ("max", np.max)):
                out.append(("beside", f"bible-{size} {name} {stat}", d3(f(r[:, j]))))
    return out


def t859_numbers(rows, controls, dl):
    out = [("call", f"{c} {field}", controls[c][field]) for c in controls if c != "bible-median-rho_c" for field in ("calls", "result")]
    nat = [r for r in rows if r[0] == "nat"]
    out.append(("median", "bible median rho_c", d3(np.median([float(r[5]) for r in nat]))))
    for size in ("A", "B"):
        g = [r for r in nat if r[2] == size]
        v = [float(r[5]) for r in g]
        out.append(("median", f"{size} median rho_c", d3(np.median(v))))
        out += [("beside", f"{size} min", d3(min(v))), ("beside", f"{size} max", d3(max(v))),
                ("beside", f"{size} rho_c > 0", str(sum(x > 0 for x in v))),
                ("call", f"{size} natural called reversed", str(sum(float(r[5]) < 0 and float(r[7]) <= T859.PS for r in g)))]
    means = {l: float(np.mean([float(r[5]) for r in nat if r[1] == l])) for l in T848.NAT}
    low, high = min(means, key=means.get), max(means, key=means.get)
    out += [("beside", "lowest language mean", f"{means[low]:.2f} {low}"), ("beside", "highest language mean", f"{means[high]:.2f} {high}"),
            ("beside", "language means above 0", str(sum(v > 0 for v in means.values())))]
    return out


def t865_numbers(rows, controls, dl):
    out = [("call", f"{c} {field}", controls[c][field]) for c in controls if c != "bible-median-delta" for field in ("calls", "result")]
    d = [float(r[3]) for r in rows]
    out.append(("median", "bible median delta", d3(np.median(d))))
    out += [("median", f"{size} median delta", d3(np.median([float(r[3]) for r in rows if r[1] == size]))) for size in ("A", "B")]
    fi = [float(r[3]) for r in rows if r[0] == "Finnish"]
    out += [("beside", "largest delta", d3(max(d))), ("beside", "Finnish min", d3(min(fi))), ("beside", "Finnish max", d3(max(fi)))]
    misses = sorted(r[0] for r in rows if r[4] != "supported")
    out.append(("call", "natural not supported by language", " ".join(f"{l} {misses.count(l)}" for l in sorted(set(misses)))))
    return out


NUMBERS = {"t848": t848_numbers, "t859": t859_numbers, "t865": t865_numbers}


def natural(task, rows):
    """Value and call of each natural stretch."""
    if task == "t865":
        return {key(task, r): (float(r[3]), r[4]) for r in rows}
    out = {}
    for r in rows:
        if r[0] != "nat":
            continue
        rho, p_neg, p_pos = float(r[5]), float(r[6]), float(r[7])
        if task == "t848":
            call = "supported" if rho <= -T848.BAR and p_neg <= T848.PVAL else "reversed" if rho >= T848.BAR and p_pos <= T848.PVAL else "neither"
        else:
            p_pos, p_neg = p_neg, p_pos
            call = "supported" if rho > 0 and p_pos <= T859.PS else "reversed" if rho < 0 and p_neg <= T859.PS else "neither"
        out[key(task, r)] = (rho, call)
    return out


def write(path, rows):
    with open(path, "w", newline="") as f:
        csv.writer(f).writerows(rows)


def merge(dl, work, out):
    out.mkdir(parents=True, exist_ok=True)
    numbers = [["task", "class", "number", "stored", "rerun", "moved"]]
    stretches = [["task", "lang", "size", "stretch", "stored", "rerun", "stored_call", "rerun_call"]]
    checks = [["task", "check", "result"]]
    reran = [["task", "reader", "row"]]
    for task in MODULES:
        stored = read(RESULTS / task)
        as_read, parsed = read(work / f"{task}_as_read"), read(work / f"{task}_parsed")
        reran += [[task, name, "|".join(r)] for name, rows in (("as_read", as_read), ("parsed", parsed)) for r in sorted(rows)]
        old = [r for r in stored if key(task, r)[0] in LANGS]
        spliced = [r for r in stored if key(task, r)[0] not in LANGS] + parsed
        checks.append([task, "reader as read reproduces the stored Dutch and Italian rows",
                       "pass" if sorted(as_read) == sorted(old) else "FAIL"])
        checks.append([task, "rerun has the stored row keys", "pass" if len(parsed) == len(old) and {key(task, r) for r in parsed} == {key(task, r) for r in old} else "FAIL"])
        use("as_read")
        before = merged(task, stored, work / f"{task}_stored_merge", dl)
        checks.append([task, "merging the stored rows gives the stored controls.csv",
                       "pass" if before == {r["control"]: r for r in csv.DictReader(open(RESULTS / task / "controls.csv"))} else "FAIL"])
        a = NUMBERS[task](stored, before, dl)
        use("parsed")
        after = merged(task, spliced, work / f"{task}_spliced_merge", dl)
        b = NUMBERS[task](spliced, after, dl)
        assert [x[:2] for x in a] == [x[:2] for x in b]
        numbers += [[task, cls, name, x, y, "yes" if x != y else "no"] for (cls, name, x), (_, _, y) in zip(a, b)]
        x, y = natural(task, stored), natural(task, spliced)
        stretches += [[task, *k, f"{x[k][0]:.6f}", f"{y[k][0]:.6f}", x[k][1], y[k][1]] for k in sorted(x) if k[0] in LANGS]
    write(out / "numbers.csv", numbers)
    write(out / "stretches.csv", stretches)
    write(out / "checks.csv", checks)
    write(out / "rows.csv", reran)
    deciding = [r for r in numbers[1:] if r[1] in ("call", "median") and r[5] == "yes"]
    flips = [r for r in stretches[1:] if r[6] != r[7]]
    bad = [r for r in checks[1:] if r[2] != "pass"]
    verdict = "control-failed" if bad else "supported" if deciding or flips else "refuted"
    write(out / "verdict.csv", [["finding", "verdict", "calls_and_medians_moved", "stretch_calls_moved", "checks_failed"],
                                ["T884", verdict, len(deciding), len(flips), len(bad)]])
    print(verdict)
    for r in [r for r in numbers[1:] if r[5] == "yes"] + flips + checks[1:]:
        print(",".join(map(str, r)))


if __name__ == "__main__":
    repo, dl, work, step = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]), sys.argv[4]
    if step == "run":
        run(repo, dl, work, *sys.argv[5:8])
    else:
        merge(dl, work, Path(sys.argv[5]))
