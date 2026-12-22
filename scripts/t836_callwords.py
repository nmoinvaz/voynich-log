"""T836 records audit: are verdicts mapped the same way from rule call words?

Reads tasks.csv and findings.csv (read only). Coding table CODING holds the reader's
adjudication per task (rule words, reached call, evidence cue). Everything else is computed.
Usage: python3 -I -B t836_callwords.py REPO_ROOT OUT_DIR
"""
import csv, collections, hashlib, json, re, sys
from pathlib import Path

VERDICTS = {"blocked", "control-failed", "explained-by-control", "exploratory", "made",
            "refuted", "supported", "undecided"}

# id | rule words | kind | reached ('word' or 'word@Fid;word@Fid') | evidence cue | excuse cue | primary finding
CODING = """
T600|favored|N|-|could not be tested||
T602|favored|V|undecided|-||
T603|favored|N|-|could not be scored||
T604|favored|N|-|could not be scored||
T606|met,missed|C|met|meets only||
T607|favored|V|refuted|-||
T608|favored|V|refuted|-||
T609|favored|N|-|could not be scored||
T610|favored|V|refuted|-||
T611|formula,spread,mixed|C|mixed|mixed|descriptive|
T612|alternation,one-line tie suffices,mixed|N|-|could not be scored||
T613|favored|N|-|could not be scored||
T614|favored|N|-|could not be scored||
T615|favored|N|-|could not be scored||
T616|favored|V|refuted|-||
T617|favored|V|refuted|-||
T618|favored|V|refuted|-||
T619|favored|C|favored|word-pair link||
T620|-|X|-|-||
T621|-|X|-|-||
T622|-|X|-|-||
T623|-|X|-|-||
T624|-|X|-|-||
T625|-|X|-|-||
T626|replicated|N|-|not scored||
T627|favored|N|-|not scored||
T628|favored|N|-|could not be scored||
T629|copied words,shared mix,mixed|C|mixed|mixed||
T630|alternation,one-line tie suffices,mixed|C|one-line tie suffices|does not alternate||
T631|no form found|N|-|not scored||
T632|replicated|C|replicated|hold||
T633|favored|V|refuted|fixed rule reads as refuted|fixed rule reads as refuted|
T635|replicated|C|partial|partial by rule||
T636|stands|C|stands|stands||
T637|replicated|C|replicated|hold||
T638|leaning|V|undecided|-||
T639|ordered tie,clustering,mixed|N|-|not scored||
T634|favored|V|refuted|-||
T640|favored|V|refuted|-||
T641|mixed|N|-|was not measured||
T642|search at fault,model at fault,mixed|C|model at fault|36 of 38|could fall|
T643|order matters,mixed|C|order matters|order matters||
T644|eye on the line above|C|eye on the line above|tie between neighboring lines||
T645|worth building|V|undecided|-||
T646|replicates,weaker,contradicts,stands,partial|C|stands|replicate||
T647|-|D|-|-||
T648|overstated,outdated|L|-|overstated||
T649|partial|C|partial|partial by rule||
T650|mixed|C|mixed|mixed by rule||
T651|replicates,fails,partial|C|replicated|replicates||
T652|ordinary,unusual,mixed|C|unusual|do not favor||
T653|-|D|-|-||
T654|-|D|-|-||
T655|-|D|-|-||
T656|untestable,mixed|N|-|not scored||
T657|partial|N|-|not scored||
T658|few pairs,spread,between|C|few pairs|few directed pairs||
T659|-|D|-|-||
T660|replicates,fails,partial|C|replicated|returns in GC2a||
T661|runs,pairs only,mixed|C|pairs only|longer runs||
T662|untestable,glance,mixed|C|untestable|cannot be tested||
T663|between|N|-|not scored||
T664|-|D|-|-||
T665|ordinary-like,unusual,mixed|C|unusual|no directed pairs||
T666|partial|V|refuted|-||
T667|between|C|between|between by rule||
T668|untestable,mixed,shared|C|shared|shared||
T669|mixed|C|mixed|mixed by rule||
T670|-|D|-|-||
T671|-|D|-|-||
T672|pattern|C|no pattern|No fold pattern||
T673|table-like|N|-|necessary condition||
T674|-|D|-|-||
T675|-|D|-|-||
T676|-|D|-|-||
T677|voynich-specific,shared with a copying generator,mixed|C|voynich-specific|Voynich-specific||
T678|untestable,mixed|C|shared|shared||
T679|formula,spread,mixed|C|spread|not a formula||
T680|replicates|V|undecided|-||
T681|crowding|V|undecided|-||
T683|partial|V|refuted|-||
T685|untestable,mixed|C|shared|shared||
T686|voynich-specific,shared with a copying generator,mixed|C|voynich-specific|Voynich-specific||
T687|between|N|-|not scored||
T688|crowding gradient,flat,between|C|flat|flat by rule||
T689|untestable,mixed|C|untestable|by rule||
T690|untestable,mixed|C|untestable|untestable||
T691|untestable,mixed|C|shared@F808;one hand's@F809|shared||
T692|untestable,mixed|C|untestable|by rule||
T693|untestable,mixed|C|shared|shared||
T694|voynich-specific,ordinary,mixed|C|mixed|mixed||
T695|misses,partial|C|misses|does not make||
T696|reproduced|C|reproduced|reproduce exactly||
T697|unclear|U|-|-||
T698|holds,fails,mixed|C|holds|holds||
T699|favored,refuted,partial|C|favored|without losing a fitted trait||
T700|untestable,mixed|C|untestable|untestable||
T701|across sections,section-bound,mixed|C|across sections|hold in each section||
T702|line-like,unlike,mixed|C|mixed|mixed||
T703|replicated|C|replicated|replicates||
T704|mixed|U|-|-||
T705|untestable|V|undecided|-||
T706|partial|C|partial|partial||
T707|untestable,mixed|C|mixed|mixed||
T708|general glance,mixed|C|mixed|mixed||
T709|mixed|U|-|-||
T710|favored,refuted,partial|C|partial|part way||
T711|gap,no gap,mixed|C|mixed|mixed||
T712|drift,level,mixed|C|level|level||
T713|mixed|U|-|-||
T714|mixed|C|mixed|mixed|exploratory|
T715|-|D|-|-||
T716|untestable,mixed|C|untestable|untestable||
T717|untestable,mixed|C|untestable|untestable||
T718|untestable,mixed|C|untestable|untestable||
T719|untestable,mixed|C|shared|shared||
T720|untestable,mixed|C|shared@F827|shared||
T721|run-start habit,margin habit,mixed|C|run-start habit|first word after a plant stem||
T722|shared or unresolved|U|-|-||
T723|untestable,mixed|C|untestable|untestable||
T724|glance,recall,mixed|C|glance|glance||
T725|long-unit habit,mixed|C|long-unit habit|by rule||
T726|labels carry it|C|labels carry it|by its rule||
T727|uncertain-space driven|U|-|-||
T728|weak cuts,explicit division,mixed|U|-|-||
T729|replicates,fails,mixed|N|-|cannot be run||
T730|untestable,glance|C|untestable|untestable||
T731|target-linked,mixed|C|mixed|mixed|exploratory|
T732|mixed|U|-|-||
T733|unit habit,first-glyph habit,mixed|C|mixed|mixed||
T734|-|U|-|-||
T735|line-level,mixed|U|-|-||
T736|untestable,mixed|C|untestable|untestable||
T737|untestable,mixed|C|do not carry|do not carry||
T738|untestable,mixed|C|untestable|untestable||
T739|-|D|-|-||
T740|room effect,mixed|C|mixed|mixed|exploratory|
T741|wear,mixed|C|mixed|do not lean|exploratory|
T742|hold|C|hold|hold||
T743|stands,weak|L|-|weak||
T744|untestable,mixed|C|untestable|untestable||
T745|untestable|U|-|-||
T746|final-specific,mixed|C|final-specific|final-specific by the rule|exploratory|
T747|untestable,mixed|C|untestable|untestable||
T748|undetermined|C|undetermined|undetermined||
T749|lexical,mixed|C|lexical|by the rule|exploratory|
T750|untestable,mixed|C|untestable|untestable||
T751|untestable|C|untestable|untestable||
T752|same habit|C|same habit|same ratio|exploratory|
T753|length explains it,mixed|C|untestable|untestable||
T754|writing,mixed|C|mixed|mixed by the rule||
T755|untestable,mixed|C|untestable|untestable||
T756|old ambiguity,mixed|C|untestable|untestable|exploratory|
T757|replicates,weaker,contradicts,untestable|L|-|contradicts||
T758|length explains part|C|length explains part|word length|exploratory|
T759|untestable,mixed|C|do not carry|do not pair||
T760|untestable,mixed|C|independent|share a class||
T761|nearby-glance,mixed|C|untestable|untestable||
T762|-|C|keeps verdict|keep their verdicts||
T763|flag|C|flag|shift more than 2%||
T764|running-text driven,label driven,mixed|C|running-text driven|running text|exploratory|
T765|first glyph only,mixed,untestable|C|first glyph only|does not follow the length||
T766|untestable,mixed|C|untestable|untestable||
T767|untestable|C|untestable|untestable||
T768|glance,neither,untestable|C|neither|holds both 0|no verdict word|
T769|glance,untestable|C|not glance|exploratory|exploratory|
T770|glance holds,untestable|C|glance holds|does not pair||
T771|glance,index,neither,untestable|C|neither|exploratory|exploratory|
T772|glance holds,untestable|C|glance holds|does not take its cue||
T773|line effect,distance,mixed|C|mixed|mixed|exploratory|
T774|glance holds,untestable|C|glance holds|does not jump||
T775|untestable,mixed|C|untestable|untestable||
T776|prefix,lexical,mixed|U|-|-||
T777|untestable,mixed|C|untestable|cannot be tested||
T778|any start,mixed|C|any start|lead-in|exploratory|
T779|any start,running text only,mixed|C|running text only|running text|exploratory|
T781|untestable,supported,refuted|V|refuted|-||
T782|untestable,supported,refuted|V|undecided|-||
T783|flag|C|flag|stable||
T784|untestable|U|-|-||
T785|-|C|keeps verdict|keep their verdict||
T786|flag|C|flag|agree||
T787|sheet or position,untestable|C|sheet or position|alike|exploratory|
T788|untestable|V|refuted|-||
T789|-|D|-|-||
T790|untestable,one language's,mixed|C|one language's|B only|exploratory|
T791|untestable|V|refuted|-||
T792|flag|C|flag|2%||
T793|flag|C|flag|flag||
T794|flag|C|flag|flag||
T795|-|D|-|-||
T796|-|C|keeps verdict|keep their verdict||
T797|untestable|C|replicated|replicated|premise was false|
T798|-|D|-|-||
T799|untestable,mixed|C|untestable|untestable||
T800|untestable|V|undecided|-||
T801|-|D|-|-||
T802|-|D|-|-||
T803|backed|L|-|backed||
T804|gate failed|L|-|gate failed||
T805|few-strings,untestable,mixed|U|-|-||
T806|untestable|V|supported|-||
T807|flag|C|flag|5.84%||
T808|flag|C|flag|10 of 225||
T809|flag|C|flag|5%||
T810|untestable,assignable,mixed,control-failed|V|control-failed|-||
T811|replicated|C|replicated|replicate||
T812|neither,control-failed,untestable|V|control-failed|-||
T813|holds|C|not hold|does not survive||
T814|control-failed|V|control-failed|-||
T815|system-incompatible|C|system-incompatible|compatibility gate||
T816|draw-dependent|C|draw-dependent|draw-dependent||
T817|-|V|supported|-||
T818|matches,differs,rule silent|L|-|neither||
T819|backed,flag|C|flag|not F757||
T820|holds|C|holds|sees a planted||
T822|holds,differs,untestable|C|holds|hold||
T823|resets,carries,untestable|C|untestable|untestable||
T824|supported,refuted,mixed|V|supported|-||
T825|-|V|refuted|-||
T826|untestable|C|untestable|untestable||
T827|untestable,control-failed|C|untestable|could not be tested||
T828|untestable,control-failed|V|refuted|-||
T829|untestable|V|supported|-||
T830|-|S|untestable|untestable||
T831|-|V|undecided|-||
T832|flag|V|supported|-||
T833|untestable|V|refuted|-||
"""


