"""Compare every number in F674 and t599.md with the recount. Usage: t1287_check.py RESULTS OUTDIR"""
import csv, json, sys
from pathlib import Path

res, out = Path(sys.argv[1]), Path(sys.argv[2])
R = json.loads((res / "reviewed.json").read_text())
S = json.loads((res / "recount.json").read_text())
MD, F = "t599.md", "F674"
rows = []


def add(name, claim, value, blind, source, deciding=False, se=None, scale=1):
    """claim is the printed string; value and blind are scaled to its unit."""
    digits = len(claim.split(".")[1]) if "." in claim else 0
    mine = value * scale
    half = .5 * 10 ** -digits
    if se is None:
        tol, ok = "exact", round(mine, digits) == float(claim)
    else:
        limit = 3 * se * scale + half
        tol, ok = f"{limit:.4g}", abs(float(claim) - mine) <= limit + 1e-12
    b = "" if blind is None else f"{blind * scale:.6g}"
    rows.append([name, claim, f"{mine:.6g}", tol, "yes" if deciding else "no",
                 "pass" if ok else "fail", source, b])


def gate(name, ok, source):
    rows.append([name, "pass", "pass" if ok else "fail", "exact", "yes",
                 "pass" if ok else "fail", source, ""])


def p_se(p):
    q = (round(p * 1001) - 1 + 1) / 1002
    return (q * (1 - q) / 1000) ** .5


def cal_se(c):
    q = (c + 1) / 202
    return (200 * q * (1 - q)) ** .5


L, H, LB, HB = R["labels"], R["first"], S["labels"], S["first"]
for key, a, b, claims in (
        ("labels", L, LB, dict(tokens="964", one_off="623", split="334", j="53.6", median="57.6",
                               lo="53.1", hi="61.9", p=".963")),
        ("first", H, HB, dict(tokens="116", one_off="109", split="8", j="7.3", median="49.5",
                              lo="39.6", hi="59.1", p="1.000"))):
    for field in ("tokens", "one_off", "split"):
        add(f"{key} {field}", claims[field], a[field], b[field], f"{MD} sets table; {F}", True)
    add(f"{key} J %", claims["j"], a["j"], b["j"], f"{MD}:25-26; {F}", True, scale=100)
    for field in ("median", "lo", "hi"):
        add(f"{key} null {field} %", claims[field], a["null_j"][field], b["null_j"][field],
            f"{MD}:25-26", True, a["se_j"][field], 100)
    add(f"{key} p", claims["p"], a["p"], b["p"], f"{MD}:25-26", True, p_se(a["p"]))
add("F674 p", ".96", L["p"], LB["p"], F, True, p_se(L["p"]))

for name, claim, key, field in (("pool all words", "32280", "labels", "pool"), ("pool all common", "865", "labels", "common"),
                                ("pool H words", "10542", "first", "pool"), ("pool H common", "352", "first", "common")):
    add(name, claim, R[key][field], S[key][field], f"{MD}:20-21", True)

add("labels one-off tokens %", "64.6", L["ones_per_token"], LB["ones_per_token"], f"{MD}:97; {F}", True, scale=100)
add("null one-off tokens median %", "48.0", L["null_ones_per_token"]["median"], LB["null_ones_per_token"]["median"],
    f"{MD}:97; {F}", True, L["se_ones_per_token"]["median"], 100)
add("labels split tokens %", "34.6", L["split_per_token"], LB["split_per_token"], f"{MD}:95; {F}", scale=100)
for field, claim in (("median", "27.7"), ("lo", "24.9"), ("hi", "30.4")):
    add(f"null split tokens {field} %", claim, L["null_split_per_token"][field], LB["null_split_per_token"][field],
        f"{MD}:96", False, L["se_split_per_token"][field], 100)

P, PB = L["planted"], LB["planted"]
gate("control planted p < .01", P["p"] < .01, f"{MD}:14")
for key, label in (("labels", "label size"), ("first", "first-word size")):
    gate(f"control calibration {label} in 4..16", 4 <= R[key]["calibration"] <= 16, f"{MD}:15-16")
add("planted replaced", "311", P["replaced"], PB["replaced"], f"{MD}:14")
add("planted J %", "76.7", P["j"], PB["j"], f"{MD}:14; {F}", False, P["se"], 100)
add("planted null lo %", "53.1", L["null_j"]["lo"], LB["null_j"]["lo"], f"{MD}:14", False, L["se_j"]["lo"], 100)
add("planted null hi %", "61.9", L["null_j"]["hi"], LB["null_j"]["hi"], f"{MD}:14", False, L["se_j"]["hi"], 100)
add("planted p", ".001", P["p"], PB["p"], f"{MD}:14; {F}", False, p_se(P["p"]))
for key, count, share, line in (("labels", "16", "8.0", 15), ("first", "10", "5.0", 16)):
    c, cb = R[key]["calibration"], S[key]["calibration"]
    add(f"calibration {key} count", count, c, cb, f"{MD}:{line}", False, cal_se(c))
    add(f"calibration {key} %", share, c / 2, cb / 2, f"{MD}:{line}; {F}", False, cal_se(c) / 2)

