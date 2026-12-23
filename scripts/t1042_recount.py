import sys, os, re, gzip, hashlib, csv, io

def lower_priority():
    try:
        import ctypes
        ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x4000)
    except Exception:
        pass

PAGES = ("f49v", "f76r")
EDS = [("E3", "interln16e3s.evt.gz", "87aa0aef4ab4a21b92e49d1a70e5b6bf58144bacdd45ff078b03317767a06456"),
       ("E4", "text16e4.evt.gz", "e9655b4ed9825776444cedb195aceef32504982379494d288e88115ff39346c3"),
       ("E5", "text16e5.evt.gz", "81dd01e5ddb96fca4c09a0bb406bd0672938d1b0c9ea4a6ff23c17f8ed3c07c1"),
       ("E6", "text16e6.evt.gz", "d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da")]

# reference values from results/t948/README.md
REF = {"f49v": dict(pos=26, plain=20, comp=16, agree=14), "f76r": dict(pos=9, plain=9, comp=9, agree=9)}
REF_ED = {"E3": (26, 22), "E4": (25, 23), "E5": (25, 23), "E6": (25, 23)}

# convention switches; the blind pass (plan.md) uses these defaults
CONF = dict(il_high_unit=True, il_ws_removed=False, il_trail_all=False, il_dot_unreadable=True,
            il_eq_unreadable=False, zl_sep_concat=False, zl_lig_braces=False, zl_tags=False)

# ---------- readers ----------
HIGH = re.compile(r"@(\d+);")

def zl_units(text):
    t = re.sub(r"<![^>]*>", "", text)
    if CONF["zl_tags"]:
        t = re.sub(r"<@[^>]*>", "", t)
    t = t.rstrip()
    t = re.sub(r"\[([^:\]]*):[^\]]*\]", r"\1", t)
    if CONF["zl_lig_braces"]:
        t = re.sub(r"\{([^}]*)\}", r"\1", t)
    units = []
    i = 0
    while i < len(t):
        m = HIGH.match(t, i)
        if m:
            units.append("@" + m.group(1)); i = m.end(); continue
        units.append(t[i]); i += 1
    return units

def il_units(text):
    t = text.rstrip()
    if CONF["il_high_unit"]:
        t = re.sub(r"\{&(\d+)\}", lambda m: "\x01" + m.group(1) + "\x02", t)
    t = re.sub(r"\{[^}]*\}", "", t)
    t = t.replace("!", "")
    if CONF["il_ws_removed"]:
        t = "".join(t.split())
    if CONF["il_trail_all"]:
        t = t.rstrip("-=")
    elif t.endswith("=") or t.endswith("-"):
        t = t[:-1]
    units = []
    i = 0
    while i < len(t):
        if t[i] == "\x01":
            j = t.index("\x02", i)
            units.append("@" + t[i + 1:j]); i = j + 1; continue
        units.append(t[i]); i += 1
    return units

def classify(units):
    if units is None:
        return "absent", ""
    if len(units) == 0:
        return "unreadable", ""
    bad = ("?", "%", "*", "-") + ((".", ",") if CONF["il_dot_unreadable"] else ()) + (("=",) if CONF["il_eq_unreadable"] else ())
    if any(u in bad for u in units):
        return "unreadable", "".join(units)
    if not CONF["il_dot_unreadable"]:
        units = [u for u in units if u not in (".", ",")]
        if not units:
            return "unreadable", ""
    if len(units) > 1:
        return "multi", "".join(units)
    u = units[0]
    if u.startswith("@"):
        return "high", u
    if len(u) == 1 and "a" <= u <= "z":
        return "plain", u
    return "other", u

def read_zl(path):
    recs = {}
    order = []
    page = None
    with open(path, encoding="utf-8", errors="replace") as f:
        for n, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if not line.startswith("<") or line.startswith("<!"):
                continue
            m = re.match(r"<(f\d+[rv]\d?)>", line)
            if m:
                page = m.group(1); continue
            m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([^>]*)>\s*(.*)$", line)
            if m:
                pg, num, loc, txt = m.groups()
                order.append((pg, int(num), loc, txt, n))
    return order

def zl_positions(order):
    out = {}
    byp = {}
    for pg, num, loc, txt, n in order:
        byp.setdefault(pg, []).append((num, loc, txt, n))
    for pg in PAGES:
        recs = byp[pg]
        pord = 0
        pordinal = {}
        for num, loc, txt, n in recs:
            if loc[1:].startswith("P"):
                pord += 1
                pordinal[num] = pord
        pos = []
        for i, (num, loc, txt, n) in enumerate(recs):
            if loc[1:] == "L0" and i + 1 < len(recs) and recs[i + 1][1] == "=P0":
                key = pordinal[recs[i + 1][0]]
                zu = zl_units(txt)
                if CONF["zl_sep_concat"]:
                    zu = [u for u in zu if u not in (".", ",")]
                cls, val = classify(zu)
                pos.append(dict(page=pg, zl_line=n, zl_num=num, p_num=recs[i + 1][0], key=key, zl_cls=cls, zl=val, raw=txt.strip()))
        out[pg] = pos
    return out

