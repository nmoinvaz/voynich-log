"""Freeze parser decisions and exercise isolated changes on synthetic loci."""
import csv
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from t824_gate import require, table

ROOT = HERE.parent
R = ROOT/"results"
OUT = R/"t903"


def save(name, header, rows):
    data = table(header, rows)
    path = OUT/(name+".csv")
    if "--verify" in sys.argv:
        require(path.read_bytes() == data, "replay "+name)
    else:
        path.write_bytes(data)


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


MATRIX = """841 DDDDD|t841_gate.sample t832_gate.glyphs t442_ivtff.tokens|pooled pairs S reduction p
842 DDEDD|t842_clumps.read t806_tie.parse|eligible pairs X excess p and placebo
843 ESESS|t843_menzerath.parse glyphs|paragraph count rho interval and call
848 ESESS|t848_brevity.parse glyphs|type count rho interval and call
849 DDDDD|t846_gate.membership t841_gate.sample|clear and drawing reductions and p
850 DDDDD|t850_gate t846_gate.membership|lag-two reductions and p
853 DDDDD|t853_gate t659_final.read t348_vertical_avoid.offsets|pooled slots O E ratio p
854 DDEDD|t854_carry.read t806_tie.parse|eligible pairs r p and placebo
860 DDDDD|t860_gate.pairs t412b_run_lengths t328_gap_junction.lines|paired counts D exact p
861 DDDDD|t861_gate t542_ring_angle t527_ring_label_order.clean|edges matches expectation ratio p
862 EDDDE|t862_gate.read sites t442_ivtff.tokens|AB counts and exact p
863 DDDDE|t863_gate.select t840_gate.parse t409_label_closers.G|labels X expected upper p
865 ISEEE|t865_alternation.parse|B tokens pairs delta interval
867 DDDDD|t867_squeeze.load t806_tie.parse|ZL line-end D
874 IDDDE|t874_gate.interior t442_ivtff.tokens|ZL penultimate m and eligible lines
875 EDDDD|t875_head.load t806_tie.parse|eligible heads T p placebo
876 IDDDE|t876_gate.interior t874_gate.sample|third-last m count expectation upper p
881 DDDDD|t881_order t806_tie.parse|adjacent S
885 IIIII|t784_pairsize.load eligible|only paragraph line counts
886 IIIII|t784_pairsize.load t886_gate.sample|only locus ids and paragraph starts
888 IDDDD|t760_heads.first_word classify|page margins X and exact p
889 SSESS|t889_order.words key|recipe head matches p and placebo
890 ISSSE|t890_run.words_of|first-line adjacent pair counts ratios p
896 SSEEE|t896_restart.tokens units|m pairs d and standard errors
897 DDDDD|t897_gate.records t847_gate.sources|ZL matched word counts and p
898 DDDDE|t898_gate.records t442_ivtff.tokens|informative label flags and p"""
STEPS = "glyph apostrophe bracket brace comma".split()
SKIP = {"review": [855,856,857,858,868,869,870,871,877,878,891,892,893,894],
        "retrospective": [840,847,866,883,884], "other reading": [852,880],
        "pending": [879,887,895], "decoding exclusion": [844,845],
        "control stop": [846,851,859,872,873,882], "descriptive": [864]}
STATUS = dict(E="explicit", D="delegated", S="silent", I="inapplicable")


def plans():
    units = {}
    for entry in MATRIX.splitlines():
        task, evidence, fields = entry.split("|")
        num, code = task.split()
        require(len(code) == len(STEPS), entry)
        units[int(num)] = (code, evidence, fields)
    excluded = {n: group for group, ns in SKIP.items() for n in ns}
    ledger = {r["id"]: r for r in read(ROOT/"tasks.csv")}
    require(set(units).isdisjoint(excluded) and set(units)|set(excluded) == set(range(840,899)), "scope")
    rows = []
    for n in range(840,899):
        key = f"T{n}"
        scope = excluded.get(n, "positive control" if n in (881,867,874) else "producer")
        present = (R/key.lower()/"plan.md").exists()
        code, evidence, fields = units.get(n, ("IIIII", "", ""))
        require(present or n in excluded, key)
        rows.append([key, ledger[key]["finding_ids"], int(present), scope,
                     *(STATUS[k] for k in code), evidence, fields])
    save("plans", "task finding plan scope "+" ".join(STEPS)+" evidence fields", rows)
    return units