for field, claim in (("tokens", "32280"), ("one_off", "5669"), ("split", "2465")):
    add(f"running whole {field}", claim, R["running"][field], S["running"][field], f"{MD}:27")
add("running whole J %", "43.5", R["running"]["j"], S["running"]["j"], f"{MD}:27", scale=100)

for key, claims, line in (("labels", ("2.85", "2.70", "2.78", "4.65", "4.32", "5.55"), 36),
                          ("first", ("3.00", "2.38", "2.69", "4.16", "3.79", "5.38"), 37)):
    for field, claim in zip(("first_len", "second_len", "all_len", "common_type_len", "common_token_len", "split_len"), claims):
        add(f"{key} {field}", claim, R[key]["parts"][field], S[key]["parts"][field], f"{MD}:{line}")
add("F674 label part length", "2.8", L["parts"]["all_len"], LB["parts"]["all_len"], F)
add("F674 common length low", "4.3", L["parts"]["common_token_len"], LB["parts"]["common_token_len"], F)
add("F674 common length high", "4.6", L["parts"]["common_type_len"], LB["parts"]["common_type_len"], F)
add("first distinct parts", "12", H["parts"]["distinct"], HB["parts"]["distinct"], f"{MD}:66")

TABLES = dict(
    labels=(50, "o 46 38 8 40,y 40 16 24 69,ol 25 17 8 362,al 24 6 18 137,d 21 12 9 16,dy 17 0 17 161,ar 16 6 10 232,"
                "am 14 0 14 48,s 14 4 10 174,aiin 10 1 9 285,dal 10 6 4 171,l 9 5 4 39,or 9 7 2 252,ot 9 9 0 8,"
                "otal 9 9 0 108"),
    first=(70, "tol 3 3 0 14,ksho 2 2 0 7,tar 2 2 0 10,ar 1 0 1 55,d 1 0 1 14,dshy 1 0 1 7,l 1 0 1 6,"
               "odaiin 1 0 1 24,or 1 0 1 101,r 1 0 1 26,shor 1 0 1 62,tor 1 1 0 11"))
for key, (start, table) in TABLES.items():
    for i, entry in enumerate(table.split(",")):
        part, *claims = entry.split()
        got, blind = R[key]["parts"]["top"][i], S[key]["parts"]["top"][i]
        rows.append([f"{key} part {i + 1}", part, got[0], "exact", "no", "pass" if got[0] == part else "fail",
                     f"{MD}:{start + i}", blind[0]])
        own = {t[0]: t for t in S[key]["parts"]["top"]}.get(part)
        for k, (field, claim) in enumerate(zip(("uses", "as first", "as second", "count"), claims), 1):
            add(f"{key} part {part} {field}", claim, got[k], own[k] if own else None, f"{MD}:{start + i}")
add("F674 commonest label parts o y ol al d", "5", len({t[0] for t in L["parts"]["top"][:5]} & {"o", "y", "ol", "al", "d"}),
    len({t[0] for t in LB["parts"]["top"][:5]} & {"o", "y", "ol", "al", "d"}), F)

for key, a, b, vals in (
        ("labels", L, LB, ("53.6 58.0 .961", "40.6 42.8 .729", "60.4 68.9 1.000")),
        ("first", H, HB, ("7.3 45.3 1.000", "6.8 30.8 1.000", "16.8 54.7 1.000"))):
    for check, val, line in zip(("length", "absent", "comma"), vals, (87, 88, 89)):
        j, med, p = val.split()
        pick = lambda d: (
            (d["j"], d["null_lenj"]["median"], d["lenj_p"]) if check == "length" else
            (d["absent_j"], d["null_absent"]["median"], d["absent_p"]) if check == "absent" else
            (d["comma"]["j"], d["comma"]["median"], d["comma"]["p"]))
        se = (a["se_lenj"]["median"] if check == "length" else
              a["se_absent"]["median"] if check == "absent" else a["comma"]["se_median"])
        x, y = pick(a), pick(b)
        add(f"{key} {check} J %", j, x[0], y[0], f"{MD}:{line}", scale=100)
        add(f"{key} {check} null median %", med, x[1], y[1], f"{MD}:{line}", False, se, 100)
        add(f"{key} {check} p", p, x[2], y[2], f"{MD}:{line}", False, p_se(x[2]))

add("gallows first words %", "96.6", R["gallows_first"], S["gallows_first"], f"{MD}:100; {F}", scale=100)
add("gallows section H %", "8.0", R["gallows_herbal"], S["gallows_herbal"], f"{MD}:101; {F}", scale=100)
add("herbal pages dropped", "12", R["dropped"], S["dropped"], f"{MD}:109")
add("herbal pages with paragraph text", "128", R["herbal_text_pages"], None, f"{MD}:109")

with (out / "checks.csv").open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["name", "T599", "recount", "tolerance", "deciding", "pass", "source", "blind"])
    w.writerows(rows)
failed = [r for r in rows if r[5] == "fail"]
deciding = [r for r in rows if r[4] == "yes"]
print(f"{len(rows)} rows, {len(rows) - len(failed)} pass; deciding {len(deciding)}, "
      f"{sum(r[5] == 'pass' for r in deciding)} pass")
for r in failed:
    print(r)
