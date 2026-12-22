"""T801: do the paragraph-flagged producers read IT2a's own paragraph marks? Plan: results/t801/plan.md.

Usage: t801_audit.py REPO BIBLES SCRIPTS DL OUTDIR
Calls each producer's own loaders (no gate, no score) on the file its IT2a arm opens, logs every file opened,
and compares the producer's line roles with T794's IT2a roles (results/t794/lines.csv).
numpy is stubbed: none of the loaders touch it, and the sprite has no numpy.
"""
import builtins
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path
from unittest import mock

sys.modules["numpy"] = mock.MagicMock()
ARGS = sys.argv[:]
REPO, SCRIPTS, DL, OUT = Path(ARGS[1]), Path(ARGS[3]), Path(ARGS[4]), Path(ARGS[5])
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))


def boot():
    sys.argv = ARGS[:5] + [str(OUT), "audit"]


boot()
import t385_common as T385  # noqa: E402
import t418a_recto_head as T418  # noqa: E402
import t625_cycle  # noqa: E402,F401
import t658_pairs  # noqa: E402
import t658_screen as T658S  # noqa: E402
import t705_break as T705  # noqa: E402
import t707_position as T707  # noqa: E402
import t760_heads as T760  # noqa: E402
import t767_head as T767  # noqa: E402
import t774_jump as T774  # noqa: E402
import t775_q as T775  # noqa: E402
import t794_paragraphs as T794  # noqa: E402
import nulls_hapax_confirm as NHC  # noqa: E402

sys.argv = ARGS
PATH = REPO / "voynich_20261028/data/IT2a-n.txt"
PATH_DL = DL / "ivtff/IT2a-n.txt"
assert PATH.read_bytes() == PATH_DL.read_bytes()
P794 = re.compile(r"^<(f\w+)\.(\d+),([@+*=~&/!-]?)P\w?>\s*(.*)")

OPENED = []
_open = builtins.open
_read_text = Path.read_text


def spy_open(file, *a, **k):
    OPENED.append(str(file))
    return _open(file, *a, **k)


def spy_read_text(self, *a, **k):
    OPENED.append(str(self))
    return _read_text(self, *a, **k)


def watch(fn, *a):
    builtins.open, Path.read_text = spy_open, spy_read_text
    OPENED.clear()
    try:
        res = fn(*a)
    finally:
        builtins.open, Path.read_text = _open, _read_text
    return res, sorted(set(OPENED))


def own_file_only(opened):
    return all(Path(p).resolve() in (PATH.resolve(), PATH_DL.resolve()) for p in opened)


def t794_roles():
    """mode -> locus -> (start, end, at, role) for IT2a, straight from T794's lines.csv."""
    out = defaultdict(dict)
    for r in csv.DictReader(open(ROOT / "results/t794/lines.csv")):
        if r["edition"] == "IT2a-n" and r["role"]:
            out[r["mode"]][r["locus"]] = (int(r["start"]), int(r["end"]), int(r["at"]), r["role"], r["role_check"])
    return out


def t794_layout(mode):
    rows = {}
    for s in PATH.read_text().splitlines():
        m = P794.match(s)
        if m:
            rows[m[1], int(m[2])] = ("<%>" in m[4], "<$>" in m[4], m[3] == "@")
    return T794.Layout(rows, mode)


def fmt(k):
    return f"{k[0]}.{k[1]}"