def read_il(path):
    recs = {}
    allkeys = {}
    with gzip.open(path, "rt", encoding="latin-1") as f:
        for n, line in enumerate(f, 1):
            m = re.match(r"<(f49v|f76r)\.L\.(\d+);(\w)>\s*(.*)$", line.rstrip("\n"))
            if not m:
                continue
            pg, k, w, txt = m.groups()
            recs.setdefault((pg, int(k), w), []).append((n, txt))
    return recs

def il_class(recs, pg, key, w):
    r = recs.get((pg, key, w))
    if not r:
        return "absent", "", 0
    if len(r) > 1:
        return "ambiguous", "", r[0][0]
    cls, val = classify(il_units(r[0][1]))
    return cls, val, r[0][0]

def score(zlpos, recs, w, shift=0):
    res = {}
    rows = []
    for pg in PAGES:
        c = dict(pos=0, plain=0, comp=0, agree=0, lit_n=0, lit_eq=0, cls={})
        for p in zlpos[pg]:
            cls, val, iln = il_class(recs, pg, p["key"] + shift, w)
            c["pos"] += 1
            c["cls"][cls] = c["cls"].get(cls, 0) + 1
            if p["zl_cls"] == "plain":
                c["plain"] += 1
                if cls == "plain":
                    c["comp"] += 1
                    if val == p["zl"]:
                        c["agree"] += 1
            if p["zl_cls"] in ("plain", "high", "other") and cls in ("plain", "high", "other"):
                c["lit_n"] += 1
                if val == p["zl"]:
                    c["lit_eq"] += 1
            rows.append((pg, p, cls, val, iln))
        res[pg] = c
    return res, rows

def selftest():
    cases = [("e", "plain", "e"), ("{4-}*!!!!!!!=", "unreadable", "*"), ("s!!!!!!=", "plain", "s"),
             ("*{&140}=", "unreadable", ""), ("{&140}=", "high", "@140"), ("%=", "unreadable", ""),
             ("?=", "unreadable", ""), ("o.y=", "unreadable", ""), ("R=", "other", "R"), ("oy=", "multi", "oy"),
             ("{1-}o{small}=", "plain", "o"), ("!!=", "unreadable", "")]
    bad = []
    for txt, cls, val in cases:
        c, v = classify(il_units(txt))
        if txt.startswith("*{&140}"):
            if c != "unreadable":
                bad.append((txt, c, v))
            continue
        if (c, v if c != "unreadable" else val) != (cls, val):
            if not (c == cls and cls == "unreadable"):
                bad.append((txt, c, v))
    c, v = classify(zl_units("@164;")); 
    if (c, v) != ("high", "@164"): bad.append(("@164;", c, v))
    c, v = classify(zl_units("[s:r] <!x>")); 
    if (c, v) != ("plain", "s"): bad.append(("[s:r]", c, v))
    return bad