# Mark a whole orthographic slot, preserving tags and original separators.
def toggle(text, mode):
    if mode in ("native", "glyph", "keep"):
        return text
    parts = re.split(r"(<[^>]*>|[.,\s]+)", text)
    slots = [[]]
    for i, s in enumerate(parts):
        if i % 2:
            if s in ("<->", "<~>") or not s.startswith("<"):
                slots.append([])
                if mode == "comma":
                    parts[i] = s.replace(",", "")
        elif s:
            slots[-1].append(i)
    for indexes in slots:
        if mode == "apostrophe":
            for i in indexes:
                parts[i] = parts[i].replace("'", "")
        elif indexes and mode in ("bracket", "brace"):
            raw = "".join(parts[i] for i in indexes)
            if mode == "brace":
                raw = re.sub(r"\[([^:\]]*)(?::[^\]]*)?\]", r"\1", raw)
            if ("[" if mode == "bracket" else "{") in raw:
                for j, i in enumerate(indexes):
                    parts[i] = "" if j else "?"
    return "".join(parts)


def recode(raw, mode):
    return re.sub(r"^(<f[^>\n]+\.[^>\n]+>)([^\n]*)",
                  lambda m: m[1]+toggle(m[2], mode), raw, flags=re.M)


def fixture():
    intro = "<f1r.7,+P0><%>"
    text = "ckh.a'b.d[a:o]n<!note>.e{sh}o.ka,ol<->q<~>ok<$>"
    rows = []
    for mode, expected in [
        ("native", text), ("apostrophe", text.replace("'", "")),
        ("bracket", text.replace("d[a:o]n", "?")), ("brace", text.replace("e{sh}o", "?")),
        ("comma", text.replace(",", ""))]:
        value = recode(intro+text, "native" if mode == "comma" and "--mutate=comma" in sys.argv else mode)
        require(value == intro+expected, mode)
        require(recode(intro+"plain<![,']>.ok", mode) == intro+"plain<![,']>.ok", "control")
        rows.append((mode, value))
    import t806_tie as orig
    raw = "cthckhcphcfhchsh"
    atoms = orig.parse(raw)[0][0]
    require(atoms == tuple("cth ckh cph cfh ch sh".split()) and len(raw) == 16, "units")
    rows.extend([("compound", " ".join(atoms)), ("letters", " ".join(raw))])
    require(orig.parse("a'b")[0][0] == ("a","b"), "native apostrophe")
    save("fixtures", "mode result", rows)


def controls():
    # The archived independent reviews precede the audit and cannot count toward its finding.
    rows = []
    for key, expect in [("ZL", "0.0629"), ("IT", "0.0518")]:
        log = (R/"t891/run_primary.log").read_text().splitlines()
        s = next(r for r in log if r.startswith(key+" "))
        value = float(re.search(r'"S": ([^,]+)', s)[1])
        require(f"{value:.4f}" == expect, "F984")
        rows.append(("F984", key, "literal S", value))
    d = {r["variant"]: r for r in read(R/"t892/checks.csv")
         if r["reading"] == "ZL" and r["part"] == "line end" and r["quantity"] == "D"}
    for k, v in [("primary", -.062371), ("V7 apostrophe dropped", -.062547)]:
        require(round(float(d[k]["recount"]), 6) == v, "F985")
        rows.append(("F985", "ZL", k, d[k]["recount"]))
    c = {r["check"]: r for r in read(R/"t894/checks.csv")
         if r["variant"] == "strict" and r["reading"] == "ZL3b" and r["sample"] == "all"}
    for k, a, b in [("X", "56", "68"), ("lines", "2907", "3580")]:
        require((c[k]["recount"], c[k]["recorded"]) == (a,b), "F987")
        rows.append(("F987", "ZL", "strict "+k, a))
    save("controls", "finding file comparator value", rows)


if __name__ == "__main__":
    fixture()
    controls()
    print(len(plans()), "producer and reference plans")