def lang_map():
    out = {}
    for raw in _open(PATH, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            out[h[1]] = h[2]
    return out


# ---- readers: each returns (read_keys, paragraphs as lists of keys, start flags by key, evidence)

def reader_t385():
    """T625: t385_common.paragraphs."""
    paras, opened = watch(T385.paragraphs, PATH)
    keys = []
    for raw in _open(PATH, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        if [x for x in T385._clean(m[4]).split(".") if re.fullmatch(r"[a-z]+", x)]:
            keys.append((m[1], int(m[2])))
    assert len(keys) == sum(len(p["lines"]) for p in paras)
    out, i = [], 0
    for p in paras:
        out.append(keys[i:i + len(p["lines"])])
        i += len(p["lines"])
    assert all(len({k[0] for k in p}) == 1 and q["page"] == p[0][0] for p, q in zip(out, paras))
    return keys, out, opened, {"sec": [p["sec"] for p in paras]}


def reader_t325(build_owner):
    """T658, T705, T707: lines_from then T.build (explicit start or @, ends ignored, A/B only)."""
    rows, opened = watch(NHC.lines_from, PATH)
    keys = []
    for raw in _open(PATH, encoding="utf-8"):
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),([@+*=~&]?)P\w?>\s*(.*)", raw)
        if not m:
            continue
        t = re.sub(r"\[([^:\]]*)(:[^\]]*)?\]", r"\1", m[4]).replace("<->", ".")
        t = re.sub(r"\{([^}]*)\}", r"\1", re.sub(r"<[^>]*>", "", t)).replace(",", ".")
        if [x for x in t.split(".") if re.fullmatch(r"[a-z]+", x)]:
            keys.append((m[1], int(m[2])))
    assert len(keys) == len(rows) and [k[0] for k in keys] == [r[1] for r in rows]
    hdr = T385.headers(PATH)
    paras, lens = [], []
    for lang in "AB":
        ks = [k for k, r in zip(keys, rows) if r[0] == lang and r[2]]
        ps = build_owner.build(rows, lang, hdr)
        i = 0
        for p in ps:
            paras.append(ks[i:i + len(p["lines"])])
            i += len(p["lines"])
        assert i == len(ks)
    return keys, paras, opened, {"rows": rows}


def reader_marked():
    """T760, T767, T774, T775: H.marked then t418a.paragraphs."""
    rows, opened = watch(T760.marked, PATH)
    lang, keys = {}, []
    for raw in _open(PATH, encoding="utf-8"):
        h = re.match(r"<(f\d+[rv]\d?)>\s.*\$L=([AB])", raw)
        if h:
            lang[h[1]] = h[2]
            continue
        m = re.match(r"<(f\d+[rv]\d?)\.(\d+),[@+*=~&]?P\w?>\s*(.*)", raw)
        if m and lang.get(m[1]):
            keys.append((m[1], int(m[2])))
    assert len(keys) == len(rows) and [(r[0], r[1]) for r in rows] == [(lang[k[0]], k[0]) for k in keys]
    paras = [[keys[i] for i in p] for p in T418.paragraphs(rows)]
    return keys, paras, opened, {"rows": rows}


def roles_of(paras):
    out = {}
    for p in paras:
        for i, k in enumerate(p):
            out[k] = (T794.role(i, len(p)), i + 1)
    return out


def compare(name, mode, keys, paras, lay, ref):
    """Producer roles against T794's IT2a roles; returns summary and per-line differences."""
    mine = roles_of(paras)
    keys = [k for p in paras for k in p]
    read = set(keys)
    langs = lang_map()
    in_scope = {k for k in lay.rows if langs.get(k[0])}
    unread = [k for k in lay.rows if k not in read]
    diff = []
    for k in keys:
        t = ref[mode].get(fmt(k))
        assert t is not None, k
        assert lay.roles[k] == t[3], ("lines.csv disagrees with Layout", k)
        if mine[k][0] != t[3]:
            part = lay.piece[k]
            skipped = [x for x in part if x not in read]
            mypara = next(p for p in paras if k in p)
            if skipped:
                why = "paragraph holds a line the reader skips"
            elif {x for x in part} != set(mypara) and (not skipped):
                why = "paragraph boundary differs"
            else:
                why = "unexplained"
            diff.append((k, mine[k][0], t[3], why, " ".join(map(fmt, skipped))))
    marks = Counter()
    for k in keys:
        s_t794 = lay.rows[k][0] or (mode == "start-only" and lay.rows[k][2])
        s_mine = k == next(p for p in paras if k in p)[0]
        marks["start flag read = IT2a mark" if s_mine == bool(s_t794) or not s_t794 and not s_mine else "start mismatch"] += 1
    vs_zl = Counter(ref[mode][fmt(k)][4] for k in keys)
    return dict(zl_role_changed=vs_zl["changed"], zl_role_missing=vs_zl["missing"], read=len(keys), unread=len(unread), unread_ab=sum(k in in_scope for k in unread),
                diff=len(diff), paragraphs=len(paras)), diff, unread


CITE = {
    "T625": ("t625_cycle.py:80-81 path_of(repo, name) -> t385_common.py:51; reader t385_common.py:25-37",
             "start `<%>` or `@` (t385_common.py:30); ends never read; page change starts a unit (:34); lines without a [a-z]+ word skipped (:32); section S from IT2a's own `$I` (:12-17, t625_cycle.py:81)"),
    "T658": ("t658_pairs.py:357 load(folder / 'IT2a-n.txt') -> t658_screen.py:23-29 -> t644_position.py:25-35 -> nulls_hapax_confirm.py:14-27 -> t325_oddity_screen.py:26-33",
             "start `<%>` or `@` (nulls_hapax_confirm.py:23); ends read but ignored by build; A/B pages only (t325:29); page change (:30)"),
    "T705": ("t705_break.py:29-39 paragraphs; gate :166, score :212 on dl/ivtff/{name}-n.txt -> t644_position.study.roles.lines_from, original.T.build",
             "same reader as T658: start `<%>` or `@`, ends ignored, A/B only; a break is a same-page unit boundary (:40-45)"),
    "T707": ("t707_position.py:33-40 load; readings() :45-47 repo/.../{key}-n.txt -> t636_roles.lines_from, original.T.build",
             "same reader as T658; position bins come from index within the unit (:54-62, edges :58)"),
    "T760": ("t760_heads.py:239-243 prepare -> heads(marked(repo/.../IT2a-n.txt)); marked :52-63; heads :66-73; t418a_recto_head.py:33-41",
             "head = line whose own text holds `<%>` (marked :62, heads :71); `<$>` ends a unit and a page change splits it (t418a:37-39); `@` is not a start; A/B pages only (:61)"),
    "T767": ("t767_head.py:42-55 heads(data('IT2a')), data :172-173; H.marked + t418a.paragraphs; W.loader('written') checked line for line (:44-45)",
             "head needs `<%>` (:49) and a gallows first glyph; units from explicit starts, `<$>` and page change; :207 t705_split reads IT2a with T705's reader"),
    "T774": ("t774_jump.py:27-31 read; units :38; T.data(name) at :93, :95, :111 -> t767_head.py:172-173",
             "same reader as T767; a same-page break is two adjacent units, head must carry `<%>` (:48)"),
    "T775": ("t775_q.py:38-40 units -> J.read (t774_jump.py:27-31); T.data(name) at :228, :275, :285; :267 S.load(path) is T707's reader on IT2a",
             "same reader as T767; a head needs `<%>` (t775_q.py:48)"),
}


def main():
    global PATH
    OUT.mkdir(parents=True, exist_ok=True)
    ref = t794_roles()
    lay = {"explicit": t794_layout("explicit"), "start-only": t794_layout("start-only")}
    ident = dict(
        build_same=(T658S.pos.study.roles.original.T.build is T705.pos.study.roles.original.T.build
                    is T707.original.T.build),
        build_module=T707.original.T.__name__,
        lines_from_same=(T658S.pos.study.roles.lines_from is NHC.lines_from is T705.pos.study.roles.lines_from
                         is T707.lines_from),
        paragraphs_same=(T767.paragraphs is T418.paragraphs is T774.T.paragraphs),
        marked_same=(T774.H is T760 and T767.H is T760),
        data_path=str(T767.data("IT2a")),
    )
    ident["data_path_is_it2a"] = Path(ident["data_path"]).resolve() == PATH.resolve()
    print(ident)
    R = {"t385": reader_t385(), "t325": reader_t325(T707.original.T), "marked": reader_marked()}
    j_rows, j_words, j_paras = watch(T774.read, PATH)[0]
    mk = R["marked"]
    assert j_rows == mk[3]["rows"] and [[mk[0][i] for i in p] for p in j_paras] == mk[1]
    sec = defaultdict(list)
    prod = [
        # item, finding, producer, reader, mode, IT2a call (code reference), unit scope
        ("T625", "F698", "t625_cycle.py", "t385", "start-only", "t625_cycle.py:path_of(repo, name) -> t385_common.paragraphs"),
        ("T658", "F740", "t658_pairs.py", "t325", "start-only", "t658_pairs.py:main load(folder / 'IT2a-n.txt') -> t658_screen.load -> t644_position.load"),
        ("T705", "F788", "t705_break.py", "t325", "start-only", "t705_break.py:paragraphs(dl / 'ivtff' / 'IT2a-n.txt')"),
        ("T707", "F795", "t707_position.py", "t325", "start-only", "t707_position.py:readings() load(repo / .../ 'IT2a-n.txt')"),
        ("T760", "F852", "t760_heads.py", "marked", "explicit", "t760_heads.py:prepare() heads(marked(repo / .../ 'IT2a-n.txt'))"),
        ("T767", "F859", "t767_head.py", "marked", "explicit", "t767_head.py:heads(data('IT2a')) -> H.marked + t418a.paragraphs"),
        ("T774", "F865", "t774_jump.py", "marked", "explicit", "t774_jump.py:read(T.data('IT2a')) -> H.marked + t418a.paragraphs"),
        ("T775", "F867", "t775_q.py", "marked", "explicit", "t775_q.py:units(T.data('IT2a')) -> J.read"),
    ]
    summary, linerows = [], []
    for task, fid, script, rd, mode, call in prod:
        keys, paras, opened, extra = R[rd]
        s, diff, unread = compare(task, mode, keys, paras, lay[mode], ref)
        scope_keys = keys
        if task == "T625":
            scope_keys = {k for p, sc in zip(paras, extra["sec"]) if sc == "S" for k in p}
        sd = [d for d in diff if d[0] in scope_keys]
        why = Counter(d[3] for d in diff)
        summary.append(dict(task=task, finding=fid, script=script, reader=rd, mode=mode, call=CITE[task][0], marks=CITE[task][1],
                            verdict="own marks" if own_file_only(opened) and not sd else "check",
                            opened=";".join(opened), own_file_only=own_file_only(opened),
                            **s, scope_lines=len(scope_keys), diff_in_scope=len(sd),
                            why=json.dumps(dict(why), sort_keys=True)))
        for d in diff:
            linerows.append((task, fid, mode, fmt(d[0]), d[1], d[2], d[3], d[4], int(d[0] in scope_keys)))
    # logged unit counts for the IT2a arm, from unit builders (no score)
    ZL = REPO / "voynich_20261028/data/ZL3b-n.txt"
    PATH = ZL
    zl = {"t325": reader_t325(T707.original.T)[1], "marked": reader_marked()[1], "t385": reader_t385()[1]}
    PATH = REPO / "voynich_20261028/data/IT2a-n.txt"
    overlap = {}
    for rd in ("t385", "t325", "marked"):
        zs = {frozenset(p) for p in zl[rd]}
        its = [frozenset(p) for p in R[rd][1]]
        overlap[rd] = dict(zl_paragraphs=len(zs), it2a_paragraphs=len(its), it2a_same_lines_as_a_zl_paragraph=sum(p in zs for p in its))
    counts = {"exploratory_unit_overlap_with_ZL3b": overlap}
    control = {}
    for rd, mode in (("t385", "start-only"), ("t325", "start-only"), ("marked", "explicit")):
        zr = roles_of(zl[rd])
        common = [k for k in R[rd][0] if k in zr and fmt(k) in ref[mode]]
        control[rd] = dict(lines_compared=len(common), zl_role_differs_from_it2a_marks=sum(zr[k][0] != ref[mode][fmt(k)][3] for k in common))
    counts["control_zl_boundaries_against_it2a_roles"] = control
    counts["T625_sec_S_paragraphs"] = sum(sc == "S" for sc in R["t385"][3]["sec"])
    counts["T658_paragraphs_AB"] = len(R["t325"][1])
    counts["T705_paragraphs_AB"] = len(R["t325"][1])
    # t644_position.load and t707_position.load end in a numpy check (t644:33, t707:40) that the stub cannot run
    build = T707.original.T.build
    rows_, hdr_ = NHC.lines_from(PATH), T385.headers(PATH)
    ps = [(lang, p) for lang in "AB" for p in build(rows_, lang, hdr_)]
    strings = ["".join(map(T658S.classify, [line[0][0] for line in p["lines"]])) for _, p in ps]
    data707 = [(lang, p["sec"] or "?", p["page"], "".join(T658S.classify(line[0][0]) for line in p["lines"])) for lang, p in ps]
    counts["T658_paragraphs"] = len(strings)
    counts["T658_within_links"] = sum(len(x) - 1 for x in strings)
    counts["T658_q_above_ch"] = sum(a == "q" and b == "C" for x in strings for a, b in zip(x, x[1:]))
    counts["T705_breaks"] = len(T705.breaks(T705.paragraphs(PATH)))
    counts["T707_edges"] = {k: len(v) for k, v in T707.edges(data707).items()}
    heads = T760.heads(R["marked"][3]["rows"])
    counts["T760_pages_heads"] = {lg: sum(len(v) for v in heads[lg].values()) for lg in "AB"}
    units = {lg: T760.units(heads[lg]) for lg in "AB"}
    counts["T760_pairs"] = {lg: sum(sum(l) for _, _, l in units[lg]) for lg in "AB"}
    counts["T767_gallows_heads"] = len(T767.heads(PATH))
    counts["T774_units"] = len(T774.units(PATH)[0])
    counts["T775_units"] = len(T775.units(PATH)[0])
    (OUT / "audit.json").write_text(json.dumps(dict(identity=ident, counts=counts, summary=summary), indent=1, default=str) + "\n")
    cols = list(summary[0])
    with open(OUT / "items.csv", "w", newline="") as f:
        w = csv.DictWriter(f, cols, lineterminator="\n")
        w.writeheader()
        w.writerows(summary)
    with open(OUT / "line_diffs.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow("task finding mode locus producer_role t794_role cause skipped_lines in_scope".split())
        w.writerows(linerows)
    print(json.dumps(counts))
    for s in summary:
        print({k: s[k] for k in ("task", "mode", "read", "unread", "unread_ab", "diff", "diff_in_scope", "paragraphs", "own_file_only", "why")})


main()
