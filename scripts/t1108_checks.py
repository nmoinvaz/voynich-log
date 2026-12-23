"""T1108: compare my counts with T772's published values; write checks.csv and unstated-step variant table.
usage: t1108_checks.py OUT_DIR T772_DIR"""
import sys, os, json, csv, statistics
out, t772 = sys.argv[1:3]
S = json.load(open(f"{out}/summary_primary.json"))["readings"]
SD = {r: json.load(open(f"{out}/seeds_{r}.json"))["summary"] for r in ("ZL3b", "IT2a")}
RP = json.load(open(f"{out}/replay_seed772.json"))
PUB = {  # README.md, F864 and the unit table of t772.md
    "ZL3b": dict(pairs=3314, nogap=2743, opener_unread=1, restart_unread=0, lower_unread=1, units=569, pages=104,
                 first=106, split=451, ctl=(118, 66.6, 1.77), page=(92, 82.5, 1.12, 1.26, .062),
                 cls=(92, 86.6, 1.06, 1.15, .053)),
    "IT2a": dict(pairs=3279, nogap=2701, opener_unread=0, restart_unread=6, lower_unread=0, units=572, pages=102,
                 first=111, split=459, ctl=(119, 67.1, 1.77), page=(92, 81.8, 1.12, 1.28, .051),
                 cls=(92, 86.1, 1.07, 1.14, .037)),
}
rows = []
def add(check, rd, pub, mine, rule, ok, note=""):
    rows.append(dict(check=check, reading=rd, published=pub, recount=mine, rule=rule,
                     status="pass" if ok else "FAIL", case=note))
r2 = lambda x: f"{x:.2f}"
for rd in ("ZL3b", "IT2a"):
    P, M = PUB[rd], S[rd]
    st = M["stats"]
    f = f"results/t1108/summary_primary.json:{rd}"
    for k, mine in (("pairs", st["pairs"]), ("nogap", st["nogap"]), ("opener_unread", st.get("opener_unread", 0)),
                    ("restart_unread", st.get("restart_unread", 0)), ("lower_unread", st.get("lower_unread", 0)),
                    ("units", st["units"]), ("pages", M["pages"]), ("first", M["first_of_para"]), ("split", M["split_below"])):
        add(f"count {k}", rd, P[k], mine, "exact", P[k] == mine, "" if P[k] == mine else f)
    c = M["control_page"]
    add("control O", rd, P["ctl"][0], c["O"], "exact", c["O"] == P["ctl"][0])
    add("control E", rd, P["ctl"][1], f"{c['E']:.1f}", "one decimal", f"{c['E']:.1f}" == f"{P['ctl'][1]:.1f}")
    add("control O/E", rd, r2(P["ctl"][2]), r2(c["OE"]), "two decimals", r2(c["OE"]) == r2(P["ctl"][2]))
    for nm, key, tag in (("page", "restart_page", "page"), ("class", "restart_class", "class")):
        x, p = M[key], P[nm if nm == "page" else "cls"]
        add(f"{tag} O", rd, p[0], x["O"], "exact", x["O"] == p[0])
        add(f"{tag} E", rd, p[1], f"{x['E']:.1f}", "one decimal", f"{x['E']:.1f}" == f"{p[1]:.1f}")
        add(f"{tag} O/E", rd, r2(p[2]), r2(x["OE"]), "two decimals", r2(x["OE"]) == r2(p[2]))
        sd = SD[rd][f"{key}.hi"]["sd"]
        z = abs(x["hi"] - p[3]) / sd
        zr = abs(x["hi"] - p[3]) - 0.005
        add(f"{tag} interval top", rd, r2(p[3]), f"{x['hi']:.4f} (seeds mean {SD[rd][key+'.hi']['mean']:.4f}, sd {sd:.4f})",
            "within 3 MC SE of published value (rounded to 2 dp; half-width .005 allowed)", max(zr, 0) / sd <= 3,
            f"|diff|={abs(x['hi']-p[3]):.4f}={z:.1f} SE before rounding allowance; two-decimal strings "
            + ("equal" if r2(x["hi"]) == r2(p[3]) else f"differ ({r2(x['hi'])} vs {r2(p[3])})")
            + f" results/t1108/summary_primary.json:{rd}.{key}.hi")
        sdp = SD[rd][f"{key}.p"]["sd"]
        zp = abs(x["p"] - p[4]) / sdp
        add(f"{tag} p", rd, p[4], f"{x['p']:.4f} (seeds mean {SD[rd][key+'.p']['mean']:.4f}, sd {sdp:.4f})",
            "within 3 MC SE", zp <= 3, f"{zp:.1f} SE")
    exact = json.load(open(f"{t772}/score_{rd}.json"))["restart"]["all"]
    for nm, key in (("page", "restart_page"), ("class", "restart_class")):
        got = RP[f"{rd}.{nm}"]
        want = exact[nm]["interval"]
        add(f"{nm} interval, T772's seed 772 and rank rule on my units", rd, f"{want[0]:.4f} to {want[1]:.4f}",
            f"{got[0]:.4f} to {got[1]:.4f}", "exact to 1e-9", all(abs(a - b) < 1e-9 for a, b in zip(got, want)))
    for nm, key in (("page", "restart_page"), ("class", "restart_class")):
        add(f"{nm} E, exact vs T772 score json", rd, f"{exact[nm]['expected']:.10f}", f"{S[rd][key]['E']:.10f}",
            "exact to 1e-9", abs(exact[nm]["expected"] - S[rd][key]["E"]) < 1e-9)
with open(f"{out}/checks.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader(); w.writerows(rows)
print(sum(r["status"] == "FAIL" for r in rows), "fail of", len(rows))
for r in rows:
    if r["status"] == "FAIL" or "interval top" in r["check"]:
        print(r)
