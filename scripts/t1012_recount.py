"""Independent recount of the T950 census (issue #615)."""
import argparse
import csv
import ctypes
import hashlib
import os
import re
import sys

# Plan defaults, with the reviewed reader's convention on the last three tag, brace and space steps.
DEFAULTS = {
    "page": "numeric",      # numeric | all
    "alt": "first",         # first | last
    "angle": "break",       # break | join   (<-> and <~>)
    "comma": "break",       # break | join
    "brace": "pairs",       # pairs | every | raw
    "othertag": "drop",     # drop | keep
    "space": "drop",        # drop | ends
    "tokcount": "before",   # before | after   (deleting ? marks)
    "apos": "keep",         # keep | strip
    "high": "keep",         # keep | decode
}
SHA = {
    "IT2a-n.txt": "7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
    "VT0e-n.txt": "e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426",
}
LOCUS = re.compile(r"<([^.<>,]+)\.(\d+),([^<>]+)>(.*)")
NUMERIC = re.compile(r"f\d+[rv]\d?")
PLAIN = re.compile(r"[a-zA-Z]+")


def below_normal():
    if os.name == "nt":
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass.argtypes = [ctypes.c_void_p, ctypes.c_uint32]
        k.SetPriorityClass(k.GetCurrentProcess(), 0x4000)
    else:
        os.nice(10)


def tokens(text, opt):
    text = re.sub(r"<![^>]*>", "", text)
    text = re.sub(r"<->|<~>", "." if opt["angle"] == "break" else "", text)
    text = re.sub(r"<%>|<\$>|<@[^>]*>", "", text)
    if opt["othertag"] == "drop":
        text = re.sub(r"<[^>]*>", "", text)

    def choose(m):
        parts = m.group(1).split(":")
        return parts[0] if opt["alt"] == "first" else parts[-1]

    text = re.sub(r"\[([^\]]*)\]", choose, text)
    if opt["brace"] == "pairs":
        text = re.sub(r"\{([^}]*)\}", r"\1", text)
    elif opt["brace"] == "every":
        text = text.replace("{", "").replace("}", "")
    if opt["space"] == "drop":
        text = re.sub(r"\s+", "", text)
    if opt["apos"] == "strip":
        text = text.replace("'", "")
    if opt["high"] == "decode":
        text = re.sub(r"@(\d+);", lambda m: chr(int(m.group(1))), text)
    sep = r"[.,]" if opt["comma"] == "break" else r"\."
    if opt["comma"] == "join":
        text = text.replace(",", "")
    return [t for t in (p.strip() for p in re.split(sep, text)) if t]


def parse(lines, opt):
    records = {}
    for number, line in enumerate(lines, 1):
        if line.startswith("#"):
            continue
        m = LOCUS.match(line.rstrip("\r\n"))
        if not m:
            continue
        page, n, code, text = m.groups()
        if code[1:2] != "P":
            continue
        if opt["page"] == "numeric" and not NUMERIC.fullmatch(page):
            continue
        key = (page, int(n))
        if key in records:
            raise SystemExit("duplicate key %s.%s at line %d" % (page, n, number))
        records[key] = (number, tokens(text.strip(), opt))
    return records


def cuts(toks):
    out, total = set(), 0
    for t in toks[:-1]:
        total += len(t)
        out.add(total)
    return out


def census(it, vt, opt=DEFAULTS):
    shared = sorted(set(it) & set(vt))
    c = dict(shared=len(shared), unmatched=len(set(it) ^ set(vt)), empty=0, plain=0,
             letter_diff=0, moved_cuts=0, plain_unequal=0, one_equal=0, one_unequal=0,
             del_equal=0, del_unequal=0, unresolved=0, marks=0, len_eq_marks=0,
             unequal_it_one_more=0, unequal_all=0)
    cases = []
    for key in shared:
        (i_line, i_toks), (v_line, v_toks) = it[key], vt[key]
        a, b = "".join(i_toks), "".join(v_toks)
        if opt["tokcount"] == "after":
            same_count = len([t for t in i_toks if t.strip("?")]) == len(v_toks)
        else:
            same_count = len(i_toks) == len(v_toks)
        c["unequal_all"] += not same_count
        if not a or not b:
            c["empty"] += 1
        kind = None
        if PLAIN.fullmatch(a) and PLAIN.fullmatch(b):
            c["plain"] += 1
            c["plain_unequal"] += not same_count
            if a.lower() != b.lower():
                c["letter_diff"] += 1
                kind = "letter_diff"
            elif cuts(i_toks) != cuts(v_toks):
                c["moved_cuts"] += 1
                kind = "moved_cuts"
        elif "?" in a and re.fullmatch(r"[a-zA-Z?]+", a) and PLAIN.fullmatch(b):
            low, target = a.lower(), b.lower()
            one = re.fullmatch(low.replace("?", "[a-z]"), target)
            loose = re.fullmatch(low.replace("?", "[a-z]?"), target)
            suffix = "equal" if same_count else "unequal"
            if one:
                c["one_" + suffix] += 1
                kind = "one_letter"
            elif loose and low.replace("?", "") == target:
                c["del_" + suffix] += 1
                kind = "deletion_only"
                marks = low.count("?")
                c["marks"] += marks
                c["len_eq_marks"] += len(low) - len(target) == marks
                c["unequal_it_one_more"] += len(i_toks) - len(v_toks) == 1
            else:
                c["unresolved"] += 1
                kind = "unresolved"
        else:
            c["unresolved"] += 1
            kind = "nonplain_other"
        if kind:
            cases.append(dict(kind=kind, page=key[0], line=key[1],
                              it="IT2a-n.txt:%d" % i_line, vt="VT0e-n.txt:%d" % v_line,
                              marks=a.count("?"), it_tokens=len(i_toks),
                              vt_tokens=len(v_toks)))
    c["coverage"] = "%.2f" % (100.0 * c["plain"] / len(shared)) if shared else "0.00"
    return c, cases


