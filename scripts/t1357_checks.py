"""T1357: score own recounts against T163's printed values, per plan.md tolerances."""
import math, re, sys

D = sys.argv[1]  # results/t1357
TARGET = {  # name: (obs, null mean, p)
    "Latin": (0.207, 0.209, 0.826),
    "Voynich A": (0.416, 0.325, 0.005),
    "Voynich B": (0.309, 0.229, 0.005),
}
TDRAW = 200
LINES = {  # reviewed-code lines that fix each unstated step
    "obs": "scripts/t162_169.py:67 (later lines drop first word; length min(len,10)); :68-69 (weights)",
    "null": "scripts/t162_169.py:67-69 (same steps applied to the null)",
    "p": "scripts/t162_169.py:70",
}


def load(path):
    out = {}
    for ln in open(path, encoding="utf-8"):
        m = re.match(r"(Latin|Voynich [AB]) .*?tokens=(\d+) first_tokens=(\d+) obs=([\d.]+) null_mean=([\d.]+) null_sd=([\d.]+) se=([\d.]+) ge=(\d+) p=([\d.]+)", ln)
        if m:
            out[m[1]] = dict(tokens=int(m[2]), first=int(m[3]), obs=float(m[4]), mean=float(m[5]), sd=float(m[6]),
                             se=float(m[7]), ge=int(m[8]), p=float(m[9]))
        m = re.match(r"opts=.*draws=(\d+)", ln)
        if m:
            out["draws"] = int(m[1])
    return out


def rows(tag, path):
    r = load(path)
    n = r["draws"]
    res = []
    for name, (to, tm, tp) in TARGET.items():
        o = r[name]
        res.append((tag, name, "obs JS", to, "%.4f" % o["obs"], "exact 3dp", round(o["obs"], 3) == to, "decides"))
        se_o = o["sd"] / math.sqrt(n)
        se_t = se_o * math.sqrt(n / TDRAW)
        tol = 4 * math.sqrt(se_t ** 2 + se_o ** 2) + 0.0005
        res.append((tag, name, "null mean", tm, "%.4f" % o["mean"], "%.4f" % tol, abs(o["mean"] - tm) <= tol, "decides"))
        if tp <= 1 / (TDRAW + 1) + 1e-3 and o["ge"] == 0:
            ok, tol = True, "floor"
        else:
            se_o = math.sqrt(o["p"] * (1 - o["p"]) / n)
            se_t = math.sqrt(tp * (1 - tp) / TDRAW)
            tol = 4 * math.sqrt(se_o ** 2 + se_t ** 2) + 0.0005
            ok = abs(o["p"] - tp) <= tol
            tol = "%.4f" % tol
        res.append((tag, name, "p", tp, "%.4f" % o["p"], tol, ok, "decides"))
    res.append((tag, "Voynich A", "call p<.01", "yes", "yes" if r["Voynich A"]["p"] < .01 else "no", "-", r["Voynich A"]["p"] < .01, "decides"))
    res.append((tag, "Voynich B", "call p<.01", "yes", "yes" if r["Voynich B"]["p"] < .01 else "no", "-", r["Voynich B"]["p"] < .01, "decides"))
    res.append((tag, "Latin", "call p>=.05", "yes", "yes" if r["Latin"]["p"] >= .05 else "no", "-", r["Latin"]["p"] >= .05, "decides"))
    return res


allrows = rows("reviewed_conventions", D + "/grid/reviewed_all.txt")
allrows += rows("plan_conventions", D + "/counts_primary_2000.txt")
with open(D + "/checks.csv", "w", encoding="utf-8", newline="") as f:
    f.write("convention,row,check,target,own,tolerance,pass,role,failing_case\n")
    for tag, name, chk, t, o, tol, ok, role in allrows:
        case = ""
        if not ok:
            key = "obs" if chk == "obs JS" else ("null" if chk == "null mean" else "p")
            case = LINES[key] if tag == "plan_conventions" else "UNEXPLAINED"
        f.write("%s,%s,%s,%s,%s,%s,%s,%s,\"%s\"\n" % (tag, name, chk, t, o, tol, "pass" if ok else "FAIL",
                                                      role if tag == "reviewed_conventions" else "reference", case))
dec = [r for r in allrows if r[0] == "reviewed_conventions"]
print("reviewed: %d/%d pass" % (sum(r[6] for r in dec), len(dec)))
ref = [r for r in allrows if r[0] == "plan_conventions"]
print("plan: %d/%d pass" % (sum(r[6] for r in ref), len(ref)))