def main():
    lower_priority()
    out = sys.argv[1]
    data = sys.argv[2]
    sub = sys.argv[3] if len(sys.argv) > 3 else None
    os.makedirs(out, exist_ok=True)
    L = []  # checks rows
    def chk(name, page, exp, obs, where=""):
        L.append((name, page, exp, obs, "pass" if str(exp) == str(obs) else "FAIL", where))
    zlpath = os.path.join(data, "ivtff", "ZL3b-n.txt")
    zlorder = read_zl(zlpath)
    zlpos = zl_positions(zlorder)
    for name, fn, h in EDS:
        got = hashlib.sha256(open(os.path.join(data, "t1042_e", fn), "rb").read()).hexdigest()
        chk("hash " + name, "", h, got)
    got = hashlib.sha256(open(zlpath, "rb").read()).hexdigest()
    chk("hash ZL3b (digest listed in results/t948/hashes.csv)", "", "bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc", got)
    bad = selftest()
    chk("classifier self-test failures", "", 0, len(bad), "; ".join(map(str, bad)))
    ed = {}
    for name, fn, h in EDS:
        ed[name] = read_il(os.path.join(data, "t1042_e", fn))
    # ZL inventory
    for pg in PAGES:
        chk("positions", pg, REF[pg]["pos"], len(zlpos[pg]))
    # E6 F
    res, rows = score(zlpos, ed["E6"], "F")
    for pg in PAGES:
        r = res[pg]
        for q in ("plain", "comp", "agree"):
            chk(q, pg, REF[pg][q], r[q])
    pc = sum(res[p]["comp"] for p in PAGES); pa = sum(res[p]["agree"] for p in PAGES); pp = sum(res[p]["plain"] for p in PAGES)
    chk("plain pooled", "both", 29, pp); chk("comparable pooled", "both", 25, pc); chk("agree pooled", "both", 23, pa)
    for pg in PAGES:
        r = res[pg]
        chk("coverage >= 80% (integers)", pg, "True", r["comp"] * 5 >= r["plain"] * 4)
    chk("pooled agreement >= 90% (integers)", "both", "True", pa * 10 >= pc * 9)
    # differences and omissions
    diffs = [(pg, p["key"], p["zl"], val, p["zl_line"], iln) for pg, p, cls, val, iln in rows
             if p["zl_cls"] == "plain" and cls == "plain" and val != p["zl"]]
    omit = [(pg, p["key"], p["zl"], p["zl_line"], iln) for pg, p, cls, val, iln in rows
            if p["zl_cls"] == "plain" and cls != "plain"]
    chk("differences", "both", "f49v:3:r>s;f49v:8:s>r",
        ";".join(f"{a}:{b}:{c}>{d}" for a, b, c, d, e, f in diffs))
    chk("omitted plain signs (ZL e, F *)", "both", 4, sum(1 for o in omit if o[2] == "e"))
    chk("omitted plain signs total", "both", 4, len(omit))
    chk("omitted plain F units", "both", "*;*;*;*",
        ";".join(il_class(ed["E6"], o[0], o[1], "F")[1] for o in omit))
    lit_n = sum(res[p]["lit_n"] for p in PAGES); lit_e = sum(res[p]["lit_eq"] for p in PAGES)
    chk("literal count E6 F", "both", "23/27", f"{lit_e}/{lit_n}")
    # editions
    for name, fn, h in EDS:
        r2, _ = score(zlpos, ed[name], "F")
        c = sum(r2[p]["comp"] for p in PAGES); a = sum(r2[p]["agree"] for p in PAGES)
        chk(f"{name} F comparable/exact", "both", "%d/%d" % REF_ED[name], f"{c}/{a}")
    # extras: historical F keys outside the frozen keys
    keys = {pg: {p["key"] for p in zlpos[pg]} for pg in PAGES}
    ex = [(name, pg, k) for name in ed for (pg, k, w) in ed[name] if k not in keys[pg]]
    chk("extra historical keys", "both", 0, len(ex), ";".join(map(str, sorted(set(ex)))))
    # shift control
    rs, _ = score(zlpos, ed["E6"], "F", shift=1)
    sc = sum(rs[p]["comp"] for p in PAGES); sa = sum(rs[p]["agree"] for p in PAGES)
    chk("shift +1 control differs from true counts", "both", "True", (sc, sa) != (pc, pa), f"shifted comparable/agree {sc}/{sa}")
    chk("shift +1 control agreement below 90%", "both", "True", not (sa * 10 >= sc * 9) if sc else True, f"{sa}/{sc}")
    # write tables
    def w(name, header, rows_):
        with open(os.path.join(out, name), "w", newline="\n", encoding="utf-8") as f:
            cw = csv.writer(f, lineterminator="\n"); cw.writerow(header); cw.writerows(rows_)
    w("checks.csv", ["check", "page", "expected_T948", "observed", "status", "case"], L)
    prow = []
    for pg, p, cls, val, iln in rows:
        prow.append([pg, p["key"], f"ZL3b-n.txt:{p['zl_line']}", p["raw"], p["zl_cls"], p["zl"],
                     f"text16e6.evt:{iln}" if iln else "", cls, val,
                     "agree" if p["zl_cls"] == "plain" and cls == "plain" and val == p["zl"] else
                     ("differ" if p["zl_cls"] == "plain" and cls == "plain" else "not comparable")])
    w("positions.csv", ["page", "key", "zl_locus", "zl_raw", "zl_class", "zl_sign", "e6f_locus", "e6f_class", "e6f_sign", "status"], prow)
    srows = []
    for name, fn, h in EDS:
        wits = sorted({k[2] for k in ed[name]})
        for wt in wits:
            r2, _ = score(zlpos, ed[name], wt)
            for pg in PAGES:
                r = r2[pg]
                srows.append([name, wt, pg, r["pos"], r["plain"], r["comp"], r["agree"],
                              ";".join(f"{k}={v}" for k, v in sorted(r["cls"].items()))])
    w("witnesses.csv", ["edition", "witness", "page", "positions", "zl_plain", "comparable", "agree", "classes"], srows)
    nfail = sum(1 for r in L if r[4] == "FAIL")
    verdict = "supported" if nfail == 0 else "refuted-or-check-failed"
    with open(os.path.join(out, "verdict.txt"), "w", newline="\n") as f:
        f.write(f"{verdict} fails={nfail} checks={len(L)}\n")
    print(verdict, nfail, len(L))

if __name__ == "__main__":
    main()
