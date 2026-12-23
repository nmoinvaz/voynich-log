#!/usr/bin/env python3
"""T1048: independent recount of T793's first-usable-gap agreement.

Standard library only. No import of any project script.
usage: t1048_recount.py DLDIR ZLDIR OUTDIR READING   (READING = A or B)
"""
import csv
import os
import re
import sys

EDITIONS = [
    ("ZL3b", "ivtff/ZL3b-n.txt"),
    ("ZL1b", "zl/ZL_ivtff_1b.txt"),
    ("ZL1c", "zl/ZL_ivtff_1c.txt"),
    ("ZL1r", "zl/ZL_ivtff_1r.txt"),
    ("ZL2b", "zl/ZL_ivtff_2b.txt"),
    ("ZL3a", "zl/ZL3a-n.txt"),
    ("IT2a", "ivtff/IT2a-n.txt"),
    ("CD2a", "ivtff/CD2a-n.txt"),
    ("RF1b-e", "ivtff/RF1b-e.txt"),
    ("RF1b-er", "ivtff/RF1b-er.txt"),
    ("FG2a", "ivtff/FG2a-n.txt"),
    ("GC2a", "ivtff/GC2a-n.txt"),
    ("VT0e", "ivtff/VT0e-n.txt"),
]

# Convention switches. Reading A is the plain text of the plan; B is filled in by
# reading the reviewed code (see README).
READINGS = {
    "A": {},
}

LOCUS = re.compile(r"^<(f[0-9]+[rv][0-9]*)\.([0-9]+)([a-z]*),([^>]*)>\s*(.*)$")
GAP, TILDE = "\x01", "\x02"


def clean(text, conv):
    """Markup-free line text with gap marks as single control characters."""
    text = re.sub(r"<![^>]*>", "", text)
    text = text.replace("<->", GAP).replace("<~>", TILDE)
    text = re.sub(r"<[^>]*>", "", text)
    text = re.sub(r"\[([^:\]]*)(?::[^\]]*)*\]", r"\1", text)
    text = text.replace("{", "").replace("}", "")
    return text.strip()


def tokens(text):
    """List of ('W', word) and ('M', mark) in order."""
    out, cur = [], ""
    for ch in text:
        if ch in ".,":
            if cur:
                out.append(("W", cur))
            cur = ""
        elif ch in (GAP, TILDE):
            if cur:
                out.append(("W", cur))
            cur = ""
            out.append(("M", ch))
        elif ch.isspace():
            if cur:
                out.append(("W", cur))
            cur = ""
        else:
            cur += ch
    if cur:
        out.append(("W", cur))
    return out


def first_usable_gap(raw, conv):
    """Word offset of the first literal gap with a word on each side, else None."""
    toks = tokens(clean(raw, conv))
    n_words = sum(1 for k, _ in toks if k == "W")
    seen = 0
    for k, v in toks:
        if k == "W":
            seen += 1
        elif v == GAP and 0 < seen < n_words:
            return seen
    return None


def has_gap(raw):
    return "<->" in re.sub(r"<![^>]*>", "", raw)


def load(path):
    """dict[(panel, line)] = record, P loci only."""
    recs = {}
    with open(path, encoding="latin-1") as f:
        for no, line in enumerate(f, 1):
            line = line.rstrip("\n")
            if line.startswith("#"):
                continue
            m = LOCUS.match(line)
            if not m:
                continue
            panel, num, suffix, typ, text = m.groups()
            if len(typ) < 2 or typ[1] != "P" or suffix:
                continue
            recs[(panel, int(num))] = {
                "type": typ, "raw": text, "lineno": no,
            }
    return recs


def pairs_of(recs, conv):
    out = []
    for (panel, n), r in sorted(recs.items()):
        lo = recs.get((panel, n + 1))
        if lo is None:
            continue
        if lo["type"][0] in "@*":
            continue
        if first_usable_gap(r["raw"], conv) is None:
            continue
        if first_usable_gap(lo["raw"], conv) is None:
            continue
        out.append(((panel, n), (panel, n + 1)))
    return out


def classify(pair, ref, ed, conv):
    members = []
    for key in pair:
        if key not in ed:
            return "Missing", key
        members.append(key)
    for key in members:
        g = first_usable_gap(ed[key]["raw"], conv)
        if g is None:
            return "Lost", key
    for key in members:
        if first_usable_gap(ed[key]["raw"], conv) != first_usable_gap(ref[key]["raw"], conv):
            return "Moved", key
    return "Same", None


