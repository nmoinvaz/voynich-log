"""Compare the recount with T951. Usage: t967_checks.py DL OUTDIR"""
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # -I leaves it off
import t967_recount as recount

FILED = "results/t951/results.csv"


def read(path):
    with open(path, encoding="ascii", newline="") as handle:
        return list(csv.DictReader(handle))


def line_of(path, pattern):
    with open(path, encoding="utf-8") as handle:
        return next(i for i, line in enumerate(handle, 1) if re.search(pattern, line))


def extra_lines(path):
    """B P loci on pages the reviewed parser's page pattern does not match."""
    language, found = {}, []
    with open(path, encoding="latin-1") as handle:
        for i, raw in enumerate(handle, 1):
            head = re.match(r"<(f[^.,>]+)>.*\$L=(\w)", raw)
            if head:
                language[head.group(1)] = head.group(2)
            locus = re.match(r"<(f[^.>]+)\.[^,>]+,.P[^>]*>(.*)", raw)
            if (locus and language.get(locus.group(1)) == "B"
                    and not re.fullmatch(r"f\d+[rv]\d?", locus.group(1))
                    and recount.words_of(locus.group(2), recount.DEFAULTS)):
                found.append(i)
    return found


def main(dl, out):
    judged = {r["reading"]: r for r in read(os.path.join(out, "recount.csv"))}
    first = {r["reading"]: r for r in read(os.path.join(out, "unstated.csv"))
             if r["variant"] == "first_recount"}
    exact = {r["reading"]: float(r["N"]) for r in read(os.path.join(out, "reference.csv"))}
    order_line = line_of("scripts/t865_alternation.py", r"sorted\(v\)")
    pooled_line = line_of("scripts/t951_run.py", r"Q = np\.bincount")
    causes = [f"scripts/t865_alternation.py:{order_line}", f"scripts/t951_run.py:{pooled_line}"]
    header = ["variant", "reading", "check", "expected", "got", "pass", "expected_at", "case"]
    rows = []
    for variant, values in (("reviewed", judged), ("first_recount", first)):
        for filed_line, filed in enumerate(read(FILED), 2):
            reading = filed["reading"]
            got = values[reading]
            name = dict(recount.READINGS)[reading]
            extras = extra_lines(os.path.join(dl, "ivtff", name))
            n, mean, z = float(got["N"]), float(got["shuffle_mean"]), float(got["z"])
            here = f"{FILED}:{filed_line}"
            unrounded = f"results/t967/reference.csv:{2 + [r for r, _ in recount.READINGS].index(reading)}"
            checks = [
                ("tokens", filed["tokens"], got["tokens"], got["tokens"] == filed["tokens"], here),
                ("lines", filed["lines"], got["lines"], got["lines"] == filed["lines"], here),
                ("N at filed 5 decimals", filed["N"], f"{n:.5f}", f"{n:.5f}" == filed["N"], here),
                ("N to 4 figures", f"{exact[reading]:.4g}", f"{n:.4g}",
                 f"{n:.4g}" == f"{exact[reading]:.4g}", unrounded),
                ("shuffle mean within 5%", filed["null_mean"], f"{mean:.5f}",
                 abs(mean / float(filed["null_mean"]) - 1) <= .05, here),
                ("z within .5", filed["z"], f"{z:.3f}", abs(z - float(filed["z"])) <= .5, here),
            ]
            for check, expected, value, ok, source in checks:
                case = ""
                if not ok:
                    where = [f"dl/ivtff/{name}:{extras[0]}"] if extras else []
                    if check not in ("tokens", "lines"):
                        where += causes
                    case = "; ".join(where)
                rows.append([variant, reading, check, expected, value,
                             "yes" if ok else "no", source, case])
            if variant == "first_recount":
                rows += [[variant, reading, "line the reviewed parser skips", "", "", "no", here,
                          f"dl/ivtff/{name}:{i}"] for i in extras]
    recount.write_csv(os.path.join(out, "checks.csv"), header, rows)


if __name__ == "__main__":
    main(*sys.argv[1:3])