def read_csv_lines(path):
    """rows with their physical start line (1 = header)"""
    rows = []
    with open(path, newline="", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        prev = rd.line_num
        for r in rd:
            r["_line"] = prev + 1
            prev = rd.line_num
            rows.append(r)
    return rows


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def around(text, kw, w=70):
    i = text.lower().find(kw.lower())
    if i < 0:
        return None
    return text[max(0, i - w): i + len(kw) + w].replace("\n", " ")


def main(root, out, mutate=False):
    global CODING
    if mutate:
        CODING = CODING.replace("T716|untestable,mixed|C|untestable|untestable||", "T716|untestable,mixed|C|untestable|zzzz||")
    root, out = Path(root), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    tpath, fpath = root / "tasks.csv", root / "findings.csv"
    h0 = (sha(tpath), sha(fpath))
    tasks = {r["id"]: r for r in read_csv_lines(tpath)}
    finds = collections.defaultdict(list)
    for r in read_csv_lines(fpath):
        finds[r["task_id"]].append(r)
    fbyid = {r["id"]: r for rs in finds.values() for r in rs}

    coding = {}
    for ln in CODING.strip().splitlines():
        p = ln.split("|")
        assert len(p) == 7, ln
        coding[p[0]] = dict(zip(["id", "words", "kind", "reached", "ev", "excuse", "prim"], p))

    ids = [f"T{n}" for n in range(600, 836)]
    items, checks = [], []

    def chk(name, ok, detail=""):
        checks.append((name, bool(ok), detail))

    for tid in ids:
        t = tasks[tid]
        fs = finds.get(tid, [])
        it = dict(task=tid, tasks_csv_line=t["_line"], status=t["status"], kind="", rule_words="",
                  rule_fragment="", finding_ids=" ".join(f["id"] for f in fs), findings_csv_lines="",
                  logged="", reached_call="", reached_pairs=[], evidence="", excuse_cue="",
                  excused="", note="")
        if not fs:
            it["kind"] = "no_finding"
            items.append(it)
            continue
        c = coding.get(tid)
        chk(f"{tid} coded", c is not None, "no coding row")
        if c is None:
            items.append(it)
            continue
        it["kind"] = c["kind"]
        words = [] if c["words"] == "-" else c["words"].split(",")
        it["rule_words"] = ";".join(words)
        rule = t["rule"]
        for w in words:
            if tid == "T815" and w == "system-incompatible":
                pl = (root / "results" / "t815" / "plan.md").read_text().splitlines()
                ln = [i + 1 for i, x in enumerate(pl) if w in x.lower()]
                chk("T815 call word in plan.md", bool(ln), f"results/t815/plan.md:{ln[:3]}")
                it["note"] = f"call word from results/t815/plan.md:{ln[0] if ln else '?'} (tasks.csv rule says 'by the plan's rule')"
                continue
            chk(f"{tid} rule has '{w}'", w.lower() in rule.lower(), f"tasks.csv:{t['_line']}")
        if words and not (tid == "T815"):
            frag = around(rule, words[0], 60)
            if frag is None:
                frag = ""
            it["rule_fragment"] = frag
            chk(f"{tid} fragment verbatim", frag in rule.replace("\n", " ") or frag == "", "")
        # primary finding
        pairs = []
        if c["reached"] != "-":
            for part in c["reached"].split(";"):
                if "@" in part:
                    w, fid = part.split("@")
                else:
                    w, fid = part, fs[0]["id"]
                pairs.append((w, fid))
        it["reached_pairs"] = pairs
        pf = fbyid[pairs[0][1]] if pairs else fs[0]
        it["logged"] = pf["verdict"]
        it["findings_csv_lines"] = ";".join(str(fbyid[f["id"]]["_line"]) for f in fs)
        it["reached_call"] = ";".join(f"{w}@{fid}" for w, fid in pairs) if pairs else ("none" if c["kind"] == "N" else "")
        ftext = " ".join(pf[k] for k in ("finding", "key_numbers", "caveats", "controls"))
        if c["ev"] not in ("-", ""):
            ev = around(ftext, c["ev"])
            chk(f"{tid} evidence cue in {pf['id']}", ev is not None, c["ev"])
            it["evidence"] = f"findings.csv:{pf['_line']} {pf['id']}: ..." + (ev or "") + "..."
        else:
            it["evidence"] = f"findings.csv:{pf['_line']} {pf['id']} verdict {pf['verdict']}"
        if c["excuse"]:
            cue = c["excuse"]
            ok = cue.lower() in ftext.lower()
            chk(f"{tid} excuse cue in {pf['id']}", ok, cue)
            it["excuse_cue"] = cue
            it["excused"] = "y" if ok else "n"
        if len(fs) > 1:
            it["note"] = "other findings: " + " ".join(f"{f['id']}={f['verdict']}" for f in fs if f["id"] != pf["id"])
        for w, fid in pairs:
            if c["kind"] == "C":
                chk(f"{tid} reached word '{w}' is not a verdict word", w not in VERDICTS, "")
        items.append(it)

    # ---- word-level analysis (kind C) ----
    def analyse(excuse_exploratory=True):
        words = collections.defaultdict(list)  # word -> [(task, logged, excused)]
        for it in items:
            if it["kind"] != "C":
                continue
            ex = it["excused"] == "y"
            if ex and not excuse_exploratory and it["excuse_cue"] == "exploratory":
                ex = False
            for w, fid in it["reached_pairs"]:
                v = fbyid[fid]["verdict"]
                words[w].append((it["task"], v, ex))
        res = {}
        for w, lst in words.items():
            un = [v for _, v, ex in lst if not ex]
            cnt = collections.Counter(un)
            top = cnt.most_common()
            if not un:
                ref, ok, tie = "(all excused)", True, False
            else:
                tie = len(top) > 1 and top[0][1] == top[1][1]
                ref = top[0][0]
                ok = (len(top) == 1)
            res[w] = dict(tasks=[x[0] for x in lst], verdicts=collections.Counter(v for _, v, _ in lst),
                          ref=ref, ok=ok, n=len(lst), tie=tie,
                          excused=[(a, v) for a, v, e in lst if e])
        return res

    def tally(excuse_exploratory=True):
        wres = analyse(excuse_exploratory)
        rows = {"A": [0, 0], "B": [0, 0], "B2": [0, 0], "W": [0, 0], "T": [0, 0]}
        bad = []
        for it in items:
            k = it["kind"]
            if k == "C":
                ok = all(wres[w]["ok"] for w, _ in it["reached_pairs"])
                multi = all(wres[w]["n"] >= 2 for w, _ in it["reached_pairs"])
                if not ok:
                    bad.append(it["task"])
                for key in ("A", "B", "W"):
                    rows[key][1] += 1
                    rows[key][0] += ok
                rows["T"][1] += 1
                rows["T"][0] += all((it["excused"] == "y" and (excuse_exploratory or it["excuse_cue"] != "exploratory")) or wres[w]["ref"] == "(all excused)" or
                                    fbyid[fid]["verdict"] == wres[w]["ref"] for w, fid in it["reached_pairs"])
                if multi:
                    rows["B2"][1] += 1
                    rows["B2"][0] += ok
            elif k == "V":
                pairs = it["reached_pairs"]
                v = pairs and fbyid[pairs[0][1]]["verdict"] or fbyid[finds[it["task"]][0]["id"]]["verdict"]
                ok = (v == it["reached_pairs"][0][0]) or it["excused"] == "y"
                if not ok:
                    bad.append(it["task"])
                rows["A"][1] += 1
                rows["A"][0] += ok
                rows["W"][1] += 1
                rows["W"][0] += ok
            elif k == "N":
                rows["W"][1] += 1
        return wres, rows, bad

    wres, rows, bad = tally(True)
    wres2, rows2, bad2 = tally(False)

    # ---- outputs ----
    cols = ["task", "tasks_csv_line", "status", "kind", "rule_words", "rule_fragment", "finding_ids",
            "findings_csv_lines", "logged", "reached_call", "evidence", "excuse_cue", "excused", "note"]
    with open(out / "items.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(cols)
        for it in items:
            wr.writerow([it[c] for c in cols])

    mapping_rows = []
    for w, d in sorted(wres.items(), key=lambda kv: (-kv[1]["n"], kv[0])):
        mapping_rows.append((w, d["n"], dict(d["verdicts"]), d["ref"], "yes" if d["ok"] else "NO",
                             "yes" if wres2[w]["ok"] else "NO", " ".join(d["tasks"])))
    with open(out / "words.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["call_word", "tasks", "logged_verdicts", "reference", "consistent_S1", "consistent_S2", "task_ids"])
        for r in mapping_rows:
            wr.writerow([r[0], r[1], json.dumps(r[2], sort_keys=True), r[3], r[4], r[5], r[6]])

    def ratio(r):
        return f"{r[0]}/{r[1]} = {100 * r[0] / r[1]:.1f}%" if r[1] else "n/a"

    kinds = collections.Counter(it["kind"] for it in items)
    summ = dict(kinds=dict(kinds), S1={k: ratio(v) for k, v in rows.items()},
                S2={k: ratio(v) for k, v in rows2.items()}, inconsistent_S1=bad, inconsistent_S2=bad2,
                inconsistent_words_S1=[w for w, d in wres.items() if not d["ok"]],
                inconsistent_words_S2=[w for w, d in wres2.items() if not d["ok"]])
    (out / "summary.json").write_text(json.dumps(summ, indent=1, sort_keys=True))

    # checks that can fail
    chk("C1 every in-scope id has one items row", len(items) == 236 and len({i["task"] for i in items}) == 236)
    chk("C1b every item id exists in tasks.csv", all(i["task"] in tasks for i in items))
    chk("C3 logged verdict equals findings.csv", all(i["logged"] == fbyid[i["reached_pairs"][0][1]]["verdict"]
                                                       for i in items if i["reached_pairs"]))
    chk("C6 no verdict word among call words", all(w not in VERDICTS for w in wres))
    chk("C7 denominator A equals count of kinds C and V", rows["A"][1] == kinds["C"] + kinds["V"])
    chk("C9 every in-scope task with a finding has a coding row",
        all(i["kind"] != "" for i in items))
    unused = [k for k in coding if k not in {i["task"] for i in items if i["kind"] != "no_finding"}]
    chk("C10 no coding row for a task without a finding", not unused, " ".join(unused))
    back = list(csv.DictReader(open(out / "items.csv", newline="", encoding="utf-8")))
    kb = collections.Counter(r["kind"] for r in back)
    chk("C7b kinds recomputed from items.csv on disk match", dict(kb) == dict(kinds))
    chk("C7c every C or V row cites a findings.csv line", all(r["findings_csv_lines"] for r in back if r["kind"] in ("C", "V")))
    h1 = (sha(tpath), sha(fpath))
    chk("C8 tasks.csv and findings.csv unchanged by the run", h0 == h1)

    with open(out / "checks.csv", "w", newline="", encoding="utf-8") as fh:
        wr = csv.writer(fh)
        wr.writerow(["check", "pass", "detail"])
        for n, ok, d in checks:
            wr.writerow([n, "PASS" if ok else "FAIL", d])
    failed = [c for c in checks if not c[1]]
    print("kinds", dict(kinds))
    print("S1", summ["S1"])
    print("S2", summ["S2"])
    print("bad words S1", summ["inconsistent_words_S1"])
    print("bad words S2", summ["inconsistent_words_S2"])
    print("checks", len(checks), "failed", len(failed))
    for c in failed[:40]:
        print("FAIL", c)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], len(sys.argv) > 3 and sys.argv[3] == "mutate")