# ---------------------------------------------------------------- reading B
# Conventions of the reviewed pipeline, written here from its behavior:
# readable-word loader (pairs), literal-gap slot offsets (parse), reference readable slots.
LOC_B = re.compile(r"^<(f\w+)\.(\d+),([^>]+)>\s*(.*)")
PTYPE_B = re.compile(r"[@+*=~&/!]?P\w?")
HEAD_B = re.compile(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])")
LOC_L = re.compile(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)")
READABLE = re.compile("[a-z]+")
VAR = {"lang_gate": True, "markers": True, "label_skip": True, "direct": False}


def slot_offsets_B(raw):
    """Offsets of literal gaps with 0 < words-left < words, T442 clean-up, tilde splits words."""
    t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", raw)
    t = re.sub(r"<!.*?>|<@[^>]*>", "", t)
    t = re.sub(r"\{([^}]*)\}", r"\1", t)
    words, marks = 0, []
    parts = re.split(r"(<[-~]>)", t)
    allwords = []
    for part in parts:
        if re.fullmatch(r"<[-~]>", part):
            marks.append((words, part))
        else:
            for w in re.split("[.,]", re.sub(r"<[^>]*>|\s", "", part)):
                if w:
                    words += 1
    return [i for i, m in marks if 0 < i < words and m == "<->"], len([1 for i, m in marks if m == "<->"]), words