EXPECTED = [
    ("shared", 4118), ("unmatched", 0), ("empty", 0), ("plain", 4051), ("coverage", "98.37"),
    ("letter_diff", 0), ("moved_cuts", 0), ("plain_unequal", 0), ("one_equal", 0),
    ("one_unequal", 0), ("del_equal", 62), ("del_unequal", 5), ("unresolved", 0),
    ("marks", 129), ("len_eq_marks", 67), ("unequal_it_one_more", 5), ("unequal_all", 5),
]


def fixtures():
    o = DEFAULTS

    def run(x, y):
        head = "<f1r.1,@P0>"
        return census(parse([head + x], o), parse([head + y], o))[0]

    tests = [
        ("case", run("Ab.cd", "ab.CD"), "letter_diff", 0),
        ("separator kind", run("ab.cd", "ab,cd"), "moved_cuts", 0),
        ("drawing gap", run("ab<->cd<~>e", "ab.cd.e"), "moved_cuts", 0),
        ("alternative", run("a[b:c]d", "abd"), "letter_diff", 0),
        ("brace", run("a{bc}<!x>d<%><$>", "abcd"), "letter_diff", 0),
        ("cut move", run("ab.cd", "abc.d"), "moved_cuts", 1),
        ("letter edit", run("ab.cd", "abce"), "letter_diff", 1),
        ("dropped letter", run("abcd", "abd"), "letter_diff", 1),
        ("one per mark", run("a?c", "abc"), "one_equal", 1),
        ("deleted mark", run("a?.c", "ac"), "del_unequal", 1),
        ("unresolved", run("a?c", "xy"), "unresolved", 1),
        ("high code", run("a@152;c", "abc"), "plain", 0),
    ]
    head = "<f1r.1,@P0>"
    out = [(name, c[k], want) for name, c, k, want in tests]
    out.append(("label skipped", len(parse(["<f1r.1,@L0>ab"], o)), 0))
    out.append(("rosette skipped", len(parse(["<fRos.1,@P0>ab"], o)), 0))
    try:
        parse([head + "ab", head + "cd"], o)
        out.append(("duplicate key", "kept", "stopped"))
    except SystemExit:
        out.append(("duplicate key", "stopped", "stopped"))
    return out


def dropped_letter(it, vt):
    for key in sorted(set(it) & set(vt)):
        a, b = it[key][1], vt[key][1]
        if PLAIN.fullmatch("".join(a)) and PLAIN.fullmatch("".join(b)) and len(b[0]) > 1:
            mutated = dict(vt)
            mutated[key] = (vt[key][0], [b[0][1:]] + b[1:])
            return census(it, mutated)[0]["letter_diff"]


def load(data):
    out = {}
    for name, want in SHA.items():
        with open(os.path.join(data, name), "rb") as f:
            raw = f.read()
        got = hashlib.sha256(raw).hexdigest()
        if got != want:
            raise SystemExit("digest mismatch for " + name)
        out[name] = raw.decode("ascii", "replace").splitlines()
    return out


def write(path, rows, fields):
    with open(path, "w", newline="", encoding="ascii") as f:
        w = csv.DictWriter(f, fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out")
    args = ap.parse_args()
    below_normal()
    files = load(args.data)
    it, vt = (parse(files[n], DEFAULTS) for n in SHA)
    c, cases = census(it, vt)
    os.makedirs(args.out, exist_ok=True)
    checks = [dict(check="fixture " + n, expected=w, got=g, verdict="pass" if g == w else "fail", failing_case="")
              for n, g, w in fixtures()]
    checks.append(dict(check="dropped letter in one real line", expected=1, got=dropped_letter(it, vt), failing_case=""))
    checks[-1]["verdict"] = "pass" if checks[-1]["got"] == 1 else "fail"
    wrong_kind = {"letter_diff": ("letter_diff",), "moved_cuts": ("moved_cuts",),
                  "one_equal": ("one_letter",), "one_unequal": ("one_letter",),
                  "unresolved": ("unresolved", "nonplain_other")}
    for name, want in EXPECTED:
        bad = ""
        if c[name] != want:
            bad = ";".join("%s %s" % (x["it"], x["vt"]) for x in cases
                           if x["kind"] in wrong_kind.get(name, ()))
        checks.append(dict(check=name, expected=want, got=c[name],
                           verdict="pass" if c[name] == want else "fail", failing_case=bad))
    write(os.path.join(args.out, "checks.csv"), checks,
          ["check", "expected", "got", "verdict", "failing_case"])
    write(os.path.join(args.out, "cases.csv"), cases,
          ["kind", "page", "line", "it", "vt", "marks", "it_tokens", "vt_tokens"])
    failed = [x["check"] for x in checks if x["verdict"] != "pass"]
    print("records", len(it), len(vt))
    print(c)
    print("failed:", failed)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
