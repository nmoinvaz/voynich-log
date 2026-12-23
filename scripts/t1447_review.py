"""Audit glyph positions and apply separate reporting rules for both studies."""
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import t1447_blind as first


def words(rows, keep):
    langs = {}
    for row in rows:
        key, marker, text = row.partition(">")
        if not marker:
            continue
        if re.fullmatch(r"<f\d+[rv]\d?", key):
            tag = re.search(r"\$L=([AB])", text)
            if tag:
                langs[key[1:]] = tag[1]
            continue
        loc = re.fullmatch(r"<((f\d+[rv]\d?)\.\d+),[@+*=~&]?P\w?", key)
        if not loc or loc[2] not in langs:
            continue
        text = re.sub(r"\[([^\]]*)\]", lambda m:m[1].partition(":")[0], text.lstrip())
        text = re.sub(r"<[^>]*>|\{([^}]*)\}", r"\1" if keep else "", text.replace("<->", "."))
        tokens = [w for w in re.split("[,.]", text) if re.fullmatch("[a-z]+", w)]
        for i, token in enumerate(tokens, 1):
            yield langs[loc[2]], loc[1], i, token


def positions(records, alphabet):
    counts = Counter()
    special = []
    totals = Counter()
    for lang, loc, slot, token in records:
        signs = token if alphabet == "letters" else re.findall("c[tfpk]h|ch|sh|.", token)
        totals[lang] += len(signs)
        for at, g in enumerate(signs):
            position = ("alone" if len(signs)==1 else "first" if at==0
                        else "last" if at+1==len(signs) else "inner")
            counts[lang, g, position] += 1
            if ((g=="i" and position!="inner") or (g=="h" and at==0)
                    or (g=="q" and at!=0) or (g in ("m","n") and at+1!=len(signs))):
                special.append(dict(alphabet=alphabet, language=lang, locus=loc, slot=slot,
                                    glyph=g, index=at+1, length=len(signs), position=position))
    result = {}
    for lang in ("A", "B", "pooled"):
        labels = "AB" if lang=="pooled" else lang
        total = sum(totals[k] for k in labels)
        for g in sorted({g for k,g,_ in counts if k in labels}):
            a,b,c,d = [sum(counts[k,g,pos] for k in labels)
                       for pos in ("first","inner","last","alone")]
            n = a+b+c+d
            result[lang,g] = dict(alphabet=alphabet, language=lang, glyph=g, count=n,
                                  share=n/total, first=a, inner=b, last=c, alone=d,
                                  first_share=a/n, inner_share=b/n, last_share=c/n, alone_share=d/n,
                                  inclusive_first=(a+d)/n, inclusive_last=(c+d)/n)
    return result, special


def modifier(rows):
    if len(rows)<2 or any(r["inclusive_first"] >= .001 for r in rows):
        return "no"
    if all(r["inclusive_last"] < .001 for r in rows):
        return "yes, inside words only"
    return "yes, or end-of-word form"


def display(stats, alphabet):
    visible = {(k,g):r for (k,g),r in stats.items() if k!="pooled" and r["share"] >= .003}
    def weight(g):
        return -sum(visible.get((k,g),{}).get("share",0) for k in "AB")
    for g in sorted({g for _,g in visible}, key=lambda g:(weight(g),g)):
        rows = [visible[k,g] for k in "AB" if (k,g) in visible]
        fields = {}
        for k in "AB":
            for name in ("share","inclusive_first","inclusive_last"):
                fields[k+"_"+name] = visible[k,g][name] if (k,g) in visible else "-"
        yield dict(alphabet=alphabet, glyph=g, **fields, classification=modifier(rows))


def distribution(stats):
    for g, r in sorted(((g,r) for (k,g),r in stats.items() if k=="pooled"),
                       key=lambda x:-x[1]["count"]):
        a, b = [stats.get((k,g),{}).get("share",0.0) for k in "AB"]
        yield dict(glyph=g, count=r["count"], A=a, B=b, pooled=r["share"],
                   change_pct=100*(b/a-1) if a else "", table=int(r["share"]>=.001),
                   chart=int((a+b)/2>=.001))


def run(data, out):
    raw = (data/"ZL3b-n.txt").read_text().splitlines()
    original = [(lang,loc,i,"".join(w)) for lang,loc,line in first.parse(raw)
                for i,w in enumerate(line,1)]
    profiles, calls, totals, frequencies, exceptions = [], [], [], [], []
    for mode in ("delete","keep"):
        records = list(words(raw, mode=="keep"))
        if mode=="delete":
            first.require(records==original,"blind word agreement")
        for alphabet in ("letters","benches"):
            stats, cases = positions(records, alphabet)
            profiles.extend(dict(braces=mode, **r) for r in stats.values())
            calls.extend(dict(braces=mode, **r) for r in display(stats, alphabet))
            exceptions.extend(dict(braces=mode, **r) for r in cases)
            if alphabet=="benches":
                frequencies.extend(dict(braces=mode, **r) for r in distribution(stats))
            for k in ("A","B","pooled"):
                rows = [r for (label,g),r in stats.items() if label==k]
                ns = sorted([r["count"] for r in rows],reverse=True)
                n = sum(ns)
                count = sum(k=="pooled" or k==lang for lang,_,_,_ in records)
                first.require(sum(r["first"]+r["alone"] for r in rows)==count, "word starts")
                first.require(sum(r["last"]+r["alone"] for r in rows)==count, "word ends")
                totals.append(dict(braces=mode, alphabet=alphabet, language=k, words=count,
                                   glyphs=n, types=len(ns), above=sum(x*1000>n for x in ns),
                                   top5_count=sum(ns[:5]), top5=sum(ns[:5])/n))
    for name, rows in [("positions",profiles),("modifier",calls),("totals",totals),
                       ("distribution",frequencies),("exceptions",exceptions)]:
        first.write(out/(name+".csv"), rows)


def test(mutate):
    raw = ["<f4r> $L=B", "<f4r.1,@P0> a,ch<->i.sh[n:x]{k}"]
    records = list(words(raw,False))
    first.require(records[-1][-1]=="shn" and list(words(raw,True))[-1][-1]=="shnk","braces")
    stats, cases = positions(records,"benches")
    first.require(stats["B","i"]["first_share"]==0 and stats["B","i"]["inclusive_first"]==1,
                  "singletons")
    first.require(cases[0]["position"]=="alone","edge case")
    row = dict(inclusive_first=.0009, inclusive_last=.0001)
    boundary = dict(inclusive_first=.001, inclusive_last=0)
    first.require(modifier([row,row])=="yes, inside words only" and modifier([row])=="no",
                  "both groups")
    first.require((modifier([row,boundary])=="no") != mutate, "strict threshold")
    first.require(modifier([row,dict(row,inclusive_last=.001)])=="yes, or end-of-word form",
                  "end threshold")


if __name__ == "__main__":
    if sys.argv[1:] in (["--verify"], ["--mutate"]):
        test(sys.argv[1] == "--mutate")
    else:
        run(*map(Path, sys.argv[1:]))