def load_B(lines):
    """(P records for edition comparison, readable-line list for the pair set)."""
    lang, P, recs = {}, {}, []
    for no, raw in enumerate(lines, 1):
        raw = raw.rstrip("\n")
        h = HEAD_B.match(raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = LOC_B.match(raw)
        if m and PTYPE_B.fullmatch(m[3]):
            offs, nmarks, nwords = slot_offsets_B(m[4])
            P[(m[1], int(m[2]))] = {"raw": m[4], "offs": offs, "nmarks": nmarks, "lineno": no, "type": m[3]}
        m = LOC_L.match(raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".GAP.")
        start, end = "<%>" in t or m[3] == "@", "<$>" in t
        if not VAR["markers"]:
            start, end = m[3] in ("@", "*"), m[3] == "="
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        nws, gflags, idx, cut_mark, g, pos, mk = 0, [], [], [], False, 0, -1
        last = None
        for x in t.split("."):
            if x == "GAP":
                mk += 1
                last = mk
                g = True
            elif READABLE.fullmatch(x):
                nws += 1
                gflags.append(g and nws > 1)
                cut_mark.append(last if (g and nws > 1) else None)
                idx.append(pos)
                g, last = False, None
                pos += 1
            elif x.strip():
                pos += 1
        if nws and (lang.get(m[1]) or not VAR["lang_gate"]):
            key = (m[1], int(m[2]))
            offs = P[key]["offs"] if key in P else []
            first_cut = None
            for f, cm in zip(gflags, cut_mark):
                if f:
                    first_cut = offs[cm] if cm < len(offs) else "mismatch"
                    break
            recs.append({"key": key, "page": m[1], "start": start, "end": end, "idx": idx,
                         "gaps": gflags, "first_cut": first_cut, "first_lit": offs[0] if offs else None, "ngap_tokens": mk + 1,
                         "n_offs": len(offs)})
    return P, recs


def pairs_B(recs):
    out = []
    for a, b in zip(recs, recs[1:]):
        if a["page"] != b["page"] or b["start"] or a["end"]:
            continue
        if not VAR["label_skip"] and a["key"][1] + 1 != b["key"][1]:
            continue
        if any(a["gaps"]) and any(b["gaps"]):
            out.append((a["key"], b["key"]))
    return out


def usable_B(cuts, idx):
    chosen = {}
    for cut in cuts:
        for j, p in enumerate(idx):
            if p >= cut:
                if j:
                    chosen[j] = cut
                break
    return list(chosen.items())


def classify_B(pair, refrecs, ed, ed_has_marks):
    if not ed_has_marks:
        return "Missing", pair[0]
    st = {}
    for key in pair:
        if key not in ed:
            return "Missing", key
        r = refrecs[key]
        if VAR["direct"]:
            trial, want = ed[key]["offs"], r["first_lit"]
        else:
            trial, want = [c for _, c in usable_B(ed[key]["offs"], r["idx"])], r["first_cut"]
        if not trial:
            st[key] = "Lost"
        else:
            st[key] = "Same" if want == trial[0] else "Moved"
    for want in ("Lost", "Moved"):
        for key in pair:
            if st[key] == want:
                return want, key
    return "Same", None


def controls(conv):
    """Synthetic cases with hand-written answers. Returns list of (name, ok)."""
    res = []

    def chk(name, got, want):
        res.append((name, got == want, f"got {got!r} want {want!r}"))

    f = lambda s: first_usable_gap(s, conv)
    chk("plain", f("a.b.c<->d.e"), 3)
    chk("space_drift", f("a.b.c.<->d.e"), 3)
    chk("comma_divides", f("a,b.c<->d"), 3)
    chk("edge_gap_skipped", f("<->a.b<->c.d"), 2)
    chk("end_gap_none", f("a.b<->"), None)
    chk("alt_first", f("[cth:oto]a.b<->c"), 2)
    chk("brace_content", f("{c'y}.b<->c"), 2)
    chk("comment_removed", f("<%>a.b<!@254;><->c"), 2)
    chk("tilde_ignored", f("a<~>b.c"), None)
    chk("two_marks_first", f("a<->b<->c"), 1)
    chk("unreadable_slot", f("a.?.b<->c"), 3)
    chk("numeric_slot", f("a.@221;ta.b<->c"), 3)
    ref = {("f1r", 1): {"raw": "a.b<->c", "type": "@P0"}, ("f1r", 2): {"raw": "a<->b", "type": "+P0"}}
    pair = (("f1r", 1), ("f1r", 2))
    mk = lambda r1, r2, t2="+P0": {("f1r", 1): {"raw": r1, "type": "@P0"}, ("f1r", 2): {"raw": r2, "type": t2}}
    chk("same", classify(pair, ref, mk("a.b<->c", "a<->b"), conv)[0], "Same")
    chk("moved", classify(pair, ref, mk("a.b.c<->d", "a<->b"), conv)[0], "Moved")
    chk("lost", classify(pair, ref, mk("a.b.c", "a<->b"), conv)[0], "Lost")
    chk("missing", classify(pair, ref, {("f1r", 1): {"raw": "a", "type": "@P0"}}, conv)[0], "Missing")
    chk("drift_moved", classify(pair, ref, mk("a.b.c.<->d", "a<->b"), conv)[0], "Moved")
    chk("lost_over_moved", classify(pair, ref, mk("a.b.c<->d", "a.b"), conv)[0], "Lost")
    p = pairs_of(mk("a.b<->c", "x<->y", "*P0"), conv)
    chk("paragraph_start_excluded", p, [])
    p = pairs_of(mk("a.b<->c", "x<->y", "=Pt"), conv)
    chk("last_line_paired", len(p), 1)
    return res


def controls_B():
    res = []

    def chk(name, got, want):
        res.append((name, got == want, f"got {got!r} want {want!r}"))

    hdr = "<f1r>  <! $L=A>"
    P, R = load_B([hdr, "<f1r.1,@P0> a.b<->c.d", "<f1r.2,+P0> a.?.b.c<->d", "<f1r.3,+P0> x<->y<$>",
                   "<f1r.4,*P0> a.b<->c", "<f1r.5,+P0> a.b<->c.d"])
    chk("B_pairs", pairs_B(R), [(("f1r", 1), ("f1r", 2)), (("f1r", 2), ("f1r", 3)), (("f1r", 4), ("f1r", 5))])
    chk("B_end_blocks", (("f1r", 3), ("f1r", 4)) in pairs_B(R), False)
    P2, R2 = load_B([hdr, "<f1r.1,+P0> a.b<->c", "<f1r.2,@P0> a.b<->c", "<f1r.3,+P0> <%>a.b<->c"])
    chk("B_start_blocks", pairs_B(R2), [])
    chk("B_offsets_slots", P[("f1r", 2)]["offs"], [4])
    chk("B_first_cut_ref", R[1]["first_cut"], 4)
    chk("B_unreadable_slot_idx", R[1]["idx"], [0, 2, 3, 4])
    chk("B_usable_map", usable_B([3], [0, 2, 3, 4]), [(2, 3)])
    chk("B_usable_zero_slot", usable_B([0], [0, 2]), [])
    chk("B_usable_collapse", usable_B([1, 2], [0, 2, 3]), [(1, 2)])
    chk("B_tilde_splits_slot", slot_offsets_B("a.b<~>c<->d")[0], [3])
    chk("B_drift_same_slot", slot_offsets_B("a.b.c.<->d")[0], slot_offsets_B("a.b.c<->d")[0])
    chk("B_edge_not_inside", slot_offsets_B("<->a.b")[0], [])
    refrecs = {r["key"]: r for r in R}
    ed = {("f1r", 1): {"offs": [2]}, ("f1r", 2): {"offs": [4]}}
    chk("B_same", classify_B((("f1r", 1), ("f1r", 2)), refrecs, ed, True)[0], "Same")
    ed2 = {("f1r", 1): {"offs": [1]}, ("f1r", 2): {"offs": [4]}}
    chk("B_moved", classify_B((("f1r", 1), ("f1r", 2)), refrecs, ed2, True)[0], "Moved")
    ed3 = {("f1r", 1): {"offs": []}, ("f1r", 2): {"offs": [4]}}
    chk("B_lost", classify_B((("f1r", 1), ("f1r", 2)), refrecs, ed3, True)[0], "Lost")
    chk("B_missing_line", classify_B((("f1r", 1), ("f1r", 2)), refrecs, {("f1r", 1): {"offs": [2]}}, True)[0], "Missing")
    chk("B_no_marks_edition", classify_B((("f1r", 1), ("f1r", 2)), refrecs, ed, False)[0], "Missing")
    return res


PATHS = {}


def main_B(dl, zl, out, paths):
    PATHS.update({k: os.path.relpath(v, dl) for k, v in paths.items()})
    ctl = controls_B()
    with open(os.path.join(out, "controls.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["control", "ok", "detail"])
        for r in ctl:
            w.writerow([r[0], int(r[1]), r[2]])
    if not all(r[1] for r in ctl):
        print("CONTROL FAILED:", [r[0] for r in ctl if not r[1]])
        sys.exit(2)
    texts = {}
    for name, _ in EDITIONS:
        with open(paths[name], encoding="utf-8", errors="replace") as f:
            texts[name] = f.readlines()
    variants = [("B", {}), ("B-numeric-adjacent", {"label_skip": False}),
                ("B-type-letter-paragraphs", {"markers": False}),
                ("B-no-language-gate", {"lang_gate": False}),
                ("B-direct-slot-compare", {"direct": True})]
    sens = []
    for vname, over in variants:
        VAR.update({"lang_gate": True, "markers": True, "label_skip": True, "direct": False})
        VAR.update(over)
        res = compute_B(texts)
        for r in res[0]:
            if r[0] in ("ZL1b", "ZL1r", "IT2a", "CD2a", "RF1b-e"):
                sens.append([vname] + r)
        if vname == "B":
            main_res = res
    VAR.update({"lang_gate": True, "markers": True, "label_skip": True, "direct": False})
    with open(os.path.join(out, "sensitivity.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["variant", "edition", "pairs", "same", "moved", "lost", "missing", "changed", "changed_pct"])
        w.writerows(sens)
    rows, detail, zl_gap_lines, it_marked, pairs, eds, bad = main_res
    write_outputs(out, rows, detail, zl_gap_lines, it_marked, pairs, eds, bad)


def compute_B(texts):
    eds, recs = {}, {}
    for name, _ in EDITIONS:
        eds[name], recs[name] = load_B(texts[name])
    ref, refl = eds["ZL3b"], recs["ZL3b"]
    refrecs = {r["key"]: r for r in refl}
    pairs = pairs_B(refl)
    bad = [r["key"] for r in refl if r["ngap_tokens"] != r["n_offs"] and any(r["gaps"])]
    zl_gap_lines = sorted(k for k, r in ref.items() if r["nmarks"] > 0 or "<->" in r["raw"])
    it = eds["IT2a"]
    it_marked = [k for k in zl_gap_lines if k in it and "<->" in it[k]["raw"]]
    rows, detail = [], []
    for name, _ in EDITIONS:
        ed = eds[name]
        has = any("<->" in r["raw"] for r in ed.values())
        cnt = {"Same": 0, "Moved": 0, "Lost": 0, "Missing": 0}
        for pair in pairs:
            c, key = classify_B(pair, refrecs, ed, has)
            cnt[c] += 1
            if c != "Same":
                where = ed.get(key, {}).get("lineno", "") if key else ""
                detail.append([name, f"{pair[0][0]}.{pair[0][1]}", f"{pair[1][0]}.{pair[1][1]}", c,
                               f"{key[0]}.{key[1]}" if key else "",
                               PATHS[name] + ":" + str(where)])
        changed = cnt["Moved"] + cnt["Lost"]
        rows.append([name, len(pairs), cnt["Same"], cnt["Moved"], cnt["Lost"], cnt["Missing"], changed,
                     f"{100 * changed / len(pairs):.2f}"])
    return rows, detail, zl_gap_lines, it_marked, pairs, eds, bad


def write_outputs(out, rows, detail, zl_gap_lines, it_marked, pairs, eds, bad=()):
    def table(name, header, data):
        with open(os.path.join(out, name), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(data)

    table("counts.csv", ["edition", "pairs", "same", "moved", "lost", "missing", "changed", "changed_pct"], rows)
    table("cases.csv", ["edition", "upper", "lower", "class", "member", "file_line"], detail)
    im = set(it_marked)
    table("lines.csv", ["panel", "line", "zl3b_gap_line", "it2a_gap_line"],
          [[k[0], k[1], 1, int(k in im)] for k in zl_gap_lines])
    z = eds["ZL3b"]
    table("pairs.csv", ["upper", "lower", "numeric_adjacent", "upper_file_line", "lower_file_line"],
          [[f"{a[0]}.{a[1]}", f"{b[0]}.{b[1]}", int(a[0] == b[0] and a[1] + 1 == b[1]),
            f"ivtff/ZL3b-n.txt:{z[a]['lineno']}", f"ivtff/ZL3b-n.txt:{z[b]['lineno']}"] for a, b in pairs])
    table("summary.csv", ["item", "value"],
          [["pairs_ZL3b", len(pairs)], ["ZL3b_P_lines_with_gap", len(zl_gap_lines)],
           ["IT2a_marks_on_those", len(im)], ["ref_lines_with_gap_token_count_mismatch", len(bad)]]
          + [[f"P_lines_{n}", len(eds[n])] for n in eds])
    for r in rows:
        print(*r)
    print("pairs", len(pairs), "ZL P gap lines", len(zl_gap_lines), "IT2a on them", len(it_marked), "mismatch", len(bad))


def main():
    dl, zl, out, reading = sys.argv[1:5]
    conv = READINGS.get(reading, {})
    os.makedirs(out, exist_ok=True)
    paths = {}
    for name, rel in EDITIONS:
        base, sub = rel.split("/")
        paths[name] = os.path.join(dl, "ivtff", sub) if base == "ivtff" else os.path.join(zl, sub)
    if reading == "B":
        return main_B(dl, zl, out, paths)
    ctl = controls(conv)
    with open(os.path.join(out, "controls.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["control", "ok", "detail"])
        for r in ctl:
            w.writerow([r[0], int(r[1]), r[2]])
    if not all(r[1] for r in ctl):
        print("CONTROL FAILED:", [r[0] for r in ctl if not r[1]])
        sys.exit(2)
    eds = {n: load(paths[n]) for n, _ in EDITIONS}
    ref = eds["ZL3b"]
    pairs = pairs_of(ref, conv)
    zl_gap_lines = sorted(k for k, r in ref.items() if has_gap(r["raw"]))
    it = eds["IT2a"]
    it_marked = [k for k in zl_gap_lines if k in it and has_gap(it[k]["raw"])]
    rows, detail = [], []
    for name, _ in EDITIONS:
        ed = eds[name]
        cnt = {"Same": 0, "Moved": 0, "Lost": 0, "Missing": 0}
        for pair in pairs:
            c, key = classify(pair, ref, ed, conv)
            cnt[c] += 1
            if c != "Same":
                where = ed.get(key, {}).get("lineno", "") if key else ""
                detail.append([name, f"{pair[0][0]}.{pair[0][1]}", f"{pair[1][0]}.{pair[1][1]}", c,
                               f"{key[0]}.{key[1]}" if key else "",
                               os.path.relpath(paths[name], dl) + ":" + str(where)])
        changed = cnt["Moved"] + cnt["Lost"]
        rows.append([name, len(pairs), cnt["Same"], cnt["Moved"], cnt["Lost"], cnt["Missing"], changed,
                     f"{100 * changed / len(pairs):.2f}"])
    write_outputs(out, rows, detail, zl_gap_lines, it_marked, pairs, eds)


main()
